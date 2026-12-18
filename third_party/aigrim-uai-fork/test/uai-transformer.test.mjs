// Fork tests T1-T4 (race43 protocol). Held-out where applicable.
import { UaiTransformer, backward } from "../src/uai-transformer.js";
import { rng } from "../src/aigrim.js";
let fails = 0;
const check = (name, ok, extra="") => { console.log((ok?"PASS":"FAIL"), name, extra); if(!ok) fails++; };

// synthetic position-dependent task: target per last-t cell =
// f(x,y,t-context): [sin(x/2)+0.3*y/G, cos(y/2)-0.2*x/G] + mean flow chan
function makeData(G, nt, n, seed) {
  const r = rng(seed), data = [];
  for (let s=0;s<n;s++){
    const flow = (r()-.5)*2, X=[];
    for(let t=0;t<nt;t++)for(let y=0;y<G;y++)for(let x=0;x<G;x++){
      const row=new Array(10).fill(0);
      row[0]=flow*(t+1)/nt; row[1]=flow*0.5; row[2]=x/G; row[3]=y/G;
      row[7]=x/(G-1)*2-1; row[8]=y/(G-1)*2-1; row[9]=t-(nt-1);
      X.push(row);
    }
    const Y=[]; for(let y=0;y<G;y++)for(let x=0;x<G;x++)
      Y.push([Math.sin(x/2)+0.3*y/G+flow*0.4, Math.cos(y/2)-0.2*x/G]);
    data.push({X,Y});
  }
  return data;
}
const cfg = {G:4, T:3, fin:10, d:16, heads:4, layers:2, seed:42};
const data = makeData(4,3,24,7), held = makeData(4,3,8,99);
const evalLoss = (m, ds) => ds.reduce((s,d)=>s+m.loss(d.X,d.Y).v[0][0],0)/ds.length;

// T1 gradcheck: every param block, sampled entries, finite diff
{
  const m = new UaiTransformer(cfg), {X,Y} = data[0];
  m.params().forEach(p=>p.g=p.v.map(r=>r.map(()=>0)));
  backward(m.loss(X,Y));
  let maxErr=0, checked=0; const eps=1e-6;
  for (const p of m.params()){
    const idx=[[0,0],[p.v.length-1,p.v[0].length-1],
      [Math.floor(p.v.length/2),Math.floor(p.v[0].length/2)]];
    for (const [i,j] of idx){ const orig=p.v[i][j];
      p.v[i][j]=orig+eps; const lp=m.loss(X,Y).v[0][0];
      p.v[i][j]=orig-eps; const lm=m.loss(X,Y).v[0][0];
      p.v[i][j]=orig;
      maxErr=Math.max(maxErr, Math.abs((lp-lm)/(2*eps)-p.g[i][j])); checked++;
    }
  }
  check("T1 gradcheck", maxErr<1e-5, `checked=${checked} maxErr=${maxErr.toExponential(2)}`);
}
// T2 determinism + checkpoint resume identical
{
  const train=m=>{let l; for(let e=0;e<30;e++) for(const d of data) l=m.adamStep(d.X,d.Y,null,{lr:3e-3}); return l;};
  const a=new UaiTransformer(cfg), b=new UaiTransformer(cfg);
  const la=train(a), lb=train(b);
  check("T2 determinism", la===lb, `${la} vs ${lb}`);
  const c=UaiTransformer.deserialize(a.serialize());
  const cont=m=>data.slice(0,4).map(d=>m.adamStep(d.X,d.Y,null,{lr:3e-3}));
  const r1=cont(a), r2=cont(c);
  check("T2 resume identical", JSON.stringify(r1)===JSON.stringify(r2));
  // T3 positional ablation on trained model a (held-out)
  const base=evalLoss(a,held);
  const shuffle=(ds,mode)=>ds.map(({X,Y})=>{
    const G=4,nt=3,X2=X.map(r=>r.slice());
    // permute positional channels only (7=x,8=y,9=t): model must hurt
    // if it uses position; flow/rgb channels untouched.
    const ch = mode==="x"?7:mode==="y"?8:9;
    const vals=X.map(r=>r[ch]);
    const perm=vals.map((_,i)=>vals[(i*7+3)%vals.length]);
    X2.forEach((r,i)=>r[ch]=perm[i]);
    return {X:X2,Y};
  });
  // NOTE channels 7/8/9 are inputs; learned pos embeddings are separate.
  // Stronger: ablate embeddings by shuffling posX/posY/posT rows.
  const ablate=(param)=>{ const orig=a.P[param].v.map(r=>r.slice());
    a.P[param].v=orig.map((_,i)=>orig[(i+1)%orig.length]);
    const l=evalLoss(a,held); a.P[param].v=orig; return l; };
  const lx=ablate("posX"), ly=ablate("posY"), lt=ablate("posT");
  check("T3 shuffle-x hurts", lx>base, `base=${base.toFixed(4)} x=${lx.toFixed(4)}`);
  check("T3 shuffle-y hurts", ly>base, `y=${ly.toFixed(4)}`);
  check("T3 shuffle-t hurts", lt>base, `t=${lt.toFixed(4)}`);
  check("T3 heldout learned", base<0.5, `held=${base.toFixed(4)}`);
}
// T4 mask: future t cannot influence past token representations;
// spatial slots have position identity (permutation equivariance
// only when positions move with cells, so not asserted raw).
{
  const m=new UaiTransformer(cfg), {X}=data[0], G=4, nt=3;
  const h1=m.forward(X,true).v;
  const Xf=X.map(r=>r.slice());
  for(let i=2*G*G;i<Xf.length;i++) Xf[i]=Xf[i].map(a=>a+5); // future t=2
  const h2=m.forward(Xf,true).v;
  let maxPast=0; for(let i=0;i<2*G*G;i++)for(let j=0;j<h1[0].length;j++)
    maxPast=Math.max(maxPast,Math.abs(h2[i][j]-h1[i][j]));
  check("T4 future cannot influence past", maxPast<1e-12, `maxPast=${maxPast.toExponential(2)}`);
  const X3=X.map(r=>r.slice()); X3[0][0]+=1;
  const p3=m.forward(X3).v, p1=m.forward(X).v;
  check("T4 past influences output", Math.abs(p3[0][0]-p1[0][0])>1e-9);
}
console.log(fails?`${fails} FAILURES`:"ALL PASS");
process.exit(fails?1:0);
