# Off the Clock · Foundry

[Six matched motion tests](../../../../Renders/RefluxCity/OffTheClock/Foundry/Before_after.mp4) · [Integrated cut](../../../../Renders/RefluxCity/OffTheClock/Foundry/Off_the_Clock.mp4) · [Review notes](../../../../Renders/RefluxCity/OffTheClock/Foundry/Review.md)

The baseline is [Evening](../Evening/README.md) at `6d613897`. Foundry uses separate packages, animation, renders and review files. The two Git tags are `checkpoints/off-the-clock-foundry-trials` and `checkpoints/off-the-clock-foundry-v1`. The binary content requires the local LFS vault.

## Playback

Open the matching map and sequence under `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Foundry`. Enable camera cuts and play from zero with sound. Use the integrated film for uninterrupted playback across maps.

| Map | Sequence | Start frame in film | Local frames at 24 fps |
|---|---|---:|---:|
| L_Workshop | LS_Workshop | 0 | 0–887 |
| L_Delivery | LS_Delivery | 888 | 0–443 |
| L_Supper | LS_Supper | 1332 | 0–983 |

## Sources and controls

- [Blocking](blocking.py) keeps the audio cues in local frames and the cuts in local seconds. There are 2,000 samples per channel per frame. [Deck](deck.py) and [stereo](stereo.py) retain the existing playback and room perspective. Keep the I key, deck start and music cue together at frame 196.
- [Machine](machine.py) builds the truck assembly in Ratchet.blend. [Work](work.py) drives the grip, socket and independent fastener. [Tool checks](ToolChecks.json) compare the working axis and return intervals to the transients in both recordings.
- [Finger poses](hands.py) and [joint corrections](proportions.py) work with [performance](perform.py). [Mesh probes](surface_check.py) use the original weighted vertices exported by [surface extraction](surface_extract.py). The results in [SurfaceChecks](SurfaceChecks.json) estimate surface gaps in centimetres before UE compression. Negative means overlap. Finger pads can compress slightly at contact.
- [Stride](stride.py) reads the local Unreal MF_Unarmed_Walk_Fwd sequence. [Transfer](stride_fit.py) retimes two cycles and fits the result to Ryder’s planted steps and limb lengths. The rise and sit still use CMU 14_31 with authored contact corrections. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- [Collision](collision.py) samples the rigid delivery pieces in Blender. [Billow](billow.ush) describes the damaged motor plume. [Spring](spring.py) separates the couch cushions, and [dinner](supper_detail.py) supplies the topping and bite meshes. Keep the bitten slice and face curves synchronized at local frame 619.

## Reproduction

Use the saved packages first. On the workstation, the commands below assume the production Python environment and temporary dependency folder. Preserve the original Evening audio, films and scratch motion data for comparison. To regenerate mesh sources, use Blender in background mode with machine.py, corridor.py, spring.py or supper_detail.py and reimport the changed assets in Foundry. The build reuses existing imports by name.

```bash
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
"$py" score.py
bash build.sh Workshop Delivery Supper
bash editor.sh bench_jobs.py
bash editor.sh verify.py
for task in audit evaluate posture surface_check wrist_check motion_check
do
    "$py" "$task.py"
done
blender -b ../Contacts/Delivery.blend -t 4 --python-exit-code 1 -P collision.py
jobs=(WorkshopKeys WorkshopTool DeliveryFall DeliveryWalk SupperBack SupperBite)
python3 mrq.py "${jobs[@]}"
"$py" proof.py
bash pace.sh "${jobs[@]}"
"$py" reel.py
```

Compare each test at normal speed and inspect the contact frames before integrating the reels. Reopen any package saved immediately before an editor shutdown error. [Reopened](Reopened.json) records the map and sequence checks.

```bash
for part in Workshop Delivery Supper
do
    python3 mrq.py "${part}Review" "${part}Path"
    "$py" review.py "$part"
    "$py" contacts.py "$part"
    "$py" previews.py "$part"
done
for task in check finish preserve compare stills continuity
do
    "$py" "$task.py"
done
```
