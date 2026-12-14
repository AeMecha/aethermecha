# Off the Clock · Meridian

This branch starts at Foundry `6cd4ab19`. Each pass uses a separate tag on the Meridian branch. The Foundry worlds, shots, exported film and production content remain on their original paths. All dimensions in the Blender tooling use metres. Blocking and the contact solver use centimetres. Time runs at 24 fps.

## A · Controls

[Matched camera studies](../../../../Renders/RefluxCity/OffTheClock/Meridian/Controls.png) show the inherited camera, a neutral task-light check and the residence practicals. The three-column inset pad, gasket, through fasteners and independently lit collar draw on the [Schurter keypad sheet](https://www.schurter.com/en/datasheet/typ_Piezo_Keypads.pdf) and [PSE 27 indicator](https://www.schurter.com/cns/datasheet/typ_PSE_NO_27.pdf). The apartment retrofit has a moving spring control. The old long plunger is replaced by 3.1 mm of travel. The index pad, door status, green annulus and existing servo cue share Delivery frame 311.

The test stand uses a stationary graduated bezel, moving knurled cap and a sprung recessed test switch. The salvaged keyboard exchanges I and semicolon so G, H, I and L match the actual animated locations. Small ochre marks pick out these four shortcuts. Their recorded operation and playback timing remain intact.

Use Blender on `controls.py`, run `score.py` and `bash panels.sh` then `panel_sheet.py`. Inspect `ContactChecks.json` from `audit.py`. Test worlds have no soundtrack and have dedicated neutral lights. The three picture units retain separate audio stems.
