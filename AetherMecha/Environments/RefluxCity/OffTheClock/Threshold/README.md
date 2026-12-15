# Off the Clock · Threshold

[Homeward · 16 seconds](../../../../Renders/RefluxCity/OffTheClock/Threshold/Homeward.mp4) · [Latch above Threshold](../../../../Renders/RefluxCity/OffTheClock/Threshold/Door.mp4) · [Muted half speed](../../../../Renders/RefluxCity/OffTheClock/Threshold/HalfSpeed.mp4) · [Film camera](../../../../Renders/RefluxCity/OffTheClock/Threshold/Carry.jpg) · [Alternate angles](../../../../Renders/RefluxCity/OffTheClock/Threshold/Profile.jpg) · [Contact and sync checks](Checks.txt)

This review edit leaves the production sequence untouched. Door compares the first 16 seconds of Latch (b61aa2e7) with the new edit below, using the new audio only. Off_the_Clock_Timing.mp4 was unavailable locally. The written cues and the Cinder and Latch prints supplied the timing reference.

## Picture and sound

At 24 fps, the first 156 frames come from Cinder (f914fa46), DeliveryAir 288–443. They retain the button insert, smoke, overturned drone and inverted receipt. The rest uses the new pickup at native speed. Cut ranges are inclusive.

| Review frames | Pickup frames | Action |
| --- | --- | --- |
| 156–301 | 0–145 | Inspect the damage, grip the lid and base, turn the carton |
| 302–318 | 171–187 | Left palm rolls under the load while the right hand keeps the box shut |
| 319–356 | 234–271 | Right hand releases and taps the control in passing at frame 342, 14.25 s |
| 357–383 | 289–315 | Return to the Cinder workshop framing at 14.875 s, with Jay and the truck in view |

The motor falls away offscreen with a muted latch around 15.67 s. The master bed runs continuously. Wind loses high frequencies and drops with the closure. The first 90 frames of the new sound match the corresponding Cinder samples exactly. Both encoded 16-second prints decoded with zero measured lag against the 48 kHz assembly. The local scene-linear correction softens amber spill on skin and preserves the orange lenses. The floor draft stays low and dim.

## Inspection

Reviewed the print with sound, muted and at half speed, with film and witness views of the transfer. At 12.083 s the right index, middle and ring pads are about 0.8, 1.0 and 0.4 mm from the rigid carton proxy. The left hand and forearm come within 0.9 mm at pickup frame 184, before the right hand releases after frame 234. Individual digits roll off naturally and the film view hides some of the support. Largest measured inset into the box proxy is 0.20 mm. Nearest arm samples remain 14.33 cm apart. The jacket probe found no crossings against the weighted torso shell over 148 tested poses per side. It excludes the first 7 cm around the elbow and the finger test excludes the shared webs. These checks sample the posed mesh at frame times.

The three edits advance across portions of the walk. Carton base height changes by +1.44, +1.07 and −1.06 cm at those cuts. No obvious visible jump remained. Feet are outside the switch framing, so continuous footfall phase across the last edit cannot be established visually.

## Reopening the work

Open L_Pickup with LS_Pickup under /Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Threshold. L_Witness and LS_Witness contain inspection angles. These are silent 360-frame source takes. The 384-frame edit with sound is in edit.py. Unreal reopened the saved pickup with 97 bindings, seven contiguous cuts, all 16 shutter sections and a 15-second Ryder animation. The 1280 × 720 Lumen review uses three temporal samples and the existing linear EXR finish.

For a new bake, run `bash local.sh` here in a separate workspace with an empty derived Threshold content folder. Retain the original local project paths, Python dependencies and source caches from Meridian, Aside, Contacts, Purchase, Cinder and Latch. Keep the earlier EXR and audio caches for the comparison. Saved maps and movies can be reviewed directly without a rebuild.
