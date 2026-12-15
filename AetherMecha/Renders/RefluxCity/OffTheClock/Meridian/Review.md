# Off the Clock · Meridian

[Watch the film](Off_the_Clock.mp4) · [Matched comparison](Before_after.mp4) · [Foundry](../Foundry/Off_the_Clock.mp4) · [Playback and source files](../../../../Environments/RefluxCity/OffTheClock/Meridian/README.md)

The film runs 96.5 seconds. The comparison puts Foundry on the left and the integrated Meridian cut on the right. Seven excerpts play in 58.17 seconds at 24 fps. The timecode in the upper right follows the original film. Only the comparison has short audio fades between excerpts.

## What changed on screen

| Time | Inspect | What to look for |
|---|---|---|
| 00:05–00:09 | [Controls under both lighting setups](Controls.png) · [Player](Actions/Player.mp4) | Finger preparation, release and a short pause before playback. The printed shortcuts match the player. The board deliberately swaps I with semicolon so the home-row movement matches the established performance. |
| 00:09–00:23 | [Workshop comparison](Workshop_compare.jpg) · [Ratchet](Actions/Ratchet.mp4) · [Test](Actions/Switch.mp4) | Distinct encoder and actuator shapes replace the tall unmarked controls. The left hand braces the cap. Look for the trunk to take the load as the right hand turns, followed by the lighter resets. |
| 00:38–00:55 | [Delivery comparison](Delivery_compare.jpg) · [Impact](Actions/Impact.mp4) · [Door](Actions/Door.mp4) | The guard turns over with the cargo. The damaged motor smokes against a dark shaft beyond the door. The release ring changes at film frame 1199, coincident with the servo cue. |
| 00:55.5–01:09 | [Supper comparison](Supper_compare.jpg) · [Carry](Actions/Carry.mp4) · [Set-down](Actions/SetDown.mp4) | Watch the same corner and hinge as the carton turns upright. The cut at 65.5 seconds still skips the last steps around the table. The new angle establishes the seat and landing surface together. |
| 01:17–01:24 | [Toppings](Actions/Toppings.mp4) · [Bite](Actions/Bite.mp4) · [Consecutive frames](Contact/Supper611.jpg) | Ryder leans to the slice and the camera includes his elbow. A piece comes away at local frame 619. The light catches the crust, orange lenses and his hand from the room. |
| 01:24–01:36.5 | [Supper](Supper.mp4) | Ryder stays on the compressed cushion. Jay returns to the same unanswered question on the terminal. |

## How to judge the pass

The clearest changes are the access reader, the manufactured bench controls and the smaller wrist bend at the mouth. The controlled surface changes to the cup, upholstery and speakers are secondary at this distance. The existing lighting, seating, fairy lights, non-emissive artwork and Jay’s hair remain recognizable. There are no added story events.

[Neutral movement study](Neutral_performance.mp4) · [Joint plots](Posture.png) · [Motion tests with Foundry](Trials/) · [Frame strips](Contact/)

The neutral views retain furniture, so the worktop and table obscure some seated leg positions. The mesh and poses are still stylized. The hand changes preserve the underlying topology and skin weights. Thin finger joints and the glove remain simpler than the machinery. The bracing hand has less freedom than the turning hand. Ryder’s hairline can read as a straight boundary in the overhead close-up. The box, food and cushions use authored states. Small skin overlaps, particularly grip contact and hair around the mouth, remain possible. The existing floor and art frames were retained.

## Image and sound checks

- [Lumen and Path Tracer stills](Performance.png) · [Motion strips](MotionCheck.mp4) · [Linear frames](Linear/) · [Metadata](Frames.json). The film is 1280 × 720 Lumen, with three temporal samples. The 1920 × 1080 Path Tracer frames use 52 samples per pixel. The silent 52-frame motion check uses short 960 × 540 Path Tracer runs at 20 samples per pixel alongside the Lumen frames. The renderers differ most in contact shadows and indirect light near the bite. Exposure and finishing follow the inherited print treatment.
- MRQ reported 77.62, 65.85 and 87.14 seconds for Workshop, Delivery and Supper. The high-resolution Path Tracer frames took 6.14, 4.86 and 5.47 seconds. Editor launch and compositing are excluded. Headless Unreal hit a Python shutdown error after some saves. The [three maps and sequences](../../../../Environments/RefluxCity/OffTheClock/Meridian/Reopened.json) passed an independent reload, and fresh processes rendered all three motion presets.
- The source [wrist measurements](../../../../Environments/RefluxCity/OffTheClock/Meridian/WristChecks.json) put the right hand’s peak angle relative to the forearm at 38.45° during the bite, down from 70.6°. [Contact checks](../../../../Environments/RefluxCity/OffTheClock/Meridian/ContactChecks.json) measured under 0.001 cm of drift per frame across 381 planted-foot pairs. The [socket](../../../../Environments/RefluxCity/OffTheClock/Meridian/ToolChecks.json) remained coaxial. The [drone](../../../../Environments/RefluxCity/OffTheClock/Meridian/Collision.json) contacts the door at 39.25 seconds and the floor at 39.79. Eleven [handoff transforms](../../../../Environments/RefluxCity/OffTheClock/Meridian/Handoff.json) agree at the Delivery to Supper cut. These measurements are made before Unreal animation compression.
- [Sound check](SoundCheck.json) confirms the Foundry mix is identical across 4,632,000 PCM samples per channel and the encoded audio hash is unchanged. [Speaker routing](Sync.json) checks facial curves across 24 dialogue intervals. [Integration](Integration.json) measures zero audio lag in all three parts. The joined 2,316 frames match the component films in order. Playback at 1× measured −20.4 LUFS integrated and −1.7 dB true peak. Review combined timed playback sampling with consecutive frames and close-up sound checks.

## Recovery

Foundry stays at `6cd4ab19`. On `experiment/off-the-clock-meridian`, use tags `checkpoints/off-the-clock-meridian-a` through `-d` for controls, movement, equipment and the integrated cut. Keep the second-drive LFS store for meshes, Unreal packages and renders.
