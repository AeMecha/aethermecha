# Off the Clock · A home in Transfer 06

**Stage A, awaiting artistic approval** · [Interactive comparison](Review.html) · [All four pairs](Comparison.jpg) · [Refined stills](Residence.jpg) · [Unreal and Blender guide](../../../../Environments/RefluxCity/OffTheClock/Residence/README.md)

Open Review.html locally and drag across the frame. The left side shows the original, the right the refinement. The two links below each picture open the full 2560 × 1440 images. Each pair uses the same camera, pose, sample count and print treatment.

| Camera | Original 23f179cd | Residence | Scene-linear master |
| --- | --- | --- | --- |
| Home | [Before](../Home/Home.png) | [After](Home.png) | [EXR](Linear/Home.exr) |
| Engineers | [Before](../Home/Engineers.png) | [After](Engineers.png) | [EXR](Linear/Engineers.exr) |
| Rig | [Before](../Home/Rig.png) | [After](Rig.png) | [EXR](Linear/Rig.exr) |
| Doorway | [Before](../Home/Doorway.png) | [After](Doorway.png) | [EXR](Linear/Doorway.exr) |

## What changed

**Home.** Someone left a sweatshirt on the sofa arm and a hand of cards out beside the engineering sketch. The folded throw, notebooks, stereo, shared headphones and little tea shelf give the room a life away from work. The mug and bowl still have a place on the table. Four strings of 68 tiny lights in total follow the shelves, berth, workstation and column. The difference is strongest where a bulb catches a shelf edge or the steel post.

**Engineers.** This is the clearest frame for the opening joke. Jay’s unfinished electronics sit just behind the keyboard. Across the beam, Ryder has put the part he is testing within arm’s reach. The two screens and work lights still separate their activities. The face lighting stays cool. The bright print over Jay’s terminal is the strongest new color accent. The viewer can still read the archive beneath it. All diagnostic details are inherited, provisional graphics. They establish no finding about the outage.

**Rig.** The vented panel in the foreground belongs to the exposed assembly. The leads run back along the machine and leave Ryder a free side to stand up. His controls and the removed panel read clearly. The fine labels are secondary at this distance.

**Doorway.** The private nameplate, key hooks and modified call box sit inside the old transfer bay. The landing extends another 1.5 m into the corridor. Its red return light breaks up the far wall while the centre of the approach stays empty. The shutter is open in both views.

## Prints

The four supplied files match their [source hashes](../../../../Environments/RefluxCity/OffTheClock/Residence/Source/Prints/SHA256SUMS). Model Collapse is framed over the sofa. Ghost hangs at the berth curtain on a taped backing. Can You Believe to Learn is pinned above the terminal. Pagan sits on a small board at the old meter. The paper takes light from the room. The image files retain their original color, borders, aspect ratios and signatures.

## Stage A checks

- The Unreal map reopened with four matching cameras, six bound objects, 68 bulb lights and both 64-target characters. The remote archive and diagnostic monitor are in their original positions.
- The keyboard and trackball are 53.4 and 48.0 cm from Jay’s respective shoulders. His knee centres have at least 13.3 cm overhead. Ryder’s jig and switch measure 44.5 and 54.5 cm against roughly 59.8 cm of arm reach. The seated sightline clears the centre post. These are static reach checks.
- From the stool, the standing path has at least 36.5 cm of radial clearance. The route to the release and onto the landing has 44.7 cm. The way back to the table has 38.2 cm. The tight spot is the turn to the sofa at 31.5 cm. The table now leaves a 44 cm gap to the sofa. Approach it from the aisle.
- The 16 panels have a minimum calculated rigid section gap of 7.78 mm across 1,001 sampled positions. The usable opening is approximately 1.67 m wide by 2.17 m high above the drain. In Unreal, all 135 exterior checks matched the expected obstruction or clearance at closed, halfway and open positions. Closed impacts register on the outer skin at world Y 372.85 cm. The moving props and character interactions have yet to be staged.
- A headless import encountered a Python finalization error after saving. Independent map and collision sessions succeeded. Movie Render Queue completed the four Path Tracer frames in 30.14 seconds of pipeline time. All EXRs passed the [frame and sampling checks](Stills.json). The former set and its render archive remain at [the Stage A checkpoint](../Home/Review.md).

This review stops before Stage B. No drone, food handling, timed performance, dialogue edits or episode changes were introduced.
