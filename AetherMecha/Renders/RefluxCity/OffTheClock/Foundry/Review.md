# Off the Clock · Foundry

[Play the complete cut](Off_the_Clock.mp4) · [Matched motion reel](Before_after.mp4) · [Previous cut](../Evening/Off_the_Clock.mp4) · [Unreal maps, sources and playback](../../../../Environments/RefluxCity/OffTheClock/Foundry/README.md)

The 55.67-second comparison has Evening at `6d613897` on the left and Foundry on the right. Each excerpt runs at 24 fps with the same audio for both pictures. The short fades at the comparison joins are confined to this reel. The separate trial checkpoint is `0a81fb7a`. The final grade includes a further reduction of yellow-green spill in the bench shots.

## What to watch

| Film time | Review | Observations |
|---|---|---|
| 00:05–00:09 | [Jay and the deck](Trials/WorkshopKeys.mp4) | Four key presses lead into the music. I starts playback at frame 196. The screen returns to The Ruby while the music continues. The hairstyle, artwork and service log are retained. |
| 00:09–00:20 | [Truck work](Trials/WorkshopTool.mp4) · [Frames](Workshop_compare.jpg) | The diagnostic dial stays on the bench. Ryder takes the socket to the truck’s valve block, braces its fluted cap with his left hand, loads the fastener twice and withdraws the tool. The wider view connects the insert to the truck and his shoulder movement. |
| 00:38–00:41 | [Landing](Trials/DeliveryFall.mp4) | The shutter strike is at 39.25 seconds. The rotor frame follows the case through the cut and makes floor contact at 39.79. A small rebound settles the load. Smoke lifts in separate curls from the bent motor. |
| 00:42–00:55.5 | [Rise, turn and stop](Trials/DeliveryWalk.mp4) · [Frames](Delivery_compare.jpg) | The hips start the transfer off the stool. The shoulders counter the steps. He slows at the reader, then looks down at the failed delivery. The lighting picks out the pipe run beyond him. |
| 00:55.5–01:08 | [Box and couch](Trials/SupperBack.mp4) | Ryder lifts the carton clear of the catches and rolls it about the line between his palms. The new angle made a floating carton visible in rehearsal and prompted this change. The box settles by 66.83 seconds. Two cushions compress with a slight delay between them and rebound under his weight. |
| 01:17–01:30 | [Repair, bite and rest](Trials/SupperBite.mp4) · [Frames](Supper_compare.jpg) | The four clumps land in different places. His head dips toward the slice. At 81.29 seconds the bitten shape takes over. The cheeks follow his jaw with a small delay. He lowers the food while talking to Jay. The film ends on the original service desk. |

## How the motion changed

The earlier walk used CMU 07_04. The new gait uses the project’s MF_Unarmed_Walk_Fwd take sampled at 121 points. The retarget retains left and right differences, elbow and knee planes, foot roll, shoulder turn and pelvic travel. The turns, stop and box constraints are authored for this route. The existing CMU 14_31 chair transfer remains the basis for rising and sitting. Contact timing and the cushion response fit it to the new gait. No external animation was purchased.

[Posture](Posture.png), [motion ranges](MotionRanges.json) and the [frame strips](Contact/) cover different questions. A large rotation in a local bone track includes palm rotation. [Wrist checks](../../../../Environments/RefluxCity/OffTheClock/Foundry/WristChecks.json) measure the angle between forearm and palm axes separately. Ryder’s right wrist measures 6–26° with the socket seated. It reaches about 71° briefly as he tips the slice to his mouth. This and the partly hidden lip contact are the least relaxed portions of the performance.

[Weighted surface tests](../../../../Environments/RefluxCity/OffTheClock/Foundry/SurfaceChecks.json) use vertices from both characters’ original Blender hand meshes. The posed pads at the four music keys measured within 0.3 mm of their surfaces. The deepest sampled contact with the cap and handle was approximately 1 mm. The cast keeps its original skin weights. Digit corrections, opposition and hand poses work on the existing rigs. The measurements use uncompressed tracks and simplified contact surfaces. They cannot rule out every cloth, beard or fingertip intersection.

The [tool check](../../../../Environments/RefluxCity/OffTheClock/Foundry/ToolChecks.json) found zero socket axis offset during frames 313–424. The fastener turns 32° and 18° on the two loaded arcs. The main recorded transients fall on the two resets. [Foot and prop checks](../../../../Environments/RefluxCity/OffTheClock/Foundry/ContactChecks.json) measured under 0.001 cm per frame of drift in 381 pairs of planted-foot samples. [Drone checks](../../../../Environments/RefluxCity/OffTheClock/Foundry/Collision.json) sampled 395 poses against the shutter and floor. The smoke uses a local volume shader. The toppings, bite and cushions use authored mesh animation.

The closed box has a different local hinge orientation in the retrieval rig. The motor insert separates the two views, and the visible closed outline is unchanged. The edit at 65.5 seconds still skips the last part of the walk around the table. The approach, carry and return are separate performances.

## Delivery checks

- [Sound identity](SoundCheck.json) confirms identical source audio, 4,632,000 samples per channel of matching mixed PCM and the same encoded audio payload as Evening. [Speaker checks](Sync.json) tested 24 dialogue intervals for the intended speaker’s mouth curves. [The joined film](Integration.json) measures zero samples of delay in each section. All 2,316 decoded picture frames match the component films in order.
- [Lighting and material inspection](Performance.png) compares the Lumen film at 1280 × 720, three temporal samples, with three 1920 × 1080 Path Tracer stills at 52 samples per pixel. [Linear sources](Linear/) and [metadata](Frames.json) accompany the frames. MRQ reported 74.52, 58.01 and 156.33 seconds for the three motion renders. The three Path Tracer stills took 6.14, 6.60 and 6.97 seconds respectively. These figures exclude editor launch and finishing.
- The hand material reduces the waxy response under the work lights. A selective linear color correction controls residual bench spill. The softer practical above the couch eases the scalp shadow. The poster lighting was reduced. The terminal, work lights and corridor still share their light with the characters.
- A headless Python shutdown fault occurred after saving Delivery. A fresh Unreal process [reopened the three maps](../../../../Environments/RefluxCity/OffTheClock/Foundry/Reopened.json) and checked camera cuts, bindings, animation, facial tracks and sound. All three motion renders completed from the saved assets.
