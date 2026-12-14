# Off the Clock · Naturalism review

[Full 96.5-second film](Off_the_Clock.mp4) · [24.54-second motion comparison](Trials/Before_after.mp4) · [Original film](../PerformanceV2/Off_the_Clock.mp4) · [Editable sequences and rebuild guide](../../../../Environments/RefluxCity/OffTheClock/Naturalism/README.md)

The left side of each comparison is the approved cut at `9a91eebb`. The right side uses the same performance clock. The comparison reel joins six excerpts and softens just the audio edges at those artificial joins. The complete movie retains the previous soundtrack.

## Where to look

| Film time | Matched motion | Assessment |
|---|---|---|
| 00:05–00:07 | [Keys](Trials/WorkshopKeys.mp4) · [Contacts](Trials/WorkshopKeys.jpg) | The wrists settle closer to the board. The fingertips roll independently, pause briefly to read, then resume. Compare the hanging little fingers at six seconds. |
| 00:09–00:11 | [Dial](Trials/WorkshopDial.mp4) · [Contacts](Trials/WorkshopDial.jpg) | The opposing thumb, turning wrist and forearm follow the two adjustments and small return. The overhead angle makes this a subtler change. |
| 00:21–00:23 | [Switch](Trials/WorkshopSwitch.mp4) · [Contacts](Trials/WorkshopSwitch.jpg) | The other fingers fold away from the panel and the wrist gives as the button depresses. |
| 00:43–00:49 | [Rise and walk](Trials/DeliveryWalk.mp4) · [Contacts](Trials/DeliveryWalk.jpg) | Ryder leans forward to get off the seat before straightening. Pelvis and upper body rotate against each other with the steps. The route and end turn still follow the original blocking. |
| 01:01–01:07 | [Return and sit](Trials/SupperBack.mp4) · [Contacts](Trials/SupperBack.jpg) | The arms steady the box during the walk and lower it as he sits. The original cut skips part of the physical route. |
| 01:20–01:24 | [Bite](Trials/SupperBite.mp4) · [Contacts](Trials/SupperBite.jpg) | Ryder brings his face to the slice, compresses the tip, releases and chews. The missing piece persists from 01:21.292. The shortened tip reads better than the shape of the scallop from this angle. |
| 01:26–01:30 | [Couch and terminal](Supper_compare.jpg) | Holding them in the same frame lets Jay keep investigating while Ryder offers the slice. The shadow on the close-cropped hair softens with the change to the bench light. The hairline remains visible. |

## Inspection and limits

The trials preceded the complete render. After the first comparisons the finger phasing, turn of the dial, start of the stand and hand support during set-down received another pass. Playback checks used the clips at 24 fps and a real-time decode with sampled views. The frame sequences isolate contact, release and changes of pose. The integrated film was checked separately at the rise, bite and conversation.

- [Jay under neutral light](Jay.png) and [hands under two lighting conditions](HandStudy.png) isolate the changes in shape. [Workshop](Workshop_compare.jpg), [Delivery](Delivery_compare.jpg) and [Supper](Supper_compare.jpg) show the same film frames across revisions.
- [Contact data](../../../../Environments/RefluxCity/OffTheClock/Naturalism/ContactChecks.json) covers 34 key strikes with a maximum lateral offset of 4.07 mm and 395 pairs of loaded foot samples with no drift at the recorded precision. [Posture checks](Posture.json) found a minimum sampled carton gap of 3.53 mm. These are landmark checks. They cannot exclude every mesh intersection or guarantee skin contact between samples. [Range measurements](MotionRanges.json) capture both versions.
- The [impact test](../../../../Environments/RefluxCity/OffTheClock/Naturalism/Collision.json) samples the drone geometry 395 times, with contact at local frames 54 and 67. The cut keeps the crash, fall and door cues intact.
- [Audio identity](SoundCheck.json) records the two source hashes, the PCM mixes and identical AAC stream hashes. The 19_33_46 reaction and 19_45_38 dinner takes match the supplied files byte for byte. [Speaker checks](Sync.json) track active mouth curves. [Integrated playback](Integration.json) reports 2,316 frames and zero measured audio lag for each section.
- The movie uses 1280 × 720 Lumen at 24 fps. [Matched Path Tracer inspections](Performance.png) use 1920 × 1080 at 52 samples per pixel for [Jay](Workshop.png), [impact](Delivery.png) and [the opened carton](Supper.png). Jay’s hair reads lighter under path tracing. [Linear EXRs](Linear/) and [frame settings](Frames.json) are retained. The full cut is a motion review.
- One editor batch faulted during Python shutdown after saving. The three film sequences were reopened independently and all trial and final render frame counts were checked. No subsequent scene was started.

## Restore points

Use `checkpoints/off-the-clock-naturalism-trials` for the editable work and short tests at `0d4d7210`. Use `checkpoints/off-the-clock-naturalism-v1` for this integrated review. The prior film remains at `checkpoints/off-the-clock-identity-v1`. Git holds the pointers and the local asset vault holds the binaries.
