# Race53 protocol pre-registered before scoring
LOCO 5 loops, anchors 0/15/30/45, rig K=12 race47, normalized deltas.
Phi = prev delta48 + fear4 + clock3 + cfhm hazard12. MAF: ridge beta
shared; psi_loop = shrunk per-loop residual bias; mechanism-only masks
psi. CFHM: part events speed>train q75; hazard ridge from neighbour
decayed event taps (0.5/0.8/0.95, spatial edges) + fragility - self
history; scales per-part delta magnitude by clip(0.5+hazard,0.5,1.5).
Aigrim: per-loop DeltaMLP specialists taskvec safe_apply (race52).
Integrated = 0.5*(maf_mech*cfhm_scale)+0.5*(taskvec*cfhm_scale).
LHE: families freeze/persistence/maf_mech/integrated; BIC weights from
train one-step SSE; ledger commits held MAE interval (train residual
sigma) BEFORE held scoring; EIG proxy = family prediction disagreement
per anchor, chosen vs random anchor entropy-drop after reveal.
Arms: integrated, no_cfhm, maf_mech, maf_full_oracle_psi(held psi =
leak-labelled diagnostic only), shuffled_psi, shuffled_edges,
taskvec, persistence, freeze. One-step MAE/cos + cfhm event AUROC +
ledger coverage + EIG vs random. Rollout warp video idle fold.
Bars: B1 integrated<shuffled_psi B2 integrated<shuffled_edges
B3 integrated<persistence B4 cfhm AUROC>0.5 and >shuffled_edges AUROC
B5 ledger coverage in [0.5,1] of folds B6 EIG entropy drop > random
B7 integrated spacing ratio in [0.5,1.5] rollout. PASS=all. Kill: if
B1+B2 fail, organs not attached usefully at n=4, stop integration
claims. Honest FAIL kept, likeness UNKNOWN, owner eye final.
