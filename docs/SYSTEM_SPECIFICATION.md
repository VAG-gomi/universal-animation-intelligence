# System Specification — module contracts
Evidence class: CONSTRUCTION; Stage-2 rows IMPLEMENTATION.

| Module | Purpose | Inputs → Outputs | Deps | Assumptions | Update permission | Failure | Metric / test |
|---|---|---|---|---|---|---|---|
| planner.parse_instruction | instruction→scene baseline | text → scene dict | stdlib | keyword actions wave/bow/reach/idle/shy_hide; unknown recorded | none (stateless) | unknown action → idle + recorded, never invented silently | parse tests |
| model.validate_scene | schema gate | scene → error list | stdlib | DATA_MODEL conventions | none | invalid → errors, no repair | validation tests |
| planner.forward_kinematics | anatomy construction | angles → joint positions | math | fixed bone lengths, 2D | none | unknown joint → error | bone-length constancy test |
| curves.sample_keyframes | temporal interpolation | keyframes,fps,duration → frames | stdlib | smoothstep, monotonic t | none | non-monotonic → validation error upstream | endpoint/midpoint tests |
| render.render_svg/export_project | construction output | frames → SVG / editable JSON | stdlib | stick/silhouette ≠ final art | writes only to given path | unwritable path → exception surfaced | file-existence test |
| evaluate.evaluate | structured verification | scene,frames → findings[] | stdlib | countable rules only | none | violation → FAIL finding with correction | planted-violation test |
| predict.run_experiment | prediction baseline | seed → MSE dict | stdlib, synthetic | linear+noise trajectories only | none | — | linear < persistence on linear motion |
| visual, physical, memory-learning, executive, JEPA | future modules | TBD by contract before code | TBD | not assumed | no parameter updates without training spec + experiment | not implemented = stated, not mocked | experiment plan |

Shared vs independent state: scene/frame representation shared across
planner/curves/render/evaluate (tested by round-trip tests); identity anchors
independent of pose; prediction experiment independent of construction.
No module may approve its own output: evaluator rules are independent of
planner construction, and owner eye is the external identity/feeling gate.
