# Off the Clock · Tact

[Work](../../../../Renders/RefluxCity/OffTheClock/Tact/Work.mp4) · [Fulcrum followed by Tact](../../../../Renders/RefluxCity/OffTheClock/Tact/Ratchet.mp4) · [Matched half speed](../../../../Renders/RefluxCity/OffTheClock/Tact/HalfSpeed.mp4) · [Witness cameras](../../../../Renders/RefluxCity/OffTheClock/Tact/Contact.jpg) · [Cut to Jay](../../../../Renders/RefluxCity/OffTheClock/Tact/Cut.png)

Work covers frames 216–503 at native 1080p24. In Ratchet the revision starts at 12 seconds. HalfSpeed is silent with Fulcrum above Tact. Frames 22 and 23 of Work correspond to 238 and 239 in the complete film. Both now use the active diagnostic face. The mirrored idle card stays hidden throughout this workshop copy. There is no change to the drone.

The brace clears the adjuster with 6.45 cm of lift in the approach curve, down from 13 cm. The left fingers relax before the heel settles. The other hand takes a slightly lower path to keep them separated. The pickup tops out 5.3 cm lower, with the chest and shoulder leading the elbow turn. The original loaded strokes and releases remain on their marks. The review mix adds one 51 ms metal contact at frame 313 from Pawl.wav at about −30.5 dBFS peak. The Sequencer tracks and original recordings are intact.

## Checks

[Pose and clothing measurements](Checks.txt) start with the Aside control, then the new solve. [Tool sweep](Probe.txt) checks frames 243–314 against the fixed rail and the adjuster. No tool edge crossings were detected against either part. The smallest sampled inter-arm distance was 10.34 mm at 254. The hand gap at 466–468 stayed above 135 mm. The largest estimated radial grip clearance was 0.65 mm. The socket stays centered on the fastener with its inherited 1.3 mm vertical origin offset. The cloth result is the corrected sleeve test. These are discrete mesh samples and omit shared finger webs and soft tissue compression.

Open L_Workshop and LS_Workshop under /Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Tact. The original reaction plays at 504–560. The Unreal reopen checked camera cuts, visibility, sound bindings, prop animation and sampled bone transforms. For a fresh rebuild run `bash local.sh` from here with the project Blender and Python setup and the previous Meridian, Aside, Accord, Purchase and Fulcrum caches. The comparison uses Fulcrum/WorkshopAfter as its source. The clean review uses fresh renders.
