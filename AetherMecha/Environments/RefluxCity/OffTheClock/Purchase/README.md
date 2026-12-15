# Off the Clock · Purchase

[Matched 1080p A/B](../../../../Renders/RefluxCity/OffTheClock/Purchase/Ratchet.mp4) · [Simultaneous half speed](../../../../Renders/RefluxCity/OffTheClock/Purchase/HalfSpeed.mp4) · [Cut inspection](../../../../Renders/RefluxCity/OffTheClock/Purchase/Cut.png) · [Overhead and low angles](../../../../Renders/RefluxCity/OffTheClock/Purchase/Contact.jpg)

Open L_Workshop with LS_Workshop under /Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Purchase. The comparison runs frames 216–503 twice at 24 fps. Accord plays first, then Purchase at 12 seconds. The three frames before Jay are at 10.417–10.500 and 22.417–22.500. Both reels share their terminal head and Jay tail. The half-speed review stacks Accord above Purchase and is silent.

The reaching hand had been released while the other was still in its path. The left hand now clears the dial and supports Ryder on the fluted cap through the cut. The right hand purchases the handle in a staggered curl, lifts the tool, seats it on the adjuster and drives two strokes of 32 and 18 degrees. The return beats ride Teeth and Pawl at frames 344 and 411. A fixed socket axis, lighter ratchet recovery, shoulder lead, finger clearance in palm space and a small chest shift let the head stay engaged in conversation. The hands clear each other before the cut without a new camera or a shortened gesture. The mesh copy uses the Accord sleeve weighting with 24 workshop-specific corrective shapes. It appears only during frames 218–468. Accord takes over again for the later sigh and glance as before. The approved sequences and receipt are untouched.

## Checks

The reopened Unreal asset agreed with the predicted joint centres within 0.001 mm. For the final three frames the nearest sampled vertices across arms were 12.74, 12.56 and 12.43 cm apart. A forearm-to-middle-knuckle bend proxy from 250–468 peaked at 20.5° left and 32.6° right, down from 70.9° and 52.9°. No tracked digit-to-digit or arm-to-fixture edge crossings were detected at the 251 displayed poses. The socket root stayed 1.3 mm above the adjuster origin with coincident lateral axes and matching angle through 313–424. The turning handle is independent. Nearest sampled finger-to-profile distances were within 0.65 mm during the hold. For frames 224–468 the tested jacket trim crossed the near sleeve on 221 frames of the original, 206 with motion alone and zero with corrections. See [results](Checks.txt).

Rendered in Lumen at 1080p with three temporal samples and the established EXR treatment. Both 48 kHz AAC halves correlate above .9999 at zero lag with the same approved PCM. Normal, half speed, frame deltas and alternate views supplement the skin tests. These are sampled rigid-contact and linear-skin tests, excluding shared webs, untested surroundings, compression and subframes. No continuous collision guarantee. The Linux editor reported a Python shutdown crash after saving. An independent editor reopen, animation readback and fresh renders completed successfully.

## Rebuild

Follow the Meridian, Aside and Accord preparation steps for their generated caches. The saved UE sequences and MP4s are usable without these scratch files.

```bash
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
k=../../NightTransit/Panorama/Authoring/KiKi
bash editor.sh motion_jobs.py
blender -b --factory-startup --python-exit-code 1 --python fixtures.py
"$py" stroke.py
"$py" textile.py test
"$py" textile.py
blender -b "$k/SK_Ryder_KiKi.blend" --python-exit-code 1 --python tailoring.py
bash editor.sh direct.py
bash editor.sh scout.py
bash editor.sh verify.py
"$py" sleeves.py
"$py" checks.py
"$py" mrq.py WorkshopBefore WorkshopAfter WorkshopWitness
"$py" film.py
"$py" quality.py
```
