# Off the Clock · Performance review

[Play the continuous cut](Off_the_Clock.mp4) · [Inspect Jay’s hair](Jay.png) · [Review contact frames](Contact/) · [Open the Unreal and rebuild notes](../../../../Environments/RefluxCity/OffTheClock/Refinement/README.md)

The review cut runs **1 min 36.5 s** at 24 fps in 1280 × 720. It combines three separately editable Unreal sequences. The earlier [Stage C reels](../Performance/Review.md) remain at `68a4a53f`. The new maps are in `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Refinement`. Open each L_ map with its matching LS_ sequence, enable Camera Cuts and start from frame zero. The final picture balance is applied to the exported linear renders.

| Starts in cut | Independent reel | Compare with Stage C | What to check |
| --- | --- | --- | --- |
| 00:00.000 | [Workshop](Workshop.mp4) | [Frame pairs](Workshop_compare.jpg) | The shared view, separate key strokes at 5.85 s, the dial at 9.7 s, Jay’s smile and the diagnostic press at 22 s |
| 00:37.000 | [Delivery](Delivery.mp4) | [Frame pairs](Delivery_compare.jpg) | Door strike, turnover, smoke, rise from stool, approach, release and interrupted rotor |
| 00:55.500 | [Supper](Supper.mp4) | [Frame pairs](Supper_compare.jpg) | Two-handed lift, set-down, lid, delayed topping transfer, bite and reaction |

### Picture and performance

Jay’s new head-attached hair has overlapping coverage across the crown and separate layers down the sides and nape. The front, three-quarter, profile and rear inspections show the part and no exposed scalp in those views. His bangs and blue eyes remain recognizable. The light brown can read golden under the Path Tracer. The beanie stays on the table. The original under-cap hair remains available for scenes with the hat on.

Ryder’s left hand turns with the spindle. His right index finger depresses the yellow switch. After reviewing the individual reels, I adjusted the resting fingers in this [insert](Switch.jpg) and reduced the [green midtone spill](Bench_balance.jpg) from the workbench in the integrated version. In both comparisons the earlier treatment is on the left. The arm and fingers are still stylized. The terminal uses existing screens and the story remains open.

The drone hits the closed shutter at **00:39.250**. The original fly-in and impact stay in place. The new buzz starts at **00:39.708** and carries across the cut to the rotor. The new door sound starts at **00:49.958**, with a short latch interval before the leaves lift. It decays into the view of the receipt. The garage, original artwork, furniture and fairy lights stay in place.

The carry cut at **01:05.500** skips the route around the table. The carton reaches the tabletop at **01:06.833** before Ryder releases it. The lid tips back, the lower cheese falls first, and Ryder peels the other piece off. Some grease stays on the lid. The slice changes to its bitten state at **01:21.292** during mouth contact. The last shot returns to the logs.

### Validation and remaining limits

- I reviewed the three parts before the join, decoded the full cut at normal rate, inspected sampled images and consecutive local contact frames, and checked the audio at the joins. The [contact sheets](Contact/) use local frame numbers. The final 57-frame switch insert was checked again after the hand adjustment.
- The three reopened maps have 49 contiguous camera sections in total. I checked object bindings, head attachment, speech curves and sound placements. All seven original audio hashes match. The [individual reel checks](Sync.json) include speaker routing. The [joined file](Integration.json) decoded without errors with matching video and audio start times and zero measured PCM offset in every part. This measures transport sync, not exact phoneme quality.
- Foot targets were checked in the loaded stance portions of Delivery and Supper. Maximum calculated drift there was under 0.001 cm per frame. The check excludes the editorial jump and does not test every vertex of the boots. The camera crops the boots during part of the walk.
- The articulated grips and mouth contact are authored against joint and prop targets. The lid, cheese, crust and bite use shaped prop states. The couch has no live compression. Small intersections in the fingers, jacket or beard may still be visible at other angles. The rigid pizza edge and the two-stage fall are the most stylized parts of the food close-ups.
- [Matched stills](Performance.png) show Lumen beside 1080p Path Tracer frames at 52 samples per pixel. [Motion checks](MotionCheck.mp4) show the face, collision and bite at 24 fps with 20-sample 960 × 540 Path Tracer frames on the right. These 52 motion frames are silent comparison excerpts. Path tracing brightens the hair and deepens the tint in Ryder’s glasses, reducing eye visibility during the bite. The continuous film uses Lumen. [Linear EXRs](Linear/) preserve the six representative frames before finishing.
- A headless Unreal authoring run failed in Python shutdown after saving during development. A fresh editor process reopened and validated the levels. The final editor verification and Movie Render Queue jobs exited successfully.
