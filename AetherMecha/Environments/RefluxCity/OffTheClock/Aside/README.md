# Off the Clock · Ryder’s reply

[Watch the two takes](../../../../Renders/RefluxCity/OffTheClock/Aside/Reply.mp4) · [Frame 525](../../../../Renders/RefluxCity/OffTheClock/Aside/Ryder.png)

The first nine seconds use Meridian at `800e65d1`. The second nine seconds use the alternate. Both play movie frames 384–599 inclusive at 24 fps with the same stereo PCM before encoding. The exact excerpt starts mid-word and cuts off the beginning of Jay’s next thought. There is no pause or transition.

In the alternate, the new shot begins at 00:14 of the comparison. Jay’s screen-left look and smile lead into a locked 38.5 mm view from the machinery. Ryder blinks into the sigh, settles his shoulders, looks screen right for “Yeah” and finds the work again before he finishes. The orange lenses mute the blue iris at the turn. The original jaw and phoneme curves remain, with a small asymmetric cheek, brow and mouth corner change. The near forearm stays visible as the hands work below frame. The fingertip and hand positions in [Hands.json](Hands.json) are maximum positional differences in centimetres from the source solve, before Unreal animation compression.

In Unreal open `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Aside/L_Workshop` and the matching `LS_Workshop`. Enable camera cuts and start on frame 384. The local Workshop 11 camera and Ryder performance replace the dial insert from 504 to 560 inclusive. Frame 561 already belongs to Jay. The original map, characters, grading and sound remain in Meridian.

## Reproduction

Run from this folder with the engine and LFS vault available. The two MRQ jobs use 1920 × 1080, three temporal samples, Lumen, the same exposure and Meridian’s linear EXR finishing path. Both halves share the encoded shots before and after the insert.

```bash
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
bash editor.sh motion_jobs.py
"$py" act.py
bash editor.sh direct.py
"$py" mrq.py WorkshopOriginal WorkshopReaction
"$py" compare.py
```

The 1080p original is a fresh render of the existing cut. The approved 720p movie remains intact. Return to the parent by opening the Meridian map and sequence. Checkpoint `checkpoints/off-the-clock-aside-reply` contains the isolated reaction.
