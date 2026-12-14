# Off the Clock · Performance polish

[Play the complete film](Off_the_Clock.mp4) · [Play the previous cut](../Refinement/Off_the_Clock.mp4) · [Unreal and rebuild notes](../../../../Environments/RefluxCity/OffTheClock/Polish/README.md)

**1 min 36.5 s at 24 fps, 1280 × 720.** The new version retains the 49 camera sections and the exact original audio stream from `7fced96f`. The standalone clips below use the film’s original speed. The comparison sheets show matching frames from the two finished films, with the previous version on the left. Their timecodes are minutes, seconds and frames.

| In the film | Action clips | Frame comparisons |
| --- | --- | --- |
| 00:05–00:23 | [Keys](Actions/Keys.mp4) · [Dial](Actions/Dial.mp4) · [Diagnostic switch](Actions/Switch.mp4) | [Workshop](Workshop_compare.jpg) |
| 00:38–00:54 | [Impact](Actions/Impact.mp4) · [Standing](Actions/Rise.mp4) · [Approach](Actions/Approach.mp4) · [Door](Actions/Door.mp4) | [Delivery](Delivery_compare.jpg) |
| 00:59–01:09 | [Lift](Actions/Lift.mp4) · [Carry](Actions/Carry.mp4) · [Set down and open](Actions/SetDown.mp4) | [Supper](Supper_compare.jpg) |
| 01:17–01:24 | [Toppings](Actions/Toppings.mp4) · [Bite and reaction](Actions/Bite.mp4) | [Consecutive frames](Contact/Supper611.jpg) |

### What to watch

Jay’s hair is dark brown throughout, with the beanie left on the table. His fingers curl between presses, and the caps travel under the active fingertips. Watch the short pause between his smile and his attention returning to the logs. Ryder turns the dial with his thumb and fingers opposed and folds his unused fingers back during the switch press.

Ryder shifts forward before rising. His pelvis and shoulders counter-rotate during the walk. The carry has less swing as he steadies the carton. The shutter impact stays at 00:39.250. The bent housing rocks on landing, then the damaged rotor catches intermittently. Its orientation matches across the cut. The door release and motor cue remain at 00:49.958.

The box settles at 01:06.833. Ryder releases the sides before lifting the lid. Two pieces separate at different times, leaving the stain behind. The bite changes the tip at 01:21.292, with jaw closure, a short pull, cheek movement and a relaxed reaction.

### Verification and limits

- I decoded the twelve short previews at normal speed and inspected sampled views and [consecutive contact frames](Contact/) before assembly. I checked the joined picture at intervals and listened across the delivery and dinner cues. The full decode passed. [Audio and timing checks](Integration.json) show the approved stream hash and zero measured offset in all three reels. [Speaker checks](Sync.json) test vowel activity by speaker turn.
- A fresh Unreal process reopened the three levels and verified camera sections, object bindings, groom attachment and material, speech curves and audio tracks. Some headless authoring sessions faulted on Python shutdown after saving. The subsequent independent verification and all final renders succeeded.
- [Joint checks](../../../../Environments/RefluxCity/OffTheClock/Polish/ContactChecks.json) cover 33 presses, dial placement, two switches, loaded stance, rotor continuity, carton settling and the bite handoff. The planted ankle targets drifted less than 0.001 cm per frame in the checked samples. The test excludes the cut around the table. Bones are a proxy for surface contact. The crust remains rigid, and the couch, fingers, beard and clothing have no live contact simulation. Small intersections may still appear from other angles.
- The continuous film uses Lumen. [Matching stills](Performance.png) pair it with 52-sample 1080p Path Tracer frames. [Motion checks](MotionCheck.mp4) compare Jay’s expression, collision and bite with 52 frames of 20-sample Path Tracer footage. The Path Tracer brings out warmer hair highlights and stronger lens tint. [Six linear EXRs](Linear/) retain both versions before the display transform.
