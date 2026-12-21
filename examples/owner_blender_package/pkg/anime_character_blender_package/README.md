# Anime Cardigan Character — Blender Generator Package

This package is a **Blender-side character generator**, built from the supplied coloured character sheet. It is not a pre-rendered character image. Run the Python script inside Blender to construct an editable scene.

## What's included

- `build_anime_character.py` — main Blender scene builder. It creates the stylised character, separate body/clothing/hair/face objects, a humanoid armature, hand and finger bones, arm/leg IK controls, camera and lights. It then attempts to save a `.blend`, `.glb` and `.fbx` into `output/`.
- `textures/` — image textures for the blue-grey/red plaid skirt, oatmeal cardigan knit, ribbing, blue-black hair, skin and trainers.
- `make_textures.py` — optional script to regenerate the PNG textures (requires Pillow).
- `references/character_sheet_primary.webp` — the coloured sheet used as the primary design reference.
- `references/character_sketch_secondary.webp` — the monochrome sketch as a secondary reference.

## Build it in Blender

**Recommended:** Blender 3.6 LTS or Blender 4.x. The script uses Blender's bundled Python API and does not require third-party Blender add-ons.

1. Extract the ZIP to a normal folder. Keep `build_anime_character.py`, `textures/` and `references/` together.
2. Open Blender and switch to the **Scripting** workspace.
3. Choose **Open**, select `build_anime_character.py`, then press **Run Script**.
4. The script creates an `output/` folder beside itself. Look there for:
   - `anime_cardigan_character.blend`
   - `anime_cardigan_character.glb`
   - `anime_cardigan_character.fbx`
   - `build_report.txt`
5. Open the `.blend`, inspect the model from front/side/back, then test the IK controls before using it in an animation.

Alternatively, from a terminal in the extracted folder:

```bash
blender --background --python build_anime_character.py
```

## Rig controls

- `hand_ik.L` / `hand_ik.R`: move these bones to pose the arms with IK.
- `foot_ik.L` / `foot_ik.R`: move these bones to pose the legs with IK.
- `spine`, `chest`, `neck`, `head`: FK controls for the torso and head.
- Finger chains use names such as `index_1.L`, `index_2.L`, `index_3.L` (and matching names for the other fingers and right hand).
- Hair sway bones: `hair_back_01`, `hair_back_02`, `hair_back_03`, `hair_side.L` and `hair_side.R`.

The mesh is intentionally kept modular: jacket body, sleeves, cuffs, pockets, skirt, shoes, hair sections and facial details are separate objects. That makes material edits and silhouette corrections easier. The arm/leg segment meshes receive local joint blending, while many smaller clothing, face and shoe pieces remain rigidly attached to a principal bone for predictable editing.

## What is and isn't validated

The package contains the **generator source and texture assets**. Blender is not bundled, and this environment did not have a Blender executable, so I could not execute the `.blend`/GLB/FBX export here or visually inspect the generated result in Blender. Consequently, the output files are **not included as if they had already been generated**.

When you run the script, it writes a small structural report. A passing structural report only confirms that named objects, the armature, IK constraints and the plaid image were created. It does **not** certify final visual similarity, deformation quality, topology suitability, or a production-ready game rig. Please test the shoulders, elbows, hips, knees, wrists and fingers in Pose Mode and check the GLB/FBX in the target application.

## Reference fidelity and sensible next edits

The generator encodes the sheet's major design features: long blue-black hair extending below the waist, separated fringe and face-framing locks, oversized beige V-neck cardigan, dark buttons, two patch pockets, ribbed cuffs/hem, blue-grey plaid pleated skirt and pale trainers. This is a stylised procedural starting point, not a hand-sculpted recreation of every pencil stroke. After the first Blender build, the most valuable refinement pass is to compare the front, side and back silhouettes directly against `references/character_sheet_primary.webp` and adjust proportions and hair/clothing contours.
