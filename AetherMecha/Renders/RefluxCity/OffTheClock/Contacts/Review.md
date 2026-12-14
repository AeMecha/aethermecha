# Off the Clock · Stage B review

[Watch the courier crash](Courier_Contact.mp4) · [Jay and the residence](Home_Continuity.jpg) · [Eleven prop tests](Stage_B.jpg) · [Open the two Unreal sequences](../../../../Environments/RefluxCity/OffTheClock/Contacts/README.md)

## The return home

Compare the original residence at `5d8cc9b9` with the same four camera positions. [Jay](Jay.png) has his full hair, including the [crown](Crown.png). His beanie rests on the coffee table. Both new maps carry the same change.

| Camera | Approved residence | Hair and beanie revision |
| --- | --- | --- |
| Home | [Original](../Residence/Home.png) | [Current](Home.png) |
| Engineers | [Original](../Residence/Engineers.png) | [Current](Engineers.png) |
| Rig | [Original](../Residence/Rig.png) | [Current](Rig.png) |
| Doorway | [Original](../Residence/Doorway.png) | [Current](Doorway.png) |

## What to watch

- [Readback](Readback.png), [keys](Keys.png) and [Ryder's bench](BenchTest.png) show the selected archive row, input travel and the coupling in test position. The archive leaves the cause of the outage unresolved.
- [Impact](Strike.png) is at 0.500 seconds in the clip. The shutter stops the guard, the delivery craft rolls and the pads take the weight at 1.000 second. [Landing](Landing.png) shows the skewed housing and [confirmation](Confirmation.png) shows the message. One rotor keeps trying to start while a thin plume rises from its motor. The cut to the room waits until the shutter has cleared the lens.
- [Release](Unlatched.png) shows the carton partway out of the inverted carrier. [The closed box](Parcel.png) makes dinner look salvageable until [the lid opens](HalfOnTheLid.png). Compare [the repair](Restored.png) and [the lifted slice](Serving.png). The box and slice are held in space at their test positions. Hand contact and the actors' performances belong to the next stage.

## Checks and limits

The motion test runs for 108 frames at 24 fps in Lumen, 1280 × 720. The only soundtrack is the supplied crash. [Decoded audio](Sync.json) matched the source at 24,000 samples into the 48 kHz export. The 17 inspection frames use Unreal Path Tracer at 2560 × 1440 with 2 spatial and 64 temporal samples. [Scene-linear EXRs](Linear/) retain the original values before the Night Transit print treatment. See [residence metadata](HomePath.json) and [prop metadata](PropsPath.json).

[Contact tests](../../../../Environments/RefluxCity/OffTheClock/Contacts/Measurements.json) found 14.2 mm minimum lateral clearance at the open catches and 28.2 mm above the carrier after the lift. The lid clears the table through 104°. Small surface offsets remain at the support and tabletop, under 0.15 mm. All four control targets fall within estimated arm reach. The sampled motor blades cleared both the original and bent guards. This checks the authored trajectory and physical space for blocking. It does not test live physics or animated fingers.

[Fresh editor verification](../../../../Environments/RefluxCity/OffTheClock/Contacts/Reopened.json) resolved all 8 and 52 bindings respectively, both characters' 64 morph targets, the installed props and all 135 shutter probes. Some headless authoring sessions reported an error during Python shutdown after saving. Independent reloads and the renders succeeded. The prior Stage A maps and all completed episode footage are unchanged.
