# Researcher: Reel / Character Workflow — for Miss Shy Lady

Short, plain. No building. Avatar: long black hair, beige cardigan, plaid skirt.
Known FAIL to avoid: traditional 3D rigid mannequin — hard parts rotate, no soft
deformation, no hair/cloth lag, reads as doll/robot, not her.

## 1. Character design first: model sheet, turnaround, silhouette

- Model sheet = front / 3/4 / side / back (+ expressions, characteristic poses),
  same scale, guide lines at head/eyes/chin/waist/knees/feet, so every view is
  the same character. Orthographic, no perspective distortion.
- Proportions in head-units: head size sets age/style (big = childlike/charm,
  small = realistic). Lock numbers before modelling; check against sheet often.
- Silhouette test: fill black. Still recognisable? Arms/legs readable against
  body, negative space between limbs? If not, design/pose fails before detail.
- Appeal (Disney principle, Thomas & Johnston): not prettiness — clear simple
  shapes, large-medium-small variety, asymmetry, readable silhouette.
- Shape language: circle = soft/friendly, square = sturdy, triangle = sharp.
  Count lines: stripes/buttons/hair strands multiply work and boil.

**For her:** silhouette is the identity — long hair mass framing body, soft
cardigan volume, A-line plaid skirt flare. Turnaround must define hair length/
thickness from back (hardest view), cardigan hem/sleeve bulk, skirt length/flare,
head-unit count. If black-fill loses hair-vs-cardigan-vs-skirt separation, fix
shapes, not texture. Plaid is detail; it must not carry recognition.

Sources:
- https://eduhakimov.github.io/animatsiya/en/1_Maruza_darslari/07_Character_animation_personaj_yaratish_va_harakatlantirish_as.html
- https://flipanimation.app/guides/how-to-animate-a-cartoon-character/
- https://mahsan.app/library/fields/character-design/

## 2. Topology: edge loops decide deformation

- Topology = edge flow. It decides smooth bend vs pinching/crumpling.
- Mostly quads in deforming areas; tris/ngons pinch under subdivision/bend.
- Loops follow muscle/joint flow: concentric loops around eyes/mouth; minimum
  ~3 loops at elbow/knee/wrist/shoulder (one at pivot, one each side);
  radial loops at shoulder/hip/neck; length loops along forearm for twist.
  Keep poles (5+ edges) away from joints/creases.
- Model in A-pose (arms ~45° down) — shoulders deform better than T-pose.
  Joint pivots inside volume, not on surface.

**For her:** loops needed where cardigan sleeve bends at elbow/shoulder,
skirt hem/waist bends at hip, hair bends at neck/shoulder. A rigid mannequin
has no such loops/soft volume — that is a topology+skinning failure, not a
posing failure. Hair and skirt need their own loop direction (down/lengthwise)
so they can lag, not a solid block parented to head/hips.

Sources:
- https://www.yoursaathi.site/courses/animation/3d-rigging-lighting
- https://skillmd.com/skills/anthonyhanba-boop/blender-rigging-weights
- https://semenklenov.com/journal/rigging-in-cgi/

## 3. Rig, skin weights, weight painting

- Rig = skeleton + controls (FK rotate chain / IK pin end, switchable) +
  deformation. Skinning binds mesh vertices to bones by weights summing to 1.0.
- Weight paint: red 1.0 full, blue 0 none. Gradual blend between neighbours,
  no hard edge except truly rigid parts (glasses/armour = 1.0 one bone).
  Elbow crease ~50/50 upper/forearm. Auto-weights are a start, never finish;
  fix bleeding (knee bone pulling hip) and pinching by hand.
- Linear blend skinning loses volume past ~90–120° and candy-wrapper twists
  at wrist/forearm/shoulder. Fixes: twist bones distributing roll, dual-
  quaternion skinning, corrective shape keys / pose-space deformation driven
  by joint angle. Weights alone cannot fix extremes.

**For her:** cardigan/skirt/hair must NOT be 1.0 rigid to one bone (that is
the mannequin FAIL). They need graded weights + secondary bones/chains so
sleeve, hem, hair tips trail. Only small hard items stay rigid. Twist in
forearm (wave/hello) needs distributed roll or wrist collapses.

Sources:
- https://github.com/brianhearn/expert-pack/blob/HEAD/packs/blender-3d/workflows/character-animation.md
- https://www.varsitytutors.com/learner/subjects/blender/lessons/edit-weight-painting-to-improve-deformations-intro
- https://semenklenov.com/journal/rigging-in-cgi/

## 4. Pose test deformation (before any animation)

- A rig is judged by its worst pose, not rest pose. Test extremes first,
  one joint at a time, back to bind between, judge silhouette + volume,
  not just tearing. Render a contact sheet.
- Typical range: shoulder up 170°/forward 90°/back 60°/across chest;
  elbow/knee 140°; wrist ±70° bend, ±90° twist; hip forward 100°/side 60°/
  back 40°/deep crouch; spine/neck side 45°, twist 60°, forward 40°.
- Faults: pinching, volume loss, collapsing elbow/knee/shoulder, candy-
  wrapper, clothes poking through. Fix at origin: pivot/loops first,
  then weights, then correctives. Do not smooth a rig fault away.

**For her, minimum pose sheet:** hello wave (shoulder up + elbow/wrist),
bow (spine/hip + hair/skirt swing), sit/crouch (hip/knee + skirt),
arms across chest (shy pose, shoulder/sleeve), head tilt/turn (hair vs
cardigan collision). Pass = hair/cardigan/skirt keep volume, no poke-through,
silhouette still hers. Any rigid-block look = FAIL, stop, fix deformation.

Sources:
- https://skillmd.com/skills/anthonyhanba-boop/blender-rigging-weights
- https://raw.githubusercontent.com/scenario-labs/skills/HEAD/skills/dcc/maya/scenario-maya-deformation/SKILL.md

## 5. Animation principles: timing, spacing, anticipation, overlap, arcs

- Timing = how many frames; spacing = distance per frame. Close spacing =
  slow/ease, wide = fast. Linear spacing = mechanical. Ease in/out always
  for organic motion. Timing gives weight/personality before design.
- Anticipation: small opposite move first (crouch before jump, lean back
  before bow/hello) — prepares eye, shows hesitation. Overdone = pantomime.
- Follow-through + overlap: parts do not start/stop together. Child lags
  parent (shoulder → elbow +2f → wrist +4f → fingers +6f); hair/coat keep
  moving after body stops. Offset 2–4 frames; no twinning (both arms same).
- Arcs: limbs rotate around joints, hands travel curves, not straight lines.
  Straight interpolation = robot. Line of action: forward C = eager,
  back lean = reluctant/shy, vertical = neutral.
- Pose-to-pose: key poses (readable silhouette) → breakdowns → inbetweens;
  pencil/playblast test early, correct before polish. Body carries emotion,
  face confirms. Hips lead, head/hands follow.

**For her:** shy acting is timing — held pause, small anticipation, slow ease,
head/hair lag, cardigan/skirt follow-through 2–4f after torso. If hair, skirt
and body stop on same frame, it is the rigid mannequin again even with a good
model. Hello/bow/dance must differ in timing/spacing, not just joint angles.

Sources:
- https://tagordo.erkancerit.com/m/M2086
- https://university2u.com/arts/animation-film-craft/papers/foundations-of-animation/
- https://github.com/seanwinslow28/anima/blob/HEAD/.claude/skills/2d-animation-principles/SKILL.md

## 6. Reel presentation

- Quality over quantity; reel = strongest work only, weakest clip sets level.
  Short: ~45–90s first reel, ~1–2 min max. Best shot first (first 10s decide),
  second-best last. Cut shot-to-shot, no black gaps, simple 2–3s title card.
- Character reel shows character acting only: weight, physicality, overlap,
  squash/stretch, gesture / knowing when not to gesture, staging/story.
  Modelling/lighting clips dilute it. State your exact contribution.
- Consistent resolution/fps/audio; music supports, never competes; working link.

**For her:** one short reel, best acting beat first (e.g. hello or bow with
hair/skirt lag visible), then 2–4 supporting beats (walk/dance/sit/shy hold),
second-best last. No mannequin turntable, no topology/wireframe in character
reel (that is a separate generalist breakdown). If a clip shows rigid
deformation, cut it — one weak clip lowers whole reel.

Sources:
- https://www.cgchannel.com/2024/05/10-essential-tips-for-crafting-a-successful-demo-reel/
- https://www.creativebloq.com/advice/15-pro-tips-for-crafting-the-perfect-showreel
- https://fp.udit.es/en/showreel-de-animacion-como-construirlo-en-2026/
- https://drawntoanimation.com/your-first-animation-reel-what-to-include-and-what-to-skip/

## Bottom line for UAI

Order professionals use: design sheet/silhouette → topology loops → rig/weights
→ extreme pose test → timing/overlap animation → short best-first reel.
Skipping to rigid 3D parts + joint rotation skips steps 1–5, hence mannequin
FAIL. Her identity lives in soft masses (hair/cardigan/skirt) deforming and
lagging; judge every test by silhouette, volume, and lag — eye verdict last.
