# Off the Clock · Evening

[Play the scene](../../../../Renders/RefluxCity/OffTheClock/Evening/Off_the_Clock.mp4) · [Watch the matched excerpts](../../../../Renders/RefluxCity/OffTheClock/Evening/Before_after.mp4) · [Review and timing](../../../../Renders/RefluxCity/OffTheClock/Evening/Review.md)

This branch starts at `8959d4cc`. The original [Naturalism](../Naturalism/README.md) maps and film stay in their own folders. Git tags `checkpoints/off-the-clock-evening-a` through `checkpoints/off-the-clock-evening-d` preserve each successive pass. Binary objects live in the project’s local LFS vault.

## Preview the saved scenes

In the Unreal project, open the level first, then its matching Level Sequence in `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Evening`. Enable camera cuts and play from zero with audio enabled. Use the film link above for continuous playback across the three maps.

| World | Sequence | First film frame at 24 fps | Local frames | Checkpoint |
|---|---|---:|---:|---|
| L_Workshop | LS_Workshop | 0 | 0–887 | e2960f9d |
| L_Delivery | LS_Delivery | 888 | 0–443 | c8533cbc |
| L_Supper | LS_Supper | 1332 | 0–983 | 3373fe45 |

## Edit the actions

- [Blocking and sound cues](blocking.py) use local frame numbers for audio and local seconds for camera cuts. Keep the two clocks connected at 2,000 PCM samples per frame. [Deck](deck.py) pairs the supplied waveform with G, H, I and L at 187, 192, 196 and 200. The player starts on 196 and returns to the remote desk after the meter responds. [Stereo](stereo.py) renders a single running source with five short reflected paths, narrower stereo width, a position envelope and filtered corridor spill. It divides the result at the reel boundaries. Those perspective changes are authored for this edit. Rebalance them if the camera moves.
- [Ratchet.blend](Ratchet.blend) and [machine.py](machine.py) contain the handle, socket, fastener and support. [Work](work.py) is the mechanical clock. The first loaded arc turns the fastener 32 degrees and the second another 18. The socket stays in place on the two resets. [ToolChecks](ToolChecks.json) records handle-relative grip error, drive alignment, return sounds and trackball contacts.
- [Anatomy](Anatomy.json) and [proportions](proportions.py) retain the existing hand study and finger-length correction along each digit. [Hands](hands.py) holds separate finger bends, spread and opposition. [Performance](perform.py) coordinates these with the elbow, wrist and shoulder. The loaded stance and seat transitions reuse the existing CMU 07_04 and 14_31 data through [stride_fit.py](stride_fit.py). The original meshes, skeletons, beanie variant and earlier sequences are unchanged.
- [Delivery contact](collision.py) checks the case, carton, catches and impellers against the entrance and landing in Blender. [Supper geometry](supper_detail.py) generates the topping layers and the two slice shapes. Keep the mesh handoff and the face curves in [score.py](score.py) synchronized at frame 619. [Dress](dress.py) and [palette](palette.py) contain the local light and material edits. [Balance](balance.py) applies shot-specific corrections in linear space before the inherited print transform.

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

## Reproduce the review

Use the saved packages for ordinary preview. The commands below assume the production workstation and the local Python dependencies. The temporary Python package directory may need restoring after a reboot. Keep the checked-in imports and recordings. To regenerate the meshes from source, use Blender in background mode with machine.py, corridor.py or supper_detail.py. Reimport changed source assets explicitly in the Evening folder. The build reuses existing assets by name. Make a separate branch before reauthoring a performance.

```bash
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
"$py" stereo.py
"$py" deck.py
"$py" score.py
bash build.sh Workshop Delivery Supper
bash editor.sh bench_jobs.py
bash editor.sh verify.py
for task in audit evaluate posture motion_check
do
    "$py" "$task.py"
done
blender -b ../Contacts/Delivery.blend -t 4 --python-exit-code 1 -P collision.py
```

Use individual presets such as `python3 mrq.py WorkshopTool`, `DeliveryFall` or `SupperBite` to isolate changes. A full review needs just one render of each approved section. The review encoder reads the saved EXRs, then the join copies picture without re-encoding. The matched comparison uses the three existing Naturalism section films and the Evening review EXRs. The deeper audio and movement comparisons also expect the original Naturalism PCM and compressed pose files under Saved/MovieRenders.

```bash
for part in Workshop Delivery Supper
do
    python3 mrq.py "${part}Review" "${part}Path"
    "$py" review.py "$part"
    "$py" contacts.py "$part"
    "$py" previews.py "$part"
done
for task in check finish preserve compare stills proof reel continuity
do
    "$py" "$task.py"
done
```

On this Linux build the headless Python editor can fault during Py_FinalizeEx after a save. Confirm the per-section completion entries and reopen all three maps in a fresh process with verify.py. The successful reopening is recorded in [Reopened.json](Reopened.json). Each MRQ job runs in its own process and verifies the expected new EXR count.
