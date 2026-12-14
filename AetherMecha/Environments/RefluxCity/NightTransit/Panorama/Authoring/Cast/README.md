# Night Transit · character study

This work branches from the 70-second Warmth Within the Abyss checkpoint **b6b4e9f8**. All new authoring files, Unreal packages and review media live inside their respective Cast folders. The two original characters, skeletons, animation takes, production sequences, lighting, tram, mix and completed cut remain at their original paths.

[Review and renders](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/Cast/Review.md) · [Jay Blender master](SK_Jay_Cast.blend) · [Ryder Blender master](SK_Ryder_Cast.blend)

## Open the study

In Unreal 5.8.4 open the following directory in the Content Browser.

    /Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Cast

| Map and matching Level Sequence | Range | Purpose |
| --- | --- | --- |
| L_Coach and LS_Coach | 716–921 at 24 fps | Original seated exchange. Set the playhead to 826 for the hero frame. The review MP4 carries the audio. |
| L_Study and LS_Study | 0, 1, 2 and 3, 4, 5 | Revised Jay then Ryder at 0°, 42° and 90° from frontal. Each angle has a single frame. |

The reference stills remain available in the review directory. The Blender masters contain the edit meshes and expression keys. The matching FBXs are the skeletal import files. Unreal owns the final surface graphs, the strand groom and the shot lighting.

## Design and method

[CGWORLD's anime character modeling panel](https://cgworld.jp/feature/202002-atsuc2019-03.html) describes separate eye shadow control, layered hair and checks on how shoulders and clothing behave in motion. Here the eye treatment uses a material gradient and separate sclera and catchlight controls. The physical carriage lights still shape the face. [Junya Motomura's GDC presentation on stylized character rendering](https://media.gdcvault.com/gdc2015/presentations/Motomura_Junya_GuiltyGearXrd.pdf) informed the cycle of adjusting facial planes and checking the rendered silhouette and shading together. The visual references for the actual designs are the local Jay flight bomber and Ryder masters.

- The rig inventory records counts, polygon structure, materials, UV channels, key names, weight totals and bounds. Only the face skin triangles receive new edge vertices, growing from 784 to 2,926 skin vertices on each actor. Facial edits are implemented in [faces.py](faces.py). Both characters preserve the perimeter during relaxation and apply the same edit to each expression. Cheek normals blend only over broad skin.
- Ryder retains 6,403 six-vertex beard tufts within the expression mesh and 5,550 clipped scalp tufts. The material in [barber.py](barber.py) uses his face UV layout to soften the beard boundary. The new ear relief has its own skin slot. His jacket uses the Ruby bomber's continuous armhole pattern refitted for his build and short sleeves. Trim weights follow the supporting cloth through local barycentric interpolation. The workwear redesign was limited to the test actor.
- Jay retains the existing Ruby lettering, orange piping, blue eyes, beanie and CapTuck grooming. The material system uses the existing JayField twill, wax and binding sets for color, tangent detail and roughness. See [shaders.py](shaders.py) for the shared parent graphs and per-actor settings, [finishing.py](finishing.py) for the final tint, ear-slot binding and restrained subsurface weight.

## Checks and limits

- [Blender checks](RestPose.json) compare the source files and saved revisions. Each has the same 91 bone names, parent relationships and rest matrices. Maximum recorded vertex weight sum error is 0.000001. Each of the 54 non-basis shape keys still has nonzero displacement. The table records peak millimeter displacement before and after, which changes locally with the sculpt.
- [Unreal checks](Validation.json) compare all 88 resolved bindings and 13 camera sections including the handle. Both test meshes use their existing skeletons and original Warmth animation clips. Their 54 morph names per actor match the imported production sets. The preview exercises five vowels, mouth lift, brow change and blinking. Three-frame sampling shows about 5.4° and 6.0° head travel from start, 2.0° and 1.5° left shoulder travel and stable seated hips for Jay and Ryder respectively. These checks cover the excerpt. Extreme expressions were checked for mesh data integrity only.
- [Frame checks](Print.json) record the matched EXR camera and sample metadata. The production print at 826 uses a 39 mm lens, 2,560 × 1,440 pixels and 2 × 40 samples. The neutral setup uses white rectangular sources and front bounce, 79 mm, 1,280 × 1,280 and 2 × 12 samples. The archived original two-shot print was verified against the linear source. The print factor was 0.85 on all stills.
- [Motion checks](Performance.json) cover the 206 finite 1,600 × 900 linear frames, 1 × 5 Lumen samples and the two expected cuts at 798 and 882. No identical consecutive images were found in the downsampled scan. The MP4 decoded in full. The original mix was excerpted from 716/24 seconds and encoded to AAC for review. The decoded mono waveform correlation over 8.58 seconds at 16 kHz was 0.99984 without an offset.
- Unreal warned of incomplete FBX bind poses and immediately reported valid poses on both imports. Some editor runs faulted while finalizing Python after saving. The independent reload and validation passed. One Vulkan device loss occurred at window teardown four seconds after Movie Render Queue completed the final two-shot. The EXR read successfully, passed the finite pixel and metadata checks, and was visually inspected. The subsequent Lumen render exited cleanly. The launcher now flags shutdown errors. Leave GPU headroom when repeating the review.

## Reproduce

The MRQ assets already exist. From this directory on the workstation, use the saved maps to render the revised versions. The toolchain needs Blender 5.3, Unreal 5.8, FFmpeg, Python with NumPy, Pillow, OpenCV and OpenEXR, and the DM Mono and Space Grotesk fonts. The grading scripts reuse the sibling Warmth and Undercurrent modules.

    bash run.sh RefinedPath PairPath Lines
    python3 deliver.py
    python3 motion.py
    python3 archive.py

To reproduce the inspection without GPU rendering, use the archived EXRs on a clean checkout with empty Cast scratch space. Extract the files under Linear/Reel into UnrealProjects/AetherMecha/Saved/MovieRenders/Cast. Run deliver.py and motion.py with the above dependencies. To rebuild a study from the original source actors in a fresh working copy, run the following in order. The original and revised neutral jobs share a stage, so the original views must be recorded before the revised meshes are installed. The saved checkpoint opens on the revised meshes.

    blender -b --factory-startup -t 6 --python-exit-code 1 -P inspect_cast.py
    bash run.sh inventory.py original.py Meter OriginalPath
    bash sculpt.sh
    blender -b --factory-startup -t 4 --python-exit-code 1 -P validate_blender.py
    bash run.sh bring_in.py dress.py finishing.py barber.py Check CheckSeat
    bash run.sh RefinedPath PairPath Lines

The EXR reel is stored in three parts in the second-drive asset vault. GitHub stores the source code, notes and asset pointers. Return to the Warmth map for the prior sequence. No production asset swap is needed.
