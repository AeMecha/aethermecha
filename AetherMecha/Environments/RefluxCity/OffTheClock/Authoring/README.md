# Off the Clock · Transfer 06

[Stage A review](../../../../Renders/RefluxCity/OffTheClock/Home/Review.md) · [Audio and shot inventory](ShotInventory.md) · [Editable Blender set](TransferSix.blend)

This study branches from Lock Nine Nightglass at `37726d24`. Its four still cameras show a converted service bay, a shared sightline between Jay and Ryder, the unfinished rig and the landing. Transfer 06 is a working location name. The episode assembly is untouched.

## Inspect in Unreal

Open `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/L_TransferSix`, then `LS_TransferSix` in the same folder. Lock the viewport to Camera Cuts in Sequencer and scrub one frame at a time. At 24 fps the four one-frame cuts are easy to miss in playback.

| Frame | Camera | Lens on 36 mm sensor | Aperture | Focus |
| --- | --- | --- | --- | --- |
| 0 | Home | 20 mm | f/8 | 3.95 m |
| 1 | Engineers | 22.5 mm | f/11 | 2.24 m |
| 2 | Project | 22.5 mm | f/8 | 3.96 m |
| 3 | Threshold | 24 mm | f/6.3 | 3.20 m |

The seated references use KiKi source frames 712 and 861, respectively, held at near-zero speed for sampling. Both skeletal assets retain their 64 morph targets. Seats.json records poses and the material overrides read from the Nightglass carriage, including Ryder’s blue irises and orange lenses. Jay retains his cap groom. These are scale and eyeline studies. The hands rest, the screens show fixed artwork and the shutter is raised for the reveal. There is no timed performance, audio track or physical interaction in this sequence.

## Reproduce on the production workstation

Run from this directory with Unreal 5.8, Vulkan and a Python environment containing OpenEXR, NumPy, SciPy, OpenCV and Pillow. Keep the sibling Night Transit Warmth, Hush and Undercurrent tools available. The map and three Movie Render Queue presets are saved. Path tracing flags apply only to the launched render process.

```bash
bash editor.sh verify.py
python3 mrq.py Layout ProofPath HomePath
python3 print_stills.py Layout
python3 print_stills.py ProofPath
python3 print_stills.py HomePath --print
python3 boards.py
```

The Layout job uses Lumen at 1280 × 720. ProofPath runs at 1440 × 810. HomePath uses 2560 × 1440 with two spatial and 64 temporal samples for each still. Scratch outputs and logs go under the project's Saved/MovieRenders/OffTheClock. The print step validates camera, frame, dimensions and sample counts, copies the scene-linear EXRs and develops a display PNG with the Warmth transform and Hush grain. The review boards use those finished images at their original aspect ratios.

## Rebuild only on a working branch

The following steps regenerate the source assembly, meshes, screen artwork, review actors and sequence. Save hand edits separately before rebuilding. The Blender file contains the custom set and rig with fabrication colors. Final shading, stock props, cast, cameras and lights live in Unreal.

```bash
python3 diagnostics.py
bash model.sh
bash editor.sh survey.py
bash editor.sh home.py
bash editor.sh verify.py
```

Blender uses the shared Pressure House fabrication library through Hush. The 28 FBX modules include separate wheel assemblies, suspension, chassis, cab, diagnostics, cooling hardware, a shutter and two display surfaces. Use the metric home_origin field in Modules.json for placement in Unreal, multiplied by 100 for centimetres. The original fabrication pivot follows the Blender convention. Screen typography uses DejaVu Sans Mono. Reimport reads FBX modification times against stamps in the scratch directory.

The set shares the Hush rail finishes and upholstery, Pressure House concrete and metal, transit laminate, Condenser 04 seals and repairs and the existing quarters textures. The reclaimed seat, stool, galley, locker and repair bench are project assets. The desk surface, throw and equipment casings have local material variants. No downloads or purchases were required.

Reopened.json records the fresh editor check of camera and cast bindings, character overrides, module locations, active material sections and screen centres. The landing and threshold each keep one unused slot from reimport. Neither is drawn. Collision is disabled for staging. Door motion, standing and walking clearance, hand contact, drone and dinner props, facial work and sound editing await Stage A approval.
