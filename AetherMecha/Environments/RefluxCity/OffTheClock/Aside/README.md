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

## Alley perspective

[Review movie seconds 49–65](../../../../Renders/RefluxCity/OffTheClock/Aside/Alley.mp4) · [Reopened worlds](Reopened.json) · [Decoded media checks](Validation.json)

Wind enters through the moving shutter at 00:50:14. It opens into stereo around the wreck, leaves room for the electrical fault and Ryder’s delivery, and falls away on the return by 01:04:04. The preview combines the original 720p picture with the approved PCM and the two new 48 kHz cues. It was mixed offline so the existing edit remains untouched. No new master has been issued.

In the Aside folder, play L_Delivery with LS_Delivery from local frame 288, then L_Supper with LS_Supper from frame 0. The sound crosses that cut at movie frame 1332. AlleyIn starts at local frame 326 and lasts 118 frames. AlleyOut continues for 208 frames. Mute both for the previous sound. The workshop-only checkpoint is `11e6d3eb`. The additional wind is in `checkpoints/off-the-clock-aside-alley`.

To reproduce the audio review with the same environment and render scratch directory, run the following after the workshop steps.

```bash
"$py" windmix.py
bash editor.sh wind.py
bash editor.sh verify.py
"$py" check.py
```

During authoring, a headless Unreal process sometimes failed inside Py_FinalizeEx after saving. A fresh process reopened and checked the three saved maps, cut ranges, bindings, animation assets and audio. Both final MRQ jobs completed. The review uses the source dialogue and identical PCM for the repeated excerpt. Decoding the MP4 confirms the only changed pictures are the 57 inside the shot and both previews have zero measured audio offset. The rehearsal does not test continuous live audio between two separately opened maps.
