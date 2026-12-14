# Off the Clock · Stage C

[Review the performances](../../../../Renders/RefluxCity/OffTheClock/Performance/Review.md) · [Original recordings](../../../../Audio/OffTheClock/SHA256SUMS) · [Source timing](../Authoring/ShotInventory.md) · [Stage B](../Contacts/README.md)

## Play in Unreal

In `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Performance`, open the level then its matching Level Sequence. Enable Camera Cuts and play from frame zero with editor audio enabled. Each segment has its own clock at 24 fps. This branch keeps the prior stages and the episode edit intact.

| Level | Sequence | Frames inclusive | Review |
| --- | --- | --- | --- |
| L_Workshop | LS_Workshop | 0–887 | Two engineers, controls, garage jab, read-only log and smile |
| L_Delivery | LS_Delivery | 0–443 | Fly-in, strike, roll, reactions, shutter, smoking courier and receipt |
| L_Supper | LS_Supper | 0–983 | Retrieval, return, lid, repair, bite, offer and terminal |

## Sound and performance

Each segment has a low bed from the existing rack fans. The original three dialogue recordings play at their original speed. The dinner take is split during pauses at 5.875 and 17.375 source seconds to allow time for the walk back and bite. The three pieces reconstruct the 48 kHz source sample for sample. [blocking.py](blocking.py) defines the camera cuts and both the Sequencer and export cue sheets. Each sound remains on its own track. [Reopened.json](Reopened.json) records the saved levels and measured cue times.

Delivery starts on the full four-second stereo propeller pass. The shutter contact and crash transient both land on frame 54. Frame 55 swaps the guard, frame 66 lands on the top pads, smoke begins at 69 and Jay starts at 74. The receipt switches on at 75. The fan catches intermittently. Watch the receipt again at 15.4 s. Supper starts at the damaged rotor.

[Phones.json](Phones.json) caches the phonetic analysis. [score.py](score.py) assigns the voices, blends mouth shapes and adds expression, breaths, blinks and chewing. [perform.py](perform.py) authors body, head, eye, finger and prop motion. The same Stage B transforms drive the contact targets. Seated and standing poses use the existing skeletons. The groom follows Jay’s head with live simulation disabled locally for consistency across cuts. The original beanie remains on the coffee table.

## Reproduce the review

Use the mounted production workstation with LFS objects available. Run these commands from this directory with the existing NumPy, SciPy, Pillow, OpenEXR, OpenCV and FFmpeg environment. The saved phoneme data and PCM sources allow a rebuild without fresh model inference. Only regenerate audio.py outputs if the recordings change. For new takes, reimport the corresponding SW assets in Unreal as the builder imports missing sounds only.

```bash
python3 score.py
python3 perform.py
bash editor.sh verify.py
python3 mrq.py WorkshopReview DeliveryReview SupperReview
python3 review.py Workshop Delivery Supper
python3 check.py
python3 mrq.py WorkshopPath DeliveryPath SupperPath
python3 stills.py
```

To regenerate saved Unreal content on a working branch, run `bash editor.sh play.py` after perform.py and before verification. Set `TAKES=Supper` to update only that level. The build writes the local maps and sequences. The Review presets output silent linear EXRs to Saved/MovieRenders/Performance. The encoder adds the sound once and applies the inherited Night Transit display transform. The Path presets are single-frame comparisons. Scratch ranges can be regenerated.
