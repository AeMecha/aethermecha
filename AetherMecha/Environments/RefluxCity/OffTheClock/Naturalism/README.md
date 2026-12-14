# Off the Clock · Naturalism

[Play the matched motion trials](../../../../Renders/RefluxCity/OffTheClock/Naturalism/Trials/Before_after.mp4) · [Original cut and setup](../PerformanceV2/README.md)

The branch `experiment/off-the-clock-naturalism` starts at `9a91eebb`. Use `checkpoints/off-the-clock-naturalism-trials` for the editable scenes and validation clips. This fork adds no global settings or changes to the original skeletal meshes. The old compositions, level files and recordings remain in PerformanceV2.

Open the corresponding level and sequence under `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Naturalism`. Enable Camera Cuts and play from zero. Sequence numbers below are local. The movie runs at 24 fps.

| Level | Sequence | First film frame | Frames |
|---|---|---:|---:|
| L_Workshop | LS_Workshop | 0 | 888 |
| L_Delivery | LS_Delivery | 888 | 444 |
| L_Supper | LS_Supper | 1332 | 984 |

## Hand study

[Blender measurements](Anatomy.json) include the bind bases, dominant influences, bounding boxes and material coverage. The actors share a relatively long middle chain of 4.07, 2.51 and 2.75 cm from knuckle to tip. Wrist to middle knuckle is about 7.35 cm. The end pad has about 1.18 significant influences per vertex compared with 2.28 at the middle segment. Jay’s glove and skin share articulating digits. Ryder has bare skin. Neither skeleton supplies anatomical stops. A long last segment presented almost straight, splayed fingers and a high wrist made the original reach look especially rigid. The shape and the pose both mattered.

[proportions.py](proportions.py) shortens in local Y along each digit with a separate terminal adjustment. It preserves palm width, thumb base and joint radii. Use the same scale in forward kinematics and the sequence writer. [hands.py](hands.py) defines relaxed, typing, grip, switch, release and support poses including thumb opposition. [perform.py](perform.py) layers movement across knuckles and adjusts the wrist, elbow direction and working end of the hand together. No weight edits are shared back into the cast. Check [neutral and work lighting](../../../../Renders/RefluxCity/OffTheClock/Naturalism/HandStudy.png) and the angular ranges in the render folder before reusing on a different rig. The range report measures rotations from bind, not automatic joint constraints.

## Retarget and acting

- [stride_fit.py](stride_fit.py) samples the existing CMU 07_04 walk from TheRuby/SpyderTunnel/Source/SlowWalk_07_04.npz and normalized rise and sit curves from CMU 14_31 in [Chair.json](Chair.json). This retains hip roll, rib counterrotation, foot swing and arm rhythm. An authored route, world-space planted feet and corrective IK fit the garage, entrance and table. Turns and braking are tailored. Carton support uses authored hand targets over the stride. Supper 239 to 240 remains an editorial skip along the route.
- [capture.py](capture.py) can regenerate Chair.json from the [CMU database](https://mocap.cs.cmu.edu/) C3D using Python with c3d, NumPy and SciPy. Use the stored curves for the normal build. The optional extraction checks 2,094 optical samples at 120 Hz and ignores an inconsistent unused analog header with python -O.
- The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- [haircut.py](haircut.py) keeps the swept cloud fringe and light-brown material. Compression is confined to the crown. Staggered overlapping guides fill the sides and back. See [four angles](../../../../Renders/RefluxCity/OffTheClock/Naturalism/Jay.png).
- [blocking.py](blocking.py) holds shared views as the characters continue working and eating. The couch band responded to the angle and size of the existing overhead practical. [dress.py](dress.py) broadens that source for Supper while retaining the short hair, hairline, shadows and skin material.
- [supper_detail.py](supper_detail.py) provides a flexible slice and scalloped missing tip. Supper 619 is the mesh handoff during jaw closure. [score.py](score.py) coordinates the facial response and retains the existing dialogue and room mix.

## Rebuild and check

Use the saved sequences for playback. To rebuild, work in this folder on the original workstation with the Blender, Unreal 5.8, Alembic, FFmpeg and audio dependencies from PerformanceV2. The temporary package location may need restoring after reboot. The neutral and original comparison levels use the same light and pigment. Reimport edited meshes or grooms if an existing asset of the same name is reused. The matched trials require the prior review reels. The motion and sound audits also use the original scratch JSON and WAV files in Saved/MovieRenders/PerformanceV2.

```bash
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
blender -b -t 4 --python-exit-code 1 -P anatomy.py
bash groom.sh
blender -b -t 4 -noaudio --python-exit-code 1 -P supper_detail.py
"$py" score.py
bash build.sh Workshop Delivery Supper
TAKES="Dream Previous Neutral Study" bash editor.sh play.py
bash editor.sh bench_jobs.py
bash editor.sh verify.py
for job in audit posture motion_check
do
    "$py" "$job.py"
done
blender -b ../Contacts/Delivery.blend -t 4 --python-exit-code 1 -P collision.py
tests="WorkshopKeys WorkshopDial WorkshopSwitch DeliveryWalk SupperBack SupperBite SupperShadow SupperWide"
python3 mrq.py $tests StudyKeys StudyDial StudySwitch NeutralTest PreviousTest DreamTest
"$py" proof.py $tests
bash pace.sh $tests
for job in hair_compare neutral reel
do
    "$py" "$job.py"
done
```

Inspect the comparisons before starting a full render. The validation presets are independent of the three full reel presets. Check [saved tracks](Reopened.json), [hand and foot contacts](ContactChecks.json) and [impact](Collision.json). The Linux editor encountered a Python teardown fault after saving presets. Verify on a fresh launch and look for the expected frame numbers and complete outputs from MRQ.

```bash
python3 mrq.py WorkshopReview DeliveryReview SupperReview WorkshopPath DeliveryPath SupperPath
for part in Workshop Delivery Supper
do
    "$py" review.py "$part"
    "$py" contacts.py "$part"
    "$py" previews.py "$part"
done
for job in check finish preserve compare stills
do
    "$py" "$job.py"
done
```
