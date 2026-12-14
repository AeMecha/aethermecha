# Night Transit · Hush

[Watch the eight-second cut](Hush.mp4) · [Compare the performances in sync](Comparison.mp4) · [Open the full 206 frames](Performance.mp4)

**Watch the left window as Jay teases Ryder.** A counter lamp glides past behind a row of blinds. At the near edge of the glass Jay’s reflection hangs in almost the same place. The room is already sliding behind him by the time Ryder answers. That brief, almost incidental overlap is the reason I chose this take.

| Review | What to look at |
| --- | --- |
| [Matched frame 826](Comparison.jpg) | KiKi on the left and the new interior on the right, with identical 39 mm camera metadata and 80 Path Tracer samples. Watch the change in Ryder’s cheek and the light under Jay’s cap. |
| [Wide aisle](Aisle.png) · [Reflected profile](Glass.png) | The repeated steel returns, insulated handrail mounts, worn seats and darker adjoining coach. The pane catches Jay and the sign behind him while allowing a view through to the gallery. |
| [Outer skin](Close.png) · [At the arches](Crossing.png) | Seals and recessed latches break up the highlights. The old driving cab passes a room with a lamp and a shut blind, against a second unlit arch. |
| [Selected motion angle at 826](LastShift.png) | The 31 mm lens brings the two passengers closer than the earlier 26 mm aisle study. The working counter, the reflected jacket and the nearly empty end of the carriage stay in view together. |
| [Raw camera originals](Linear/) | Six ungraded Path Tracer EXRs and two archived Lumen motion takes. Return is the selected take. Lines is the first wide take. |

## Viewing notes

The original cut timing holds. At 3.42 seconds the view opens up as Jay continues the joke. At 6.92 seconds it returns to Ryder. The short print ends after “Such is life.” The full comparison keeps the next pickup to match the KiKi clip exactly. The left side of the moving comparison uses the original middle camera. For an exact camera match use the still comparison.

The quietest details work best at full size. In motion the reflection on the left is fainter than it is in the path-traced still. Jay's far eye stays in the shade of his fringe. The pole overlaps the end sign at the end of the push. The illuminated rooms suggest inhabitants through objects and light. No new people or reactions were introduced. The shot tests one crossing and cannot establish the whole route or the timing of later scenes.

## Validation and limits

This is a separate study under the Unreal content folder `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Hush`. Play L_Return with LS_Return, frames 716–921, at 24 fps. No changes to the production sequence, the KiKi performances, dialogue, score, Pressure House 09 or Night Market are required.

The 1600 × 900 Lumen preview uses five temporal samples. Movie Render Queue recorded 35.1 seconds for the selected motion take and 20.5 seconds for its 2560 × 1440 Path Tracer still, excluding startup and print development. The shared audio was copied from the previous cut. All 206 frame numbers, dimensions and sample counts were checked, with finite linear image values. The two largest image changes coincide with the two cuts. A separate visual check covered the frames on either side. These checks do not rule out subtle local shimmer.

The cab uses the same glass substitution as the Abyss study because the original screen-space material rendered nearly black in Path Tracer. Passenger glass uses a two-sided transmission surface with a secondary simulated return. The window seals have physical depth. Exterior suspension and fan details move with the cars as rigid assemblies.

Some unattended Unreal authoring sessions faulted in Python shutdown after the saves. The independent final level reload exited cleanly and validated all seven sequences, all 13 cut ranges, both audio sections and the references to the KiKi meshes and animation. The selected renders completed in separate processes.
