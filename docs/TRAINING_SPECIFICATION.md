# Training Specification — UAI
Evidence class: CONSTRUCTION. **No training has occurred. No dataset, checkpoint,
or parameter count exists to report (0/0/0 claimed).**

## Rule
Separate phases, separate baselines, inspect interference before integration;
never one combined loss by default; never train+eval on same examples as
generalisation; negative controls; human-rated labelled human-rated.

## Phases (each needs dataset+licence+split+baseline+metric before starting)
1 Visual/structural · 2 Motion representation · 3 Temporal · 4 Predictive
(JEPA-style candidate vs persistence/linear/learned baselines) · 5 Identity
consistency · 6 Physical/stylised · 7 Planning/construction · 8 Instruction/
creative control (SOUL/capacitor structured states as candidate features,
HYPOTHESIS) · 9 Evaluation/correction · 10 Integrated + efficiency.

## Per-experiment record (mandatory)
Research question, hypothesis, dataset+provenance+licence, train/val/test
splits (disjoint, burned sets excluded), model config + instantiated parameter
count (trainable/non-trainable/total/imported/newly-trained separately),
optimisation, checkpoint format+provenance, baseline, evaluation, expected vs
actual, limitations, reproducibility (seed, versions, hardware).

## Environment bound (OBSERVATION, Stage 0)
4 CPU, 7.8GiB RAM, no GPU/torch. Feasible now: deterministic geometry, small
CPU models, synthetic experiments. Large training/video diffusion infeasible
here; claiming otherwise would be fabrication. External pretrained models, if
ever used, are imported provenance — never project-trained — and need licence
+ owner permission for large downloads/paid APIs.
