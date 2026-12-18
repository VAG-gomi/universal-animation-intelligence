// Aigrim-UAI fork (MIT, upstream VAG-gomi/aigrim v0.4.0 ef2e2bd).
// Continuous per-(x,y,t) cell transformer: no discrete vocab, no
// 1D squeeze. Learned x/y/t positional embeddings, relative
// (dx,dy,dt) bias with learnable coefficients, mask causal in t
// only (spatial bidirectional), multi-head, >=2 layers, pre-LN,
// FFN, biases, continuous cumulative-flow head. Reverse-mode
// autodiff over 2D matrices; gradcheck vs finite differences in
// test/uai-transformer.test.mjs. Deterministic seeded init via
// upstream rng.
import { rng } from "./aigrim.js";

// ---- tiny reverse-mode autodiff over 2D nested arrays ----
const zeros = (r, c) => Array.from({length:r}, () => new Array(c).fill(0));
export class T {
  constructor(v, parents = []) { this.v = v; this.g = zeros(v.length, v[0].length); this.parents = parents; }
  static of(v) { return new T(v.map(r => r.slice())); }
}
function topo(root) {
  const seen = new Set(), order = [];
  (function visit(n){ if (seen.has(n)) return; seen.add(n);
    for (const [p] of n.parents) visit(p); order.push(n); })(root);
  return order;
}
export function backward(root) {
  root.g = root.v.map(r => r.map(() => 1));
  for (const n of topo(root).reverse())
    for (const [p, fn] of n.parents) { const gp = fn(n.g);
      for (let i=0;i<p.v.length;i++) for (let j=0;j<p.v[0].length;j++) p.g[i][j] += gp[i][j]; }
}
const mm = (A,B) => A.map(row => B[0].map((_,j)=>row.reduce((s,a,k)=>s+a*B[k][j],0)));
const mmt = (A,B) => A.map(row => B.map(brow=>row.reduce((s,a,k)=>s+a*brow[k],0))); // A B^T
const mtm = (A,B) => A[0].map((_,i)=>B[0].map((_,j)=>A.reduce((s,row,k)=>s+row[i]*B[k][j],0))); // A^T B
export const ops = {
  linear(X, W, b) { // X(n,in) W(in,out) b(1,out)
    const v = mm(X.v, W.v).map(row => row.map((a,j)=>a+b.v[0][j]));
    return new T(v, [[X, g=>mmt(g, W.v)], [W, g=>mtm(X.v, g)],
      [b, g=>[g[0].map((_,j)=>g.reduce((s,r)=>s+r[j],0))]]]);
  },
  add(A, B) { return new T(A.v.map((r,i)=>r.map((a,j)=>a+B.v[i][j])),
    [[A,g=>g],[B,g=>g]]); },
  scale(A, s) { return new T(A.v.map(r=>r.map(a=>a*s)),
    [[A,g=>g.map(r=>r.map(a=>a*s))]]); },
  gelu(A) { const f=x=>0.5*x*(1+Math.tanh(0.7978845608*(x+0.044715*x**3)));
    const d=x=>{const u=0.7978845608*(x+0.044715*x**3), t=Math.tanh(u);
      return 0.5*(1+t)+0.5*x*(1-t*t)*0.7978845608*(1+3*0.044715*x*x);};
    return new T(A.v.map(r=>r.map(f)),
      [[A,g=>g.map((r,i)=>r.map((a,j)=>a*d(A.v[i][j])))]]); },
  layernorm(X, g_, b_) {
    const d = X.v[0].length, eps = 1e-5, stats = X.v.map(row=>{
      const mu = row.reduce((s,a)=>s+a,0)/d;
      const va = row.reduce((s,a)=>s+(a-mu)**2,0)/d;
      return {mu, inv:1/Math.sqrt(va+eps)};});
    const xhat = X.v.map((row,i)=>row.map(a=>(a-stats[i].mu)*stats[i].inv));
    const v = xhat.map(row=>row.map((a,j)=>a*g_.v[0][j]+b_.v[0][j]));
    return new T(v, [
      [X, g=>g.map((row,i)=>{ const dxh=row.map((a,j)=>a*g_.v[0][j]);
        const m1=dxh.reduce((s,a)=>s+a,0)/d;
        const m2=dxh.reduce((s,a,j)=>s+a*xhat[i][j],0)/d;
        return dxh.map((a,j)=>stats[i].inv*(a-m1-xhat[i][j]*m2)); })],
      [g_, g=>[g[0].map((_,j)=>g.reduce((s,r,i)=>s+r[j]*xhat[i][j],0))]],
      [b_, g=>[g[0].map((_,j)=>g.reduce((s,r)=>s+r[j],0))]]]);
  },
  sliceCols(X, a, b) { return new T(X.v.map(r=>r.slice(a,b)),
    [[X, g=>g.map(r=>{const o=new Array(X.v[0].length).fill(0);
      r.forEach((v,j)=>o[a+j]=v); return o;})]]); },
  concatCols(xs) { const widths = xs.map(x=>x.v[0].length);
    const v = xs[0].v.map((_,i)=>xs.flatMap(x=>x.v[i]));
    return new T(v, xs.map((x,k)=>[x, g=>{const off=widths.slice(0,k)
      .reduce((s,w)=>s+w,0); return g.map(r=>r.slice(off,off+widths[k]));}]));
  },
  // scores (nq,nk) + bias (nq,nk) constants, mask bool allowed
  softmaxBias(S, bias, allowed) {
    const v = S.v.map((row,i)=>{ const z=row.map((a,j)=>allowed[i][j]?a+bias[i][j]:-1e30);
      const m=Math.max(...z), e=z.map(a=>Math.exp(a-m)), s=e.reduce((a,b)=>a+b,0);
      return e.map(a=>a/s); });
    return new T(v, [[S, g=>g.map((row,i)=>{ const dot=row.reduce((s,a,j)=>s+a*v[i][j],0);
      return row.map((a,j)=>v[i][j]*(a-dot)); })]]);
  },
  attn(Q, K, V, bias, allowed, rel, biasMats) { // single head
    const dh = Q.v[0].length;
    const S = new T(mmt(Q.v,K.v).map(r=>r.map(a=>a/Math.sqrt(dh))),
      [[Q,g=>mm(g.map(r=>r.map(a=>a/Math.sqrt(dh))),K.v)],
       [K,g=>mtm(g.map(r=>r.map(a=>a/Math.sqrt(dh))),Q.v)]]);
    // relative bias is learnable: bias = sum_c rel_c * biasMats[c]
    const Sb = rel ? new T(S.v.map((r,i)=>r.map((a,j)=>a+bias[i][j])),
      [[S,g=>g],[rel,g=>[biasMats.map(Bm=>g.reduce((s,row,i)=>
        s+row.reduce((s2,a,j)=>s2+a*Bm[i][j],0),0))]]]) : S;
    const A = ops.softmaxBias(Sb, rel?bias.map(r=>r.map(()=>0)):bias, allowed);
    return new T(mm(A.v,V.v), [[A,g=>mmt(g,V.v)],[V,g=>mtm(A.v,g)]]);
  },
  mse(P, Y, W) { // weighted MSE scalar as 1x1
    let num=0, den=0; const n=P.v.length, d=P.v[0].length;
    for(let i=0;i<n;i++)for(let j=0;j<d;j++){const w=W?W[i]:1;
      num+=w*(P.v[i][j]-Y[i][j])**2; den+=w;}
    return new T([[num/den]], [[P,g=>P.v.map((r,i)=>r.map((a,j)=>
      g[0][0]*2*(W?W[i]:1)*(a-Y[i][j])/den))]]);
  },
};

// ---- model ----
export class UaiTransformer {
  constructor({G=15, T:nt=3, fin=10, d=24, heads=4, layers=2, seed=42}={}) {
    this.G=G; this.nt=nt; this.d=d; this.heads=heads; this.layers=layers;
    const r = rng(seed);
    const mat=(a,b,s)=>T.of(Array.from({length:a},()=>
      Array.from({length:b},()=>(r()-.5)*2*(s??Math.sqrt(1/a)))));
    const vec=n=>T.of([new Array(n).fill(0)]);
    const ones=n=>T.of([new Array(n).fill(1)]);
    this.P = {};
    const P=this.P;
    P.We=mat(fin,d); P.be=vec(d);
    P.posX=mat(G,d,0.1); P.posY=mat(G,d,0.1); P.posT=mat(nt,d,0.1);
    P.rel=mat(1,3,0.01); // learnable dx,dy,dt bias coefficients (1x3)
    P.blocks=[];
    for(let l=0;l<layers;l++) P.blocks.push({
      ln1g:ones(d),ln1b:vec(d), Wq:mat(d,d),bq:vec(d), Wk:mat(d,d),bk:vec(d),
      Wv:mat(d,d),bv:vec(d), Wo:mat(d,d),bo:vec(d),
      ln2g:ones(d),ln2b:vec(d), W1:mat(d,2*d),b1:vec(2*d),
      W2:mat(2*d,d),b2:vec(d)});
    P.lnfg=ones(d); P.lnfb=vec(d); P.Wh=mat(d,2); P.bh=vec(2);
  }
  params() { const out=[]; const walk=o=>{ for(const v of Object.values(o)){
      if(v instanceof T) out.push(v); else if(Array.isArray(v)) v.forEach(walk);
      else if(v&&typeof v==="object") walk(v);} }; walk(this.P); return out; }
  // tokens: array length G*G*nt ordered t-major then y,x (race42 order)
  // X: (N,fin) plain arrays. Returns prediction for last-t cells (G*G,2) as T.
  forward(X, returnAll=false) {
    const {G,nt,d,heads}=this, P=this.P, N=G*G*nt, dh=d/heads;
    const coords=[]; for(let t=0;t<nt;t++)for(let y=0;y<G;y++)for(let x=0;x<G;x++)
      coords.push([x,y,t]);
    let H = ops.linear(T.of(X), P.We, P.be);
    // positional embeddings (constants added via autodiff add of gathered rows:
    // gather as plain matrix from param values, gradient routed by embedding op)
    const emb=(E,idx)=>new T(idx.map(i=>E.v[i].slice()),
      [[E,g=>{const o=zeros(E.v.length,d); g.forEach((row,i)=>row.forEach((a,j)=>o[idx[i]][j]+=a)); return o;}]]);
    H = ops.add(H, emb(P.posX, coords.map(c=>c[0])));
    H = ops.add(H, emb(P.posY, coords.map(c=>c[1])));
    H = ops.add(H, emb(P.posT, coords.map(c=>c[2])));
    // relative bias + t-causal mask (spatial bidirectional)
    const rel=P.rel.v[0];
    const biasMats=[0,1,2].map(c=>coords.map(([x,y,t])=>coords.map(([x2,y2,t2])=>
      c===0?-((x-x2)**2)/72:c===1?-((y-y2)**2)/72:-(t-t2))));
    const bias=coords.map((_,i)=>coords.map((_,j)=>
      rel[0]*biasMats[0][i][j]+rel[1]*biasMats[1][i][j]+rel[2]*biasMats[2][i][j]));
    const allowed=coords.map(c=>coords.map(c2=>c2[2]<=c[2]));
    for(const B of P.blocks){
      const Hn=ops.layernorm(H,B.ln1g,B.ln1b);
      const Q=ops.linear(Hn,B.Wq,B.bq), K=ops.linear(Hn,B.Wk,B.bk),
            V=ops.linear(Hn,B.Wv,B.bv);
      const hs=[]; for(let h=0;h<heads;h++)
        hs.push(ops.attn(ops.sliceCols(Q,h*dh,(h+1)*dh),
          ops.sliceCols(K,h*dh,(h+1)*dh), ops.sliceCols(V,h*dh,(h+1)*dh),
          bias, allowed, P.rel, biasMats));
      H=ops.add(H, ops.linear(ops.concatCols(hs), B.Wo, B.bo));
      const H2=ops.layernorm(H,B.ln2g,B.ln2b);
      H=ops.add(H, ops.linear(ops.gelu(ops.linear(H2,B.W1,B.b1)), B.W2,B.b2));
    }
    if(returnAll) return H;
    const last=new T(H.v.slice(-G*G), [[H,g=>{const o=zeros(N,d);
      g.forEach((row,i)=>o[N-G*G+i]=row.slice()); return o;}]]);
    return ops.linear(ops.layernorm(last,P.lnfg,P.lnfb), P.Wh, P.bh);
  }
  loss(X, Y, W) { return ops.mse(this.forward(X), Y, W); }
  // Adam with persistent state across calls (upstream trainAdam reset it)
  adamStep(X, Y, W, {lr=3e-3}={}) {
    if(!this._adam){ this._adam={t:0,m:this.params().map(p=>zeros(p.v.length,p.v[0].length)),
      v:this.params().map(p=>zeros(p.v.length,p.v[0].length))}; }
    const ps=this.params(); ps.forEach(p=>p.g=zeros(p.v.length,p.v[0].length));
    const L=this.loss(X,Y,W); backward(L);
    const A=this._adam; A.t++;
    ps.forEach((p,k)=>{ for(let i=0;i<p.v.length;i++)for(let j=0;j<p.v[0].length;j++){
      const g=p.g[i][j];
      A.m[k][i][j]=0.9*A.m[k][i][j]+0.1*g;
      A.v[k][i][j]=0.999*A.v[k][i][j]+0.001*g*g;
      const mh=A.m[k][i][j]/(1-0.9**A.t), vh=A.v[k][i][j]/(1-0.999**A.t);
      p.v[i][j]-=lr*mh/(Math.sqrt(vh)+1e-8); }});
    return L.v[0][0];
  }
  serialize() { return JSON.stringify({cfg:{G:this.G,nt:this.nt,d:this.d,
      heads:this.heads,layers:this.layers},
    params:this.params().map(p=>p.v),
    adam:this._adam?{t:this._adam.t,m:this._adam.m,v:this._adam.v}:null}); }
  static deserialize(s) { const o=JSON.parse(s);
    const m=new UaiTransformer(o.cfg);
    m.params().forEach((p,k)=>p.v=o.params[k].map(r=>r.slice()));
    if(o.adam) m._adam=o.adam; return m; }
}
