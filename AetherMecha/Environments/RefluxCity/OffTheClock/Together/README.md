# Off the Clock · Together

[Full review](../../../../Renders/RefluxCity/OffTheClock/Together/Off_the_Clock_Review.mp4) · [Workshop comparison](../Tact/README.md) · [Return comparison](../Sill/README.md) · [Timing and decode checks](Checks.txt)

A separate review print of the 96.5-second Off the Clock scene. All angles were rendered at 1920 × 1080, 24 fps, using Lumen and three temporal samples per frame. The EXRs use the existing Meridian display finish with the return corrections restricted to the two Sill takes. Stereo audio runs continuously at 48 kHz with a single AAC encode. No production sequence or previous print was replaced.

[Workshop and delivery frames](../../../../Renders/RefluxCity/OffTheClock/Together/first.jpg) · [Carton and return frames](../../../../Renders/RefluxCity/OffTheClock/Together/walk.jpg) · [Dinner and closing frames](../../../../Renders/RefluxCity/OffTheClock/Together/closing.jpg) · [Comparison against the two standalone edits](Match.txt)

## Cut list

All frame ranges below are inclusive, starting at zero.

| Film frames | Source | What to check |
|---|---|---|
| 0–887 | Tact 0–887 | Dashboard 238–239, supporting hand 262–278, pickup 290–312, seat at 313, manual returns at 344 and 411, Jay at 469, Accord reaction at 504–560 |
| 888–1331 | Cinder 0–443 | Crash, smoke, opening control, wind and inverted delivery receipt |
| 1332–1477 | Sill Pickup 0–145 | Lift and turn |
| 1478–1494 | Sill Pickup 171–187 | Left fingers and palm under the carton from the first frame of the second angle |
| 1495–1532 | Sill Pickup 234–271 | Control in passing at 1518 |
| 1533–1571 | Sill Crossing 289–327 | Local light-brown hair under the workshop fixture, carrying the box toward the sofa |
| 1572–2315 | Meridian Supper 240–983 | Set-down, lid, shared joke, terminal |

The return edit spans exactly 49–65 seconds. Its closing walk continues for another 12 frames into the existing 65.5-second sofa cut. This uses the next frames of the same take without repeating a step, introducing a new shot or prolonging the view of the shutter. The edit elides travel between angles. The socket contact is in the print mix only. Existing dialogue and music cues stay on their original timeline.

## Rebuild

Use the branch with the large files restored from the checkpoint disk. Run `bash local.sh` from this directory on the production workstation. The five saved review presets live under /Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Together. Use `--print-only` with the existing EXRs and render logs, or `--presets` to regenerate presets first. The scratch folder is Saved/MovieRenders/Together. Source recordings and the previous contact studies remain in their own directories. The original Meridian cut remains available [here](../../../../Renders/RefluxCity/OffTheClock/Meridian/Off_the_Clock.mp4).
