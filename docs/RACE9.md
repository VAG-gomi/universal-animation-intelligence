# Race9 — ART RESTORATION (2026-12-17)
Owner verdict: race8 code-drawn vector girl changed developed art,
shifted to trend. Race8 motion engine kept; vector character removed
as her. Protocol docs/RACE9_PROTOCOL.md sha256 48da8b1e… pre-registered.
Artist: image model painted 2 chroma-magenta parts sheets referencing
avatar (workspace/user/files/1002039962_0_qw60.jpg) + model-sheet-v1;
code only keyed/cropped/rigged. Source sheets examples/race9/source/.
Parts examples/race9/parts/: back_hair, head (face+bangs+sidelocks+neck
one unit, hatch blush, sweat drop), torso cardigan complete underneath
(no arms/hands baked), skirt plaid, leg+loafer, upper_arm sleeve,
forearm sleeve (empty, openings cropped), hand_open (5 fingers),
hand_fist. L/R mirrored reuse declared. Exactly 2 hands.
Rig src/uai/race9/rig.py + demo examples/race9/demo.html (2.0MB,
parts embedded base64, canvas drawImage per bone, FK/IK ported from
race8, spring-lag hair/skirt rotation, skeleton toggle, fps meter,
act buttons, frame step). No crossfade (grep globalAlpha=0), no
vector girl (only ground ellipse + skeleton overlay lines).
Bars: B1 hands=2 all 1380 frames PASS; B2 core transparent frac 0.0
idle/hears/wave/bow/walk, turn 0.072 (squash bound); B3 anchors by
inspection PASS (black long hair blue-grey, hatch blush, beige
cardigan buttons/pockets/ribbed, plaid navy/grey/red, brown loafers);
B4 idle sampled uniqueness 60/60; B5 demo grep PASS; B6 fps meter,
phone fps UNKNOWN owner gate. Tests 207 OK (203+4 race9).
Bounds: head one unit (no blink/gaze/blush channel visually; blush
painted fixed strong), leg one piece (no knee bend; walk leg rotates
hip->ankle), turn = facing squash (profile not painted), back hair
windswept-left painted pose rotates as unit, proportions engine-short
(head large vs legs), torso V shows back-hair behind, sleeve segment
seam visible at extremes. Likeness UNKNOWN — owner eye gate.
Not pro, not general UAI. Space publish = parent action.
