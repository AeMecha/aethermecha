# Off the Clock · Sill

[Homeward](../../../../Renders/RefluxCity/OffTheClock/Sill/Homeward.mp4) · [Threshold above Sill](../../../../Renders/RefluxCity/OffTheClock/Sill/Door.mp4) · [Half speed](../../../../Renders/RefluxCity/OffTheClock/Sill/HalfSpeed.mp4) · [Frames 301–316](../../../../Renders/RefluxCity/OffTheClock/Sill/Cut.jpg) · [Hair comparison](../../../../Renders/RefluxCity/OffTheClock/Sill/Hair.jpg)

This 384-frame, 24 fps return uses the Threshold timing and identical stereo PCM. Cinder's first 156 frames include the overturned display. The 228-frame pickup edit still uses 0–145, 171–187, 234–271 and 289–315. The control press stays at 14.25 seconds. The last camera begins at 14.875 seconds.

The left hand rolls under the carton earlier and the wrist rotates to share the load with the fingers. The grip travels with the carton, with the elbow following its lift. In [the film angle](../../../../Renders/RefluxCity/OffTheClock/Sill/Carry.jpg) and [alternate angles](../../../../Renders/RefluxCity/OffTheClock/Sill/Profile.jpg), compare source 145 and 171, the two sides of the cut. The shot still skips 25 source frames of walking. The base rises 1.44 cm during that ellipsis. The closest measured skin clearance is 0.41 mm before the cut and 0.26 mm after it. For review frames 302–318 the thumb, index and middle regions stay within 0.44 mm of the nominal carton while the lower arm clears it by over 4 mm. The earlier flip still has a measured 0.19 mm skin inset. These measurements approximate the carton as a rigid box and do not simulate hand compression. See [measurements and decoded sync](Checks.txt).

Only the view crossing the overhead fixture uses two local material instances for the hair. They reduce the specular response, broaden the highlight and preserve the brown base. The hair sheet compares Threshold above Sill at matching source frames. The cool fixtures, exterior lighting and shot grade remain unchanged.

## Reopen

Use L_Pickup and LS_Pickup under /Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Sill for the main action. L_Crossing and LS_Crossing use the same performance for the overhead angle. L_Witness and LS_Witness provide inspection views. These are silent source takes. The independent 720p comparison and 1080p full review use the same edit and audio. For a fresh bake run `bash local.sh` here with the prior project's Python dependencies, Unreal assets and local caches, including the Cinder delivery render, Aside wind, Threshold render and Meridian stereo source. The review movies do not depend on scratch data.
