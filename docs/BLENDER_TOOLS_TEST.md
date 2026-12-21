# Artist-grade sculpt tools — VM test (2026-12-20)

Ledger: kept approved settei sketch + thinking-animation reference; wrong section = tooling, not design. Tested only that section.

## Installed / found
- **Blender 4.0.2 installed** via apt (was absent). Headless `-b --python` works; Eevee render works (EGL warnings, still rendered).
- Sculpt Mode brush operators are viewport-dependent and crash/fragile in background mode — headless path is object ops: voxel remesh, Quadriflow retopo, Smooth/Inflate modifiers, Smart UV. True artist sculpt strokes need a live UI session (human or GUI automation), not headless code.
- **VRoid Studio**: Windows/macOS GUI only, no Linux/headless — cannot run in this VM. Licence: exported models may be sold/used commercially, but pixiv base/preset content is NOT CC0; character-creator apps need separate licence. https://vroid.com/en/studio/guidelines
- **MakeHuman**: core assets/exports CC0, app AGPL; realistic proportions, not anime. Not in apt; route is MPFB Blender add-on. https://static.makehumancommunity.org/about/license.html
- MeshLab 2020.09 available in apt (not installed; retopo/UV weaker than Blender Quadriflow+Smart UV).

## Test on sketch character (sculpt_template.glb)
Import → join → voxel remesh 0.02 → Quadriflow 8000 → Smooth modifier → Smart UV → Eevee front render: pipeline runs end-to-end.
Result: remesh **destroyed texture/identity** (holes, washed colours) — see blender_remesh_front.png. Tools alone do not sculpt likeness; they unify/retopo/UV a form an artist (or GUI sculpt session) must first shape. GLB re-export failed on armature joints (mesh-only export needed).

## Honest bound
Now we HAVE Blender. Missing piece is artist sculpt input: live GUI sculpt session against settei front/side, or a licensed anime base (VRoid export made outside VM) reshaped in Blender. Headless procedural code will keep producing reel style.
