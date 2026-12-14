# Off the Clock · Meridian

This branch starts at Foundry `6cd4ab19`. Each pass uses a separate tag on the Meridian branch. The Foundry worlds, shots, exported film and production content remain on their original paths. All dimensions in the Blender tooling use metres. Blocking and the contact solver use centimetres. Time runs at 24 fps.

## A · Controls

[Matched camera studies](../../../../Renders/RefluxCity/OffTheClock/Meridian/Controls.png) show the inherited camera, a neutral task-light check and the residence practicals. The three-column inset pad, gasket, through fasteners and independently lit collar draw on the [Schurter keypad sheet](https://www.schurter.com/en/datasheet/typ_Piezo_Keypads.pdf) and [PSE 27 indicator](https://www.schurter.com/cns/datasheet/typ_PSE_NO_27.pdf). The apartment retrofit has a moving spring control. The old long plunger is replaced by 3.1 mm of travel. The index pad, door status, green annulus and existing servo cue share Delivery frame 311.

The test stand uses a stationary graduated bezel, moving knurled cap and a sprung recessed test switch. The salvaged keyboard exchanges I and semicolon so G, H, I and L match the actual animated locations. Small ochre marks pick out these four shortcuts. Their recorded operation and playback timing remain intact.

Use Blender on `controls.py`, run `score.py` and `bash panels.sh` then `panel_sheet.py`. Inspect `ContactChecks.json` from `audit.py`. Test worlds have no soundtrack and have dedicated neutral lights. The three picture units retain separate audio stems.

## B · Movement

Use `bash validate_pose.sh` to sample the uncompressed animation and `bash body.sh` for the five matched trials and wider inspection views. `reel.py` assembles the 43.125-second comparison. Left is Foundry and right is the performance study. The neutral reel deliberately retains furniture and gives camera positions from the room rather than a disembodied skeleton. The inspection cameras are separate from the edit.

The previous constraints aimed the wrist with little freedom at the elbow. The hand at the mouth could reach its mark but needed a severe bend. `mechanics.py` shifts elbow steering, forearm twist and palm orientation together. The eating pose now brings the head and shoulder toward the slice. The peak angle between the forearm and hand fell from 70.6 to 38.5 degrees at the bite and from 33.3 to 19.1 degrees at the switch. The brace stays anchored as the trunk preloads and unwinds with the two ratchet returns. The typing fingers have staggered preparation and release. The MF walk source, ground constraints, chair transfer and sound edit remain in place.

`anatomy.py`, `proportions.py` and `hands.py` keep changes local to these animation tracks. The mesh audit found limited vertices around small joints. Adjusting transverse joint scale and the pose uses the current weights without modifying the source skeleton, hand topology or facial morphs. This helps the silhouette but does not create new knuckle loops or deformable finger pads. Surface sampling shows about 1 mm of overlap with simplified grip volumes. See SurfaceChecks.json, ToolChecks.json and WristChecks.json. No claim of collision-free clothing, beard or fingertips is implied.

## C · Equipment, home and continuity

Use Blender on `machine.py`, `detail.py` and `supper_detail.py` to recreate the local prop assemblies. The valve block, flanged rotor guards and motor leads, terminal bezel, speaker baffles, door return and service panels carry the control design into the wider frames. Upholstery binding, the rolled enamel cup rims and the folded carton respond to the existing practicals. The residence layout, printed artwork, frames, floor and fairy-light positions are inherited. I retained the non-emissive print materials. The highest-value floor change is contact at the drop, with the conduit and access work confined to the visible corridor.

Both picture units now use the same box base, lid, hinge, compressed corner and contents. The old state flipped across the handoff. Run `parcel.py` for position, rotation, scale and hinge checks and Blender on `Fixtures.blend` with `collision.py` for impact checks. The revised carry cuts to a wider side view at 65.5 s. It still compresses the walk, but shows the table, seat and load together before Ryder lowers the carton. The slice and the torn remainder use the same crust treatment. Grease transfer, the spill on the lid and imperfect repair stay visible.

The rotor and damaged-carrier contact tests, matched motion studies `Trials/DeliveryFall.mp4` and `Trials/SupperBack.mp4`, reopened maps and Path Tracer spot checks precede integration. The tipped blades, smoke, fastener contact, door clearance, arrival on the sofa and bite were the review priorities. Visible fine details vary with shot distance and lighting. The game mesh still has a defined hairline and the very thinnest strands can dither in Lumen.
