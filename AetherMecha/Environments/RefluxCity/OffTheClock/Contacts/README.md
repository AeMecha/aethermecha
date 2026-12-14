# Off the Clock · Stage B

[Screening notes and stills](../../../../Renders/RefluxCity/OffTheClock/Contacts/Review.md) · [Approved Stage A](../Residence/README.md) · [Contact measurements](Measurements.json) · [Unreal reload checks](Reopened.json)

Open the following pairs from `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Contacts` in the production Unreal project. Open the level first and enable Camera Cuts in its sequence. Both use 24 fps.

| Level | Sequence | Frame range (inclusive) | Review |
| --- | --- | --- | --- |
| L_Preflight | LS_Preflight | 0–5 | Residence, Engineers, Rig, Doorway, Jay and the back of his head |
| L_Contacts | LS_Contacts | 0–2 | Remote archive, keyboard and trackball, garage test station |
| L_Contacts | LS_Contacts | 3–6 | Strike, landing, receipt and clearance for lift |
| L_Contacts | LS_Contacts | 7–10 | Parcel, lid reveal, repaired toppings, lifted slice |
| L_Contacts | LS_Contacts | 11–118 | Continuous impact preview. Start at 11, with 119 as the exclusive end |

Scrub the individual inspection frames. Play only the last range for motion. The supplied three-second crash starts at sequence frame 23, twelve frames into the clip. Use the Impact preset for that range. Movie Render Queue writes silent EXRs and flight.py adds the recording once. The saved sequence has its own matching audio section for editor playback.

## Continuity and control

Both maps use the existing full Cloud Layers groom fitted to Jay's head bone. The knit material is masked only on his local actor. [OffDuty.blend](OffDuty.blend) contains the slumped beanie with the source UVs. The hat stays on the coffee table. In the contact map the table's lower shelf holds the loose work items so that there is space to open the carton. The previous Residence and Transfer Six packages remain untouched.

[Delivery.blend](Delivery.blend) and [Parts.json](Parts.json) describe the modular prop sources. Final shading and assembly are in Unreal. [states.py](states.py) gives position samples in metres and rotation in degrees. [stage.py](stage.py) writes the keyed transforms, camera cuts, visibility tracks, materials and render presets. Adjust these sources on a new branch if rebaking. The two diagnostic screens use the prior provisional data, with a different selection and a bench test indication.

The exterior guard meets the shutter first. The damaged duct and its tilted rotor replace the intact version on the next frame. The carrier rolls over, lands on its crown pads and slides. A localized plume from [whorl.ush](whorl.ush) grows above the exposed motor and the rotor catches intermittently. The shell change is keyed. There is no live damage or fluid simulation. The smoke and intermittent blade motion are easiest to review in the motion clip.

The inverted carton lifts vertically between retracted catches. Turn it upright only after clearance. The lid pivots 104° about its rear fold. The loose topping layer follows the lid for the reveal, then returns to the pie. The eighth slice can be handled separately. These are prop positions for the next performance pass. The characters are held at their reference poses. Hand grips, carrying, scraping, biting and dialogue remain for Stage C.

## Verification and replay

Run from this folder on the production workstation with the project LFS objects present. The Python finishing environment needs NumPy, SciPy, OpenEXR, OpenCV, Pillow and FFmpeg. Machines without the mounted project paths will need the paths in the launchers adjusted.

```bash
bash editor.sh verify.py
blender -b Delivery.blend --python-exit-code 1 -P checks.py
python3 mrq.py HomePath PropsPath Impact
python3 print_stills.py HomePath --print
python3 print_stills.py PropsPath --print
python3 flight.py
python3 boards.py
```

The verification run loads the saved levels and checks camera matches, binding resolution, head attachment, morphs, section materials, sound timing and shutter collision. The Blender check uses the measured shutter plane, scripted transforms and contact meshes. It samples rotor travel, the flight path, the package extraction, workstation movements, reach and lid travel. Reach measures distance from the shoulder to the target relative to the arm length. It cannot certify a future animated hand pose.

For source regeneration only, run these before the checks in a disposable working copy. They write generated assets. Keep the supplied audio and existing project sources available.

```bash
blender -b --python-exit-code 1 -P cap.py
bash model.sh
python3 readout.py
bash editor.sh build.py
bash editor.sh stage.py
```

Some Unreal Linux authoring runs reported a Python weak-reference error in Py_FinalizeEx after saving. If that happens, inspect the individual commandlet logs under Saved/MovieRenders/Contacts and run verify.py in a fresh process before using any saved package. The archived levels both passed the independent reload and render checks.
