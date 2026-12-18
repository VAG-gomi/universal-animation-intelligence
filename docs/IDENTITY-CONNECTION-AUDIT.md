# Identity connection audit race31–33 (owner hypothesis)

Owner: "did you connected identity with other components that might be
the reason the frozen happens". Audit 2026-12-17, code imports +
counterfactual LOCO test (coef-space spacing, seed 0–2, gen 3–62,
cached race31 pose coef; panel numbers from RACE31–33/AUDIT).
Results: examples/race33/identity_connection_audit.json.

## Verdict: owner partly right
Identity was NOT connected to the other components in race32/33, and
the other components were not connected either — race31–33 is isolated
PC-score dynamics. Disconnecting identity removed the accidental motor
that was moving (and destroying) her in race31, exposing that no real
drive was connected. But reconnecting identity does not unfreeze her:
tested below, it explodes, or moves slightly and worse. Missing drive
is phase/intention/physical/creative + spacing-preserving channel,
not the identity descriptor. Freeze chain in RACE31-33_AUDIT stands.

## Connection map (imports + data flow, race31/32/33)
| Component | Connected? | Evidence |
|---|---|---|
| Identity descriptor (race30) | NO | never imported; no descriptor/anchor input or in-loop identity check (deep_numbers scores only) |
| Identity as offset | race31 conflated; 32/33 disconnected | 31: seed_score=(seed−global_mean)@comps, offset rotated as motion. 32/33: identity lives only in seed panel pixels, seed_velocity=proj(P2−P1) cancels it, unit-tested invariance |
| TRACE (race24) | NO | not imported; no chains/confidence/occlusion. Race33 "confidence" is inner-LOCO direction cos, not TRACE confidence |
| S_t (race29) | NO | not imported; no {G,A,P,M,C,E} input. Race29 S_t identity itself is UNKNOWN |
| JEPA | ablation only, not identity | 31/32: JEPA retrained on PC scores (race29 JEPA not reused); 33: no JEPA. Seed score input, no identity conditioning |
| Creative / capacitor / intention | NO | no desire/fear/charge/cap/leak, no act/beat input — nothing supplies intention drive |
| Physical simulator | NO | no COM/contact/support/secondary springs/gravity |
| Construction | seed + delta only | gen = seed_panel + delta_panel(delta_coef); identity preserved by addition, never consulted to shape motion |
| Attention / helper | delta/residual only | race22 attention on delta coef; helper on residuals; neither sees identity |
| Template (phase ID) | identity conflated | seed_score distance to train scores picks loop/phase; wrong loop every fold in race25 LOCO |

## Counterfactual test (mean 5 LOCO folds, coef spacing ratio)
| Arm | coef MAE | spacing ratio | reading |
|---|---:|---:|---|
| copy | 17.69 | 0.000 | frozen by definition |
| disconnected velocity ungated (race33 base) | 24.10 | 0.038 | frozen (panel ratio 0.027) |
| identity-as-state (race31) | 31.19 | 0.724 | moves — identity offset is the motor — destroys her (panel MAE 37.90) |
| identity-conditioned raw v'=[v,id]W | 4507.9 | 76.7 | explodes: 4 train id vectors, 5th unseen id extrapolates |
| identity-conditioned scaled+clipped (4 scale/ridge settings) | 27.6–27.7 | 0.066–0.073 | slightly more motion, worse MAE, still frozen |
| identity-conditioned wrong-id control | 28.12 | 0.066 | same as right-id: identity signal not used usefully |
| oracle seen-identity in training, state disconnected | 22.36 | 0.044 | knowing her in training does NOT unfreeze |
| template phase drive (train loops) | 25.69 | 0.477 | a drive source moves her (wrong loop/phase) |
| oracle true delta PC48 | 19.56 | 0.235 | even true motion through PC48 loses spacing |

Norms: identity offset score norm mean 10387 vs seed velocity 1322
(idle 12149 vs 382). Race31 motion energy was mostly identity offset
being rotated; race32/33 correctly removed it and velocity decays
(idle |v| 423 → 36 mid → 3 last).

## Causal reading
1. Disconnect is real and contributed indirectly: separation removed
   the accidental motor; no connected component replaced it with
   intention/phase/physical drive, so only decaying velocity remained.
2. Disconnect is not the root cause: oracle seen-identity still
   frozen; scaled identity-conditioning still frozen and worse;
   wrong-id equals right-id. Identity tells who/where, not how she
   moves next.
3. What unfreezes in test is a drive (template phase ratio 0.48) or
   true delta — both wrong/unavailable unseen. Next honest step:
   connect drive components (TRACE phase + S_t + creative capacitor +
   physical secondary) to a spacing-preserving construction channel,
   identity as constant anchor + evaluator check, bars re-registered.
   Do not reconnect identity into dynamics state (race31 disaster).
FAILs race31–33 stand unchanged; this audit changes no scored number.
