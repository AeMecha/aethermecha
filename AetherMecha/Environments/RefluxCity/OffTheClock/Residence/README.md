# Off the Clock · Transfer 06 residence

[Review the four stills](../../../../Renders/RefluxCity/OffTheClock/Residence/Review.md) · [Blender assembly](Residence.blend) · [Original Stage A](../Authoring/README.md)

**Stage A is awaiting review.** The residence sits alongside the existing `23f179cd` set. Both versions use the same four camera transforms, lenses, focus distances, apertures and sensor sizes. They share the character assets, poses, material overrides, remote archive and diagnostic screens. The screen text is provisional set dressing. The cause of the blackout remains open.

## Open in Unreal

Load `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Residence/L_Residence` and open `LS_Residence` in that folder. Enable Camera Cuts and scrub the four single frames at 24 fps. The rig and doorway cameras retain the names Project and Threshold. These are held scale references. There are no new performance or sound tracks. The older `L_TransferSix` and `LS_TransferSix` stay available one directory above.

| Frame | Print | Lens | Focus | Aperture |
| --- | --- | ---: | ---: | ---: |
| 0 | Home | 20 mm | 3.95 m | f/8 |
| 1 | Engineers | 22.5 mm | 2.24 m | f/11 |
| 2 | Rig | 22.5 mm | 3.96 m | f/8 |
| 3 | Doorway | 24 mm | 3.20 m | f/6.3 |

## How the layer is assembled

[Residence.json](Residence.json) records the 32 local mesh modules, replaced groups, light centres, print sizes and mount locations. The other set assets reference the earlier passes. Source/Prints holds byte-identical copies of the four supplied works. Each is packed in Blender and imported independently in sRGB. The printed image drives base color directly. Canvas weave affects the roughness and normal only. A subdivided sheet preserves the full UV range through the corner lift. Change the per-print instance to swap a print of matching proportions. The material and bulb variants live only in the residence folder.

The Blender assembly uses fabrication colors. Unreal supplies the final finishes, stock furniture, actors, light and cameras. The hand-strung fixtures have individual sockets and limited light radii. Rig changes stop at the service cover, cabling, clips and work tray. The original truck assembly stays available. The private plate and bell live on the room side of the existing transfer frame.

The shutter is saved open. [travel.py](travel.py) maps an opening fraction of 0 to 1 onto 16 separate movable sections. Their rollers travel around a 46 cm radius above the entrance. The 67 mm rigid cores, pressed exterior faces and soft seals share a 144 mm pitch. In an isolated editor session [check_door.py](check_door.py) tests positions in memory, then restores the opening without recording a take or saving. The physical panel collision is enabled. The door phone is a prop, with no runtime control binding. The rest of the set retains its cinematic collision conventions.

## Verification and rendering

Run from here on the production workstation. Use the Unreal 5.8 build and Blender 5.3 with the existing Night Transit and Pressure House sources. The finishing environment requires OpenEXR, NumPy, SciPy, OpenCV and Pillow.

```bash
(cd Source/Prints && sha256sum -c SHA256SUMS)
blender -b Residence.blend --python-exit-code 1 -P clearance.py
bash editor.sh verify.py
bash editor.sh check_door.py
python3 mrq.py Layout ProofPath HomePath
python3 print_stills.py HomePath --print
python3 boards.py
```

Layout uses Lumen. ProofPath and HomePath use the Path Tracer with process-local flags. HomePath writes four 2560 × 1440 frames at 2 spatial × 64 temporal samples under Saved/MovieRenders/Residence. The print step checks frame order, sample counts and finite scene-linear values before using the Night Transit Warmth print and Hush grain. The comparison script checks the frame metadata against the untouched Home folder. Regenerate the review checksums after any intentional revision.

The [blocking report](Clearances.json) samples walking paths at most 2 cm apart with a 1.01 cm safety deduction. It tests triangle bounds between 4.5 cm and 1.92 m above the floor, five imported furniture bounds and a seated Jay proxy. Shoulder-to-control distances use the recorded pose chains through the final middle finger joint. Knee clearances measure upwards from the joint centre. These are layout estimates. Dynamic cloth, carried objects, hand contact and character navigation still require performance blocking. [DoorChecks.json](DoorChecks.json) records each 3 cm radius Unreal sweep from the landing in centimetres. [Reopened.json](Reopened.json) records the saved actors, material slots and camera checks.

## Rebuilding the editable layer

On a working branch, run `bash model.sh` and then `bash editor.sh setdress.py` to regenerate the local geometry and replace the residence map and sequence. Keep the original Authoring files at their checkpoint versions. The builders extract their existing fabrication routines and use imported module timestamps in the scratch folder. Preserve hand edits before rebuilding. One Linux import reported a Python shutdown crash in Py_FinalizeEx after the save marker. Treat a nonzero editor exit as a failure and inspect the log. For this pass separate fresh loads, binding checks, collision tests and final MRQ renders all completed successfully.
