# Off the Clock · Identity and physical performance

[Watch the new cut](Off_the_Clock.mp4) · [Previous cut at 594837d8](../Polish/Off_the_Clock.mp4) · [Unreal playback and rebuild notes](../../../../Environments/RefluxCity/OffTheClock/PerformanceV2/README.md)

The complete movie runs 96.5 seconds at 24 fps. It uses the 1280 × 720 Lumen review render and a 48 kHz stereo mix. The first conversation, impact, motor and mechanical door recordings remain in place.

## Listening guide

| Film time | Recording | Action |
|---|---|---|
| 00:39.250 | Existing crash | The body hits the closed door. Floor contact follows 13 frames later. |
| 00:40.083 | 19_33_46 | Jay starts the short reaction. Ryder answers after the first second. |
| 00:56.500 | 19_45_38 | Ryder reads the display and checks the delivery. |
| 01:09.417 | Same take | The box opens and Jay answers Ryder. |
| 01:21.958 | Same take | Ryder speaks after the bite. The conversation returns to the terminal. |

The dinner take plays at its recorded speed. Two gaps between phrases give the carry and bite room on screen. The three source sections rejoin sample for sample. [Speaker checks](Sync.json) test active vowel curves for each turn. [Final audio checks](Integration.json) measured zero samples of lag on each of the three reels against its master. This measures the encoded soundtrack alignment. Individual mouth shapes remain an animation judgment.

## Visual review

- [Jay under neutral lighting](Jay.png) compares the cloud groom, previous groom and new groom from four directions. [Terminal close-up](Workshop.png) shows the result in scene. The fringe remains long and the back separates into staggered tapered groups. The Path Tracer reads the light brown more golden than Lumen.
- [Workshop comparison](Workshop_compare.jpg) · [Typing](Actions/Keys.mp4) · [Dial](Actions/Dial.mp4) · [Switch](Actions/Switch.mp4). Thirty-four strokes on four moving keys. Maximum lateral offset of the sampled fingertips from the target is 2.71 mm.
- [Delivery comparison](Delivery_compare.jpg) · [Impact](Actions/Impact.mp4) · [Rise](Actions/Rise.mp4) · [Approach](Actions/Approach.mp4) · [Release](Actions/Door.mp4). The door insert now retains skin color under the corridor light. The drone mesh cleared the closed door and floor at 395 sampled times, with contact at local frames 54 and 67.
- [Supper comparison](Supper_compare.jpg) · [Pickup](Actions/Lift.mp4) · [Carry](Actions/Carry.mp4) · [Set down](Actions/SetDown.mp4) · [Toppings](Actions/Toppings.mp4) · [Bite](Actions/Bite.mp4). The toppings now pull away in four stages. The pauses in the recording leave time for Ryder to react, scrape and take a bite.
- [Full-body review](Posture.png) · [Joint checks](Posture.json). Across 401 loaded foot frame pairs, the solved targets stayed planted to the recorded precision. Minimum carton clearance at the tested finger landmarks was 2.79 mm. These are pre-compression animation checks. They cannot exclude every skin or glove intersection between samples.

[Render comparison](Performance.png) · [Silent motion comparison](MotionCheck.mp4) · [Linear EXRs](Linear) · [Frame data](Frames.json)

The Path Tracer checks cover three full HD stills at 52 samples per pixel and 52 motion frames at 20 samples per pixel. The denoiser used the CPU fallback. Inspect the finger contacts and food movement in the Lumen clips. The matched Path Tracer strips cover the face, drone tumble and bite. Food stretching and drone motion are authored effects. The full cut retains the edit on the walk back to the table.
