# Off the Clock · Identity and physical performance

[Watch the revision and review the checks](../../../../Renders/RefluxCity/OffTheClock/PerformanceV2/Review.md) · [Previous version](../Polish/README.md)

Checkpoint `checkpoints/off-the-clock-identity-v1` builds on `594837d8`. All levels, sequences, character animation, sound waves and queue presets for this revision live in `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/PerformanceV2`. Open the level and matching sequence, enable Camera Cuts and play from frame zero. Use the review movie for the continuous cut.

| Level | Sequence | First frame in film | Length at 24 fps |
|---|---|---:|---:|
| L_Workshop | LS_Workshop | 0 | 888 |
| L_Delivery | LS_Delivery | 888 | 444 |
| L_Supper | LS_Supper | 1332 | 984 |

## Working with the assets

- **Jay.** [haircut.py](haircut.py) starts with the cloud portrait. It preserves the swept fringe and adds overlapping groups around the temples, ears and collar. [groom.sh](groom.sh) writes the reusable Alembic source. Use GR_Jay_LayeredSweep and M_HoneyOak together on J_Bip_C_Head with the original facial rig. The three neutral sequences use the same pigment and lighting. For a beanie shot use the existing fitted hair and hat together. Disable the full groom for that costume. This cut leaves the hat on the table.
- **Hands.** The Blender sources have joint chains for individual digits. [Skin.json](Skin.json) records influence counts. The imported rigs do not supply finger constraints to solve contacts. The motion works in the bind basis with digit flexion, spread and thumb opposition defined in [hands.py](hands.py). [perform.py](perform.py) fits the arms to the contact targets. Keep an elbow direction distinct from the reach vector through the entire release. Near alignment caused a large elbow flip between plausible poses. Inspect the intervals as well as the poses. Preserve the original weights and lengths.
- **Walk.** [stride.py](stride.py) samples MF_Unarmed_Walk_Fwd in Unreal. [stride_fit.py](stride_fit.py) uses its rhythm and body movement with planted world targets, a separate root path and a carry pose. [posture.py](posture.py) checks the full body and samples the local finger landmarks against the moving carton. The cut between Supper frames 239 and 240 skips part of the route to the table.
- **Impact and food.** The drone has an authored rigid trajectory with a damped landing. [collision.py](collision.py) tests transformed meshes against the door and floor. [supper_detail.py](supper_detail.py) makes the sliced pizza and four separately timed pulls of cheese. The box, crease, hands, toppings and bite share the prop timing in perform.py. The slice changes mesh at the bite.
- **Sound.** Keep the original MP3s under Recordings. [audio.py](audio.py) extracts the two replacement takes and updates the phonetic data. [blocking.py](blocking.py) controls cues and cuts. [score.py](score.py) controls speakers, facial timing and the mix. [check.py](check.py) verifies speaker separation and exact reconstruction of the unspaced dinner PCM.

## Rebuild on the production machine

Use the saved assets directly for playback. Rebuilding requires the original project and checkpoint assets, Blender, the project's Alembic writer, Unreal 5.8, FFmpeg and the existing Python audio and image processing environment. The commands below use the local environment paths from this pass. The temporary Python package directory may need restoring after a reboot. Start here inside PerformanceV2. Regenerating Blender sources or reanalyzing the recordings is optional.

```bash
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
bash groom.sh
blender -b -t 4 -noaudio --python-exit-code 1 -P supper_detail.py
"$py" audio.py
bash editor.sh stride.py
"$py" score.py
bash build.sh Workshop Delivery Supper
TAKES="Dream Previous Neutral" bash editor.sh play.py
bash editor.sh verify.py
bash editor.sh motion_jobs.py
"$py" audit.py
"$py" posture.py
blender -b ../Contacts/Delivery.blend -t 4 --python-exit-code 1 -P collision.py
python3 mrq.py WorkshopReview DeliveryReview SupperReview DreamTest PreviousTest NeutralTest
python3 mrq.py WorkshopPath DeliveryPath SupperPath WorkshopMotionPath DeliveryMotionPath SupperMotionPath
for part in Workshop Delivery Supper
do
    "$py" review.py "$part"
    "$py" contacts.py "$part"
    "$py" previews.py "$part"
done
for job in hair_compare check finish compare stills matched
do
    "$py" "$job.py"
done
```

MRQ scratch files live under Saved/MovieRenders/PerformanceV2. Compare [the reopened sequences](Reopened.json), [contact results](ContactChecks.json) and [impact results](Collision.json) after a rebake. Imported assets may be reused by name. When iterating on the source meshes or hair, check the import path in dress.py before rendering.
