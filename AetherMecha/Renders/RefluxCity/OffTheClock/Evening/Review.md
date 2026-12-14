# Off the Clock · Evening review

[Watch the full film](Off_the_Clock.mp4) · [35.58-second motion comparison](Before_after.mp4) · [Original cut](../Naturalism/Off_the_Clock.mp4) · [Unreal playback and authoring notes](../../../../Environments/RefluxCity/OffTheClock/Evening/README.md)

The comparison puts Naturalism at `8959d4cc` on the left and Evening on the right. It joins nine excerpts using the new audio. The 96.5-second film retains the full dialogue timing. The two friends spend most of the exchange looking at the things they are working on. Jay’s last view of the service desk leaves the cause unresolved.

## Review by section

| Film time | Section | Watch for |
|---|---|---|
| 00:00–00:37 | [Workshop](Workshop.mp4) · [Comparison](Workshop_compare.jpg) | Jay’s medium-brown swept fringe, [typing](Actions/Keys.mp4), [music selection](Actions/Player.mp4), Ryder’s [dial](Actions/Dial.mp4), [ratchet](Actions/Ratchet.mp4), [test switch](Actions/Switch.mp4) and Jay’s [trackball](Actions/Scroll.mp4). |
| 00:37–00:55.5 | [Delivery](Delivery.mp4) · [Comparison](Delivery_compare.jpg) | The [impact](Actions/Impact.mp4) interrupts the music from outside the room. Ryder [leans forward to stand](Actions/Rise.mp4), [crosses the garage](Actions/Approach.mp4) and [opens the shutter](Actions/Door.mp4). The track continues faintly behind the damaged motor. |
| 00:55.5–01:36.5 | [Supper](Supper.mp4) · [Comparison](Supper_compare.jpg) | [Retrieval](Actions/Lift.mp4), [return](Actions/Carry.mp4), [sitting and placing the box](Actions/SetDown.mp4), [repair](Actions/Toppings.mp4) and [first bite](Actions/Bite.mp4). The slice comes down as Ryder relaxes. The framing returns to Jay and the service desk. |

## What changed on screen

The repair now plays under Jay’s teasing. The longer ratchet sound follows the first reset and the shorter click follows the second. Both were taken from the supplied recordings. The drum entrance in Warehouse Hypnosis happens as Jay questions the power failure. The same source continues past the impact with distance and wall filtering, then returns as Ryder comes home.

Ryder’s scalp band responded to moving the shelf spill away from his head and widening the source. The gentler buzz-cut highlights retain the hairline when he looks into the box. Cold light still colors his hands at the workbench. The doorway borrows depth from a short pipe return beyond the landing. The lighting changes are local to these levels.

## Evidence and limits

- [Sound identity](SoundCheck.json) and [speaker checks](Sync.json) cover all original dialogue and sound stems, including the three unbroken portions of the dinner take. The pre-encode difference from Naturalism is accounted for by the desk music and two tool recordings to within two 16-bit counts. All 24 speech intervals passed the correct-speaker curve test. The [combined file](Integration.json) measured zero samples of lag in each section. Decoded frame hashes match the three reels in order across all 2,316 frames.
- [Performance comparison](Performance.png) shows matched [Workshop](Workshop.png), [Delivery](Delivery.png) and [Supper](Supper.png) frames. The film uses Lumen at 1280 × 720 with three temporal samples, 24 fps. The three 1920 × 1080 Path Tracer stills use 2 × 26 samples. [Linear EXRs](Linear/) and [frame metadata](Frames.json) are included. MRQ reported 76.50, 38.78 and 123.96 seconds for the three Lumen jobs, and 14.59, 6.65 and 11.44 seconds for the matching single frames. These are pipeline durations excluding editor startup and finishing.
- [Contact sheets](Contact/) and [posture](Posture.png) complement [motion ranges](MotionRanges.json). The offline check found no measurable drift in 395 pairs of loaded foot samples. The drone first touches the shutter at 39.25 seconds and the landing at 39.79 seconds. The 395 collision samples detected no penetration of either surface. The damaged rotor pose matches across the cut. The box settles at 66.83 seconds. The bite changes the slice at 81.29 seconds.
- The cut at 65.5 seconds skips the last part of the route to the couch. Contact tests measure selected vertices or rig landmarks. They cannot rule out every skin, beard or cloth intersection. The cheese and bite are animated meshes. The closest angles on the grip and the bite deserve another look before a larger delivery. The dim corridor music is a fixed stereo mix for the chosen cameras.
- The headless editor reported an intermittent Python shutdown error after saving. A clean editor reopened the three levels and verified their bindings, cuts, sound tracks, animation durations and facial curves. The movie and Path Tracer checks were rendered from saved levels.
