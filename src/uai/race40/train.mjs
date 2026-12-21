// Race40: AIGRIM analytic-attention motion-token training.
// Imports owner Aigrim read-only; original repo unmodified.
import { TinyTransformer, analyticGrads } from "~/workspace/aigrim-readonly/src/aigrim.js";
import fs from "fs";
const inp = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
function trainGen(seqs, context) {
  const m = new TinyTransformer(64, 32, 42);
  const loss0 = seqs.reduce((s, q) => s + m.loss(q), 0) / seqs.length;
  for (let e = 0; e < 200; e++) for (const q of seqs) {
    const g = analyticGrads(m, q);
    for (const n of ["emb","Wq","Wk","Wv","Wo"]) {
      const M = m[n], G = g[n];
      for (let r = 0; r < M.length; r++) for (let c = 0; c < M[r].length; c++) M[r][c] -= 0.3 * G[r][c];
    }
  }
  const loss1 = seqs.reduce((s, q) => s + m.loss(q), 0) / seqs.length;
  const toks = [...context], gen = [];
  for (let t = 0; t < 60; t++) {
    const p = m.forward(toks).at(-1);
    let best = 0; for (let i = 1; i < p.length; i++) if (p[i] > p[best]) best = i;
    gen.push(best); toks.push(best);
  }
  return { gen, loss0, loss1 };
}
// deterministic shuffle control (mulberry-ish LCG, seed 7)
let s = 7; const rnd = () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648;
const shuffled = inp.seqs.map(q => { const a = [...q];
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; });
console.log(JSON.stringify({ aigrim: trainGen(inp.seqs, inp.context),
                             shuffled: trainGen(shuffled, inp.context) }));
