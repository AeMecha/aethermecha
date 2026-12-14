# Off the Clock · Character movement

[Watch the cut and inspect the actions](../../../../Renders/RefluxCity/OffTheClock/Polish/Review.md) · [Previous approved version](../Refinement/README.md)

This branch starts at `7fced96f`. The edited levels live under `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Polish`. Open each level alongside its matching sequence, enable Camera Cuts and play from local frame zero. The edits leave the source maps, blocking, delivery animation sources, props, dialogue takes and approved cut intact.

| Level | Sequence | Global first frame | Duration at 24 fps |
| --- | --- | ---: | ---: |
| L_Workshop | LS_Workshop | 0 | 888 frames |
| L_Delivery | LS_Delivery | 888 | 444 frames |
| L_Supper | LS_Supper | 1332 | 984 frames |

## Character controls

- The two original Blender armatures each have 91 bones. [Skin.json](Skin.json) counts vertex influences above 0.1. Run `blender -t 4 -b -noaudio -P examine.py` to repeat the inspection. The source meshes and weights stay intact. The arm solver uses the existing bind rotations and pole targets in character space.
- [hands.py](hands.py) supplies eight reusable hand shapes. Each row specifies proximal, middle and distal flexion, spread and opposition. [perform.py](perform.py) mixes the poses, offsets the pressure across digits, registers fingertips against controls and shapes the wrist and elbow around the contact. Change these poses before baking another take. Keep the key travel driven by the same curves as the fingertip contact.
- [stride.py](stride.py) samples the project’s MF_Unarmed_Walk_Fwd through Unreal's AnimPose API. [stride_fit.py](stride_fit.py) transfers the motion of the pelvis, torso, feet and hands in step phase. World-space foot targets keep the stance leg planted. Arm swing gives way to two-sided support while carrying. This is a hybrid offline retarget with Unreal animation controller keys, without an additional runtime Control Rig or IK Retargeter asset.
- The fingertips, lip and carton are coordinated in prop space. The lid and topping pieces follow separate hinges and arcs. The bite uses a shared slice transform and a timed visibility handoff. Adjust the mouth curves in [score.py](score.py) together with the tilt, withdrawal, nod and eye timing in perform.py.
- The dark walnut hair material and practical light adjustments live in [dress.py](dress.py). [balance.py](balance.py) runs on the scene-linear frames ahead of the inherited Night Transit display transform. The controls, groom and food source geometry came from the previous [Refinement branch](../Refinement/).

## Rebuild on this workstation

Use the saved maps for routine playback. These commands rebuild the experimental copies and overwrite only their generated outputs. Keep the original Refinement MP4 available for the audio stream and comparisons. The build uses the existing Contacts, AlOffice, NightTransit and DreamsTunnel tools and the local Unreal 5.8 installation. The Python environment needs NumPy, SciPy, OpenEXR, OpenCV and Pillow.

```bash
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
bash editor.sh stride.py
"$py" score.py
bash build.sh Workshop Delivery Supper
bash editor.sh verify.py
"$py" audit.py
python3 mrq.py WorkshopReview DeliveryReview SupperReview
for part in Workshop Delivery Supper
do
    "$py" review.py "$part"
    "$py" contacts.py "$part"
    "$py" previews.py "$part"
done
"$py" check.py
```

Review the individual actions and consecutive frames first. The controls and exact timings are in [ContactChecks.json](ContactChecks.json) and [Reopened.json](Reopened.json). The checks target bones before engine compression. For an isolated correction, rebuild and rerender the affected reel, then recheck all three. Once the actions pass review, run the following.

```bash
"$py" finish.py
"$py" compare.py
python3 mrq.py WorkshopPath DeliveryPath SupperPath
"$py" stills.py
python3 mrq.py WorkshopMotionPath DeliveryMotionPath SupperMotionPath
"$py" matched.py
```

The motion presets are saved in the new project folder. Use `bash editor.sh motion_jobs.py` only to regenerate them. On this machine the headless Python editor occasionally faults during Py_FinalizeEx after writing assets. Check for Python errors, verify that all expected assets saved, then load them in a fresh process before rendering. MRQ runs independently with Vulkan. Review and Path Tracer scratch frames live in `Saved/MovieRenders/Polish`. The archive contains six representative linear EXRs.
