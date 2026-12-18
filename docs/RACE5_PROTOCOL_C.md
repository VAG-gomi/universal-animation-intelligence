# Race-5 protocol C — identity descriptor vs decoys + painted hand gate

Pre-registered 2026-12-17 BEFORE any race-5C scoring run or descriptor
inspection on the images below. No image, decoy, transform, weight,
threshold, or selection rule may be changed after seeing results;
failures/negative results are kept. Prior results stand unrescored:
pose anatomy 0/8 full-body, upper-body 5/8, hands detected 5 total
across 8 images, faces 2/8 (continuation round).

**Likeness is UNKNOWN throughout.** This round tests whether a fixed
image descriptor separates the known character images from decoys, and
whether a countable gate can be applied to painted hands via imported
landmarks. Neither licenses a same-girl identity claim: owner eye
remains the identity gate (6/6 bar unmet), and no face-recognition /
biometric identification is performed or claimed. Imported MediaPipe
models (pose/hand, Apache-2.0, `data/external/mediapipe/*.task`) are
Google's, frozen, trainable-by-UAI parameters 0, imported parameter
count not claimed. Runtime: `~/workspace/venvs/uai` (mediapipe 1.4.0)
if available; if unavailable, record that and score nothing.

## 1. Images (fixed)

Genuine set = the 8 `DEFAULT_IMAGES` from
`src/uai/perception/run_experiment.py` (owner_reference,
model_sheet_v1, avatar_activated, frame_idle, frame_working,
frame_making, frame_milestone, frame_waking). Reference image =
`owner_reference` only (canonical avatar; model sheet contains insets
that would contaminate a palette reference). Genuine queries = the
other 7. A missing file is recorded and excluded; no substitute.

Decoys (fixed, two kinds):
- **Other-avatar decoys (4):**
  `~/workspace/avatars/avatar-options-1797024823620611362-0-{1,2,3,4}.webp`
  (non-keyed originals only). These are candidate different characters;
  their true identity is UNKNOWN and is not asserted — they are decoys
  by construction (not the selected avatar), nothing more.
- **Anchor-breaking transforms of owner_reference (5), generated
  locally with PIL/numpy, deterministic:** hue shift +90°, hue shift
  +180°, grayscale, red/blue channel swap, colour invert. Structure is
  identical to the reference; only colour anchors (hair/cardigan/
  skirt/blush palette) change. A descriptor blind to colour MUST fail
  these; that failure is the point of including them.

Invariance controls (transforms of owner_reference that preserve
identity anchors, 3): horizontal flip, brightness ×1.10, Gaussian
blur radius 1.0. Registered expectation: nearer the reference than
anchor-breaking decoys; if not, kept as measured.

Negative controls: blank grey and seeded noise (as in perception
round). Expectation: far from reference, no pose, no hands.

## 2. Identity descriptor (fixed construction)

Per image, three components; no learned parameters:
1. **Palette (weight 0.5):** resize to 128×128 (PIL bilinear), HSV
   histogram H 12 bins × S 4 bins, L1-normalised. Distance =
   0.5·L1 difference of normalised histograms, in [0,1].
2. **Edge orientation (weight 0.3):** grayscale 128×128, Sobel
   gradients, unsigned orientation 9 bins weighted by magnitude,
   L1-normalised (zero-magnitude image → zero vector). Distance =
   0.5·L1 difference, in [0,1]. (Flip-invariant by unsigned bins up
   to bin mirroring; measured, not assumed.)
3. **Pose proportions (weight 0.2):** existing
   `proportion_descriptor` 6 ratios from MediaPipe pose landmarks
   (num_poses=1, confidences 0.5, as before). Distance =
   min(1, mean |log(ratio_a / ratio_b)|) over ratios finite in both.
   If either pose is undetected, component is missing: weights of the
   remaining components renormalise proportionally and the missing
   component is recorded per pair. Pose proportions are a descriptor
   only (identity_gate stays `not_established_by_pose`).

Combined distance = weighted sum of available components with
renormalised weights, in [0,1]. Weights fixed here a priori (colour
anchors are the character's strongest stated identity anchors —
stage-3 identity anchors are mostly colour/costume — hence palette
dominant). Face-landmark geometry is EXCLUDED from the distance:
face detection was 2/8 in the continuation round, too sparse to
score; face count is reported descriptively only if run.

Metrics (fixed): per-query combined + component distances to
reference; genuine distance list (n=7), decoy list (n=9: 4 other-
avatar + 5 anchor-breaking, also reported split by kind), invariance
list (n=3), controls (n=2). AUROC genuine-vs-decoy with lower =
genuine (ties 0.5), overall and per decoy kind. Margin =
min(decoy) − max(genuine). Verdict vocabulary fixed in advance:
`descriptor_separates_on_this_set` iff margin > 0;
`descriptor_does_not_separate_on_this_set` otherwise. No acceptance
threshold on distance is fitted or claimed; any threshold a future
round wants needs its own protocol. **Either verdict leaves likeness
UNKNOWN** — separation on 7-vs-9 images with in-family decoys is not
identity proof, and non-separation does not prove images differ.

## 3. Painted-anatomy hand gate (fixed)

MediaPipe Hand Landmarker, num_hands=2, default confidences, IMAGE
mode, on: 8 genuine images, 4 other-avatar decoys (descriptive),
blank/noise controls. Per detected hand, criteria fixed here, derived
from `src/uai/stage3/anatomy.py` (PHALANX, CURL_LIMITS,
MIN_FINGER_SEPARATION) — not tuned to these images:

Mapping: MediaPipe chains thumb 1-2-3-4, index 5-6-7-8, middle
9-10-11-12, ring 13-14-15-16, little 17-18-19-20; wrist 0.
Phalanx segments = thumb (2-3, 3-4), fingers (MCP-PIP, PIP-DIP,
DIP-TIP); wrist→MCP is palm, not phalanx. Segment-ratio and angle
criteria use **world landmarks** (3D, less foreshortening);
in-frame and fingertip-separation criteria use image landmarks.

Per-hand criteria (all must pass for `pass_bounded`):
a. exactly 21 landmarks;
b. ≥19/21 image landmarks within [-0.02, 1.02]²;
c. every phalanx + palm segment length (world) > 0;
d. each phalanx length / its finger total (world) within a factor
   2.0 of the PHALANX-expected fraction (perspective/extraction
   tolerance, registered);
e. finger total / palm length (wrist→middle-MCP, world) in
   [0.4, 1.8] per finger, thumb in [0.3, 1.2];
f. interior joint angles at PIP/DIP (thumb IP) in [60°, 180°]
   (= anatomy curl limit 110° → interior ≥70°, minus 10° registered
   measurement tolerance; degenerate <60° fails);
g. min pairwise fingertip separation (image) / palm image length
   ≥ 0.03 (merged/coincident-finger detector; below stage-3's
   0.012/0.19 ≈ 0.063 skeleton ratio to tolerate clutch/fist —
   a curled fist legitimately brings tips close, so this detects
   coincidence, not merging in general; bound stated).

Image-level verdict (fixed): expected hands = 2.
- 2 detected, opposite handedness, both hands pass a–g →
  `pass_bounded`.
- Any detected hand fails a–g, or 2 detected with same handedness
  (duplicate) → `fail`, failed criteria listed.
- <2 detected (and no detected hand failing) → `not_established`:
  hidden/undetected hands never count as correct (stage-3 rule).
Controls expectation: 0 hands → `not_established`, never pass.

Registered expectation: given hands detected 5 total / 8 images
previously, most images will be `not_established`; a `pass_bounded`
would still be bounded plausibility of extracted landmarks, NOT
proof painted fingers are correct (no ground truth; anime domain
shift; landmark accuracy UNKNOWN). Finger *count* in the painting
is only indirectly tested: the landmarker always emits 21 points
per detected hand, so a 6-finger painting could still yield a
passing 21-point fit — this bound must be stated in results.

Unit-test planted controls (synthetic, in tests): hand built from
PHALANX proportions passes; coincident fingertips fail (g);
one phalanx stretched ×4 fails (d); degenerate PIP angle fails (f);
0/1 hands → `not_established`; same-handedness pair fails.
Descriptor tests: identical image distance 0; hue-shifted synthetic
farther than flipped synthetic; missing-pose renormalisation;
AUROC on known lists.

## 4. Outputs (fixed)

Code `src/uai/race5/identity_hand.py`, tests `tests/test_race5c.py`,
results `examples/race5/identity_hand.json` (protocol sha256,
model sha256/bytes, per-image distances + hand verdicts, summary,
bounds, likeness UNKNOWN), doc `docs/RACE5C.md`, STATUS.md entry.
No tuning after scoring; follow-up needs a new protocol.
