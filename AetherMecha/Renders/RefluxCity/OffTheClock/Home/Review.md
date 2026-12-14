# Off the Clock · Environment review

[Four frames](Off_the_Clock.jpg) · [Continuity with Night Transit and Pressure House 09](Continuity.jpg) · [Recorded shot plan](../../../../Environments/RefluxCity/OffTheClock/Authoring/ShotInventory.md) · [Unreal and Blender guide](../../../../Environments/RefluxCity/OffTheClock/Authoring/README.md)

**Stage A, awaiting artistic approval.** Transfer 06 is a working name for a former industrial service bay. Jay and Ryder share the space between a curtained berth and the garage. The shutter faces the service landing. The lights belong to the desk, the ceiling, the garage and the corridor. The friends have brought in a rail seat, a throw, an old receiver, a supper table and enough loose mechanical parts to make eating there inconvenient.

## Four views

| Frame | Display print | Original linear file | What to look for |
| --- | --- | --- | --- |
| 0 | [Home](Home.png) | [EXR](Linear/Home.exr) | A hub sketch and loose bearings have migrated onto the supper table beside the mugs. The sofa lies directly below the industrial ductwork. |
| 1 | [Two different engineers](Engineers.png) | [EXR](Linear/Engineers.exr) | Jay reads a remote Ruby controller archive. Beyond the post Ryder has his own diagnostic screen. Both men are absorbed in work when Ryder asks why Jay is working. |
| 2 | [Ryder’s project](Rig.png) | [EXR](Linear/Rig.exr) | The low wheel, supported leads, mismatched fittings, cooling cores and open cab show the improvised build. Ryder provides scale at the side of the frame. |
| 3 | [Delivery threshold](Doorway.png) | [EXR](Linear/Doorway.exr) | The lens is 63 cm off the floor. The open shutter leaves space for the reveal. It should be shut through the impact, opening after the reaction. |

## Visual assessment

The two-character view is the clearest setup for the exchange. Hold it through the opening argument. Compared with the Nightglass carriage, the green return on Jay’s cheek gives more information about what he is reading. Ryder’s profile remains legible in a separate pool of garage light. The turn of his head and the orange lens are easier to read than his iris color at this distance. Judge eye performance later at dialogue scale.

The rig shares Pressure House’s interrupted metal highlights and visible connections. The cooler and exposed pipes read more clearly than the suspension behind the tire. The repeating wheel tread, the clean floor in the foreground and the regular row of books are the areas where the set still looks most orderly. Keep the wide for geography, then favor the two-shot. The doorway has a clear landing and a red reflection to one side. Its short return wall limits the view into the corridor. Check the silhouette of the overturned drone against the pale threshold before committing to that camera.

## Validation and scope

The saved level was reopened in Unreal. All 28 imported modules, drawn material sections, screen centres, the two Nightglass cast overrides and six Sequencer bindings passed the checks. Each character retains 64 facial targets. The four cuts are one frame each. The original four recordings have matching SHA-256 hashes. The inventory covers 25 spoken turns on their source clocks.

Lumen was used for layout. Its red collar bounce on Jay’s neck is stronger than in the Path Tracer result. The Lumen log reported an unfreed allocation during Vulkan shutdown after writing the frames. The final Path Tracer run completed in 27.98 seconds of reported MRQ time for four frames, excluding startup and finishing. All four 2560 × 1440 scene-linear EXRs were finite and in camera order. Their samples and camera metadata are in [Stills.json](Stills.json). The print uses the established linear highlight diffusion, roll-off and subtle grain. A second print from the same renders matched the first byte for byte.

The characters are seated pose references. Screens are fixed readouts and their timestamps are set dressing. The cause of the blackout stays open. The shutter is a separate part. Its travel, hand contact, reach, the drone, dinner props, speech, sound mix and motion continuity are reserved for later stages. No production sequence was edited.
