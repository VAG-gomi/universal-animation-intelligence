# Data Model — UAI
Evidence class: CONSTRUCTION; Stage-2 subset IMPLEMENTATION in `src/uai/model.py`.

## Conventions
- Coordinates: 2D, x right, y down (SVG), unit = abstract body unit; pelvis origin.
- Angles: degrees, 0 = segment pointing down (+y) for limbs / up for spine chain
  as defined in planner; sign clockwise positive. Joint limits in degrees.
- Time: seconds float, t=0 first frame; frame index = round(t*fps); fps int >0.
- Versioning: `version` string in every scene/project; breaking change bumps major.
- IDs: stable strings; identity ID separate from pose/appearance state.

## Entities
Project{version, scene, frames[], evaluation, provenance} ·
Scene{version, instruction, character{id,identity_anchors[]}, action,
duration_s, fps, keyframes[], constraints{joint_limits}} ·
Keyframe{t, angles{joint:deg}} · Frame{t, angles, positions{joint:[x,y]}} ·
CharacterIdentity{id, anchors, anatomy{skeleton,bone_lengths,joint_limits}} —
identity ≠ pose ≠ temporary appearance ·
MotionTrack{joint, samples[(t,angle)]} · Event{t,kind,payload} ·
Camera{framing,position} (fixed in Stage 2) · Constraint{kind,limits,artistic_override} ·
EvaluationFinding{requirement,expected,observed,status,failure,affected,
evidence,proposed_correction} · Revision{id,parent,change,reason,evidence}.

## Validation rules (Stage 2, enforced)
Required fields present; duration>0; fps>0; keyframe times monotonic within
[0,duration]; angles numeric and joints known; identity anchors non-empty;
joint limits present for every actuated joint. Violations return error list,
never silently repaired.

## Not yet modelled (HYPOTHESIS / missing)
3D geometry/mesh/rig, appearance/lighting/materials, audio sync, physics
state, latent representations, memory stores, dataset/checkpoint provenance
records. Each enters only with contract + experiment + licence record.
