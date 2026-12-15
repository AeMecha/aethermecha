# Off the Clock · Fulcrum

[12-second pickup](../../../../Renders/RefluxCity/OffTheClock/Fulcrum/Work.mp4) · [Purchase followed by Fulcrum](../../../../Renders/RefluxCity/OffTheClock/Fulcrum/Ratchet.mp4) · [Muted half speed](../../../../Renders/RefluxCity/OffTheClock/Fulcrum/HalfSpeed.mp4) · [Alternate angles](../../../../Renders/RefluxCity/OffTheClock/Fulcrum/Contact.jpg) · [Working distance](../../../../Renders/RefluxCity/OffTheClock/Fulcrum/Profile.jpg) · [Cut to Jay](../../../../Renders/RefluxCity/OffTheClock/Fulcrum/Cut.png)

Open L_Workshop with LS_Workshop in /Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Fulcrum. This independent copy inherits Accord's reaction. Purchase (0d7ccadf) supplies the previous workshop print. Both versions run source frames 216–503 at 24 fps with the same 48 kHz production mix, cameras, common terminal lead and Jay tail. In Ratchet the revision starts at 12 s. Compare 1.4–5.5 s with 13.4–17.5 s. The second cut to Jay lands at 22.542 s.

Ryder reaches with his right hand during the dial adjustment. The left fingers release and the palm comes down on the fixed fluted housing by frame 281, leaving the adjacent control clear. The right forearm rotates into a diagonal grip, with opposing thumb, staggered finger closure, shoulder and chest effort, and shorter unloaded returns on the original clicks at 344 and 411. The left stays put for the glance and release. The shaft stays centered during the working strokes. The close-up still has a little finger clearance around a hard handle. Skin compression is approximated.

## Inspection

[Measurements](Checks.txt) include a preliminary Aside reference, followed by Fulcrum. The first arm-gap number is for Aside, not the Purchase comparison print. The revised minimum sampled arm gap is 27.69 mm at frame 252. Frames 466–468 clear by 135–139 mm. The largest estimated radial grip gap is 0.65 mm. The four sampled heel contacts in support.py are about 0.20 mm from the housing. The socket center stays aligned in XY with a fixed 1.3 mm vertical origin offset. Unsleeved seam probes report hits before the 24 clothing correctives. The corrected Cloth test reports zero. Finger checks exclude shared webs and do not certify every subframe or surrounding object. The independent Unreal reopen checked the camera and audio tracks and recovered the sampled animation within 0.002 mm at tested positions.

The Lumen print uses three temporal samples, 1920 × 1080 and the Meridian EXR finish. The witness cameras are for contact review only. Review at normal speed, then muted side by side in time with Purchase above Fulcrum in HalfSpeed.

## Local rebuild

Keep the Meridian, Aside, Accord and Purchase dependencies and scratch caches, including Purchase/WorkshopAfter. In this directory run `bash local.sh` with the project Python environment and Blender available. The saved maps and review copies work without regenerating scratch. The second-drive checkpoint stores the binaries. The show master remains unchanged.
