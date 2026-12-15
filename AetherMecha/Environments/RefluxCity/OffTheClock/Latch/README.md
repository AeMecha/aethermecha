# Off the Clock · Latch

[Homeward](../../../../Renders/RefluxCity/OffTheClock/Latch/Homeward.mp4) · [Cinder above Latch](../../../../Renders/RefluxCity/OffTheClock/Latch/Door.mp4)

This review runs 21.5 seconds at 24 fps. For the first 156 frames use Cinder’s Delivery frames 288–443 with their original audio. In the Unreal folder `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Latch`, open L_Pickup and LS_Pickup for the remaining 360 frames. The upper image of the comparison stops at 16 seconds where the original preview ended. Both movies use the Latch mix. The pickup adds five seconds for the control, shutter and walk back toward Jay. Any future integration must shift the couch cut and its dialogue accordingly. The feature edit is unchanged.

## Performance and sound

- At 10.5 s the carton starts to lift inverted. Through the turn the palms follow the carton edges. The thumbs and two outer fingers loosen at different times, then tighten again as the print comes upright. There is slight keyed give in the lid.
- Ryder takes the load on his left hand and forearm as he passes the sill, keeping it close against his torso. His right index finger meets the switch at about 17.21 s. He turns back inside during the descent. The sixteen existing shutter sections settle at 19.62 s.
- The same recorded speech and wind continue into the new pickup. The motor descends at a lower pitch and ends on a short filtered solenoid sound. As the light gap disappears, the wind loses high frequencies, then falls away into the ongoing terminal track. The next exchange stays with the later scene.

## Validation and limitations

The independent Unreal reopen checked 101 bindings, ten camera cuts, the inverted receipt mesh, all shutter bindings and the 15-second animation and mix. The saved 720p Lumen review uses three temporal samples. The carton remains closed throughout. The solver uses side and underside contacts against a rectangular proxy with restrained lid compression. This is a keyed performance. It does not simulate soft tissue or cardboard dynamics.

At 24 Hz the closest sampled points across Ryder's arms stayed 14.33 cm apart during pickup and return. The carton cleared the control housing proxy by at least 1.19 cm on the sampled grid. Skin vertices reached up to 1.86 mm inside the simplified carton envelope mid-turn, and the nearest point of the left hand briefly reached about 4 mm outside it. Subframe contact and individual fingertips are not guaranteed by the test. The camera shows the load transfer more clearly than the underside of the left palm.

## Rebuild

Use the saved Unreal assets for playback. For regeneration first build the Meridian, Aside, Accord, Purchase and Cinder dependencies, including the cached skin and Cinder DeliveryAir frames and Alley.wav. Run `bash local.sh` here with the same Python installation as Purchase. The script writes to Latch. It derives the isolated pickup from the saved Meridian authoring code without editing the source. Use bounds.py with Cinder’s actors.json to check the panel. Use trace.py to inspect per-frame joint rotations. Run qc.py on the finished reviews to check all decoded frames, audio lag and contact estimates.
