# The Ruby · Azure Cloud

[After Hours review](../../../../../Renders/RefluxCity/TheRuby/RyderBar/AfterHours/Ryder_Azure_Cloud_After_Hours.mp4) · [Matched frames](../../../../../Renders/RefluxCity/TheRuby/RyderBar/AfterHours/Before_After.jpg) · [Original](../../../../../Renders/RefluxCity/TheRuby/SensualPrime/Ryder_Azure_Cloud.mp4) · [Checks](Checks.json)

## Review

Open `L_Rail` and play the parent `LS_Rail` in Sequencer under `/Game/AetherMecha/Cinematics/RefluxCity/RyderBar/AfterHours`. The parent carries the existing club performance and the bar action lives in `LS_Rail_Action`. The 340 frames begin at frame 2112 in the parent, or zero in the review movie. The movie uses the original stereo mix. The isolated map requires Sequencer playback.

| Review frames, inclusive | Action |
|---|---|
| 0–43 | Ryder and KiKi across the rail |
| 44–131 | Ryder places the order |
| 132–209 | Bottle and pour |
| 210–239 | KiKi replies |
| 240–260 | Release |
| 261–306 | Slide and catch |
| 307–339 | Ryder with the drink |

## Continuity

The [Off the Clock reaction](../../../OffTheClock/Accord/README.md) supplies the Accord mesh, cropped brown hair, facial shading, beard, amber lenses, blue eyes and mechanic’s jacket. The workshop sleeve shapes stay inactive in this seated performance. The new animation asset carries the original Azure Cloud samples on the compatible skeleton. Reopening both maps in a separate editor process confirmed the same targets, camera cuts, skeletal section timing and local keyed transforms. All 91 bone transforms matched over 341 samples including the terminal key. All eight facial curves matched. These comparisons cover the motion data. Different mesh weights, facial shapes and materials still affect the visible result.

KiKi keeps her blue groom, pink irises, dress and original take. Local materials restore definition to the eyebrows, lashes and eyes and control highlights on her skin and dress. Light from the rail separates the seated figures from the club. Bottles on the shelf catch small amber and violet reflections. The original shot still places a bright reflection in Ryder’s near lens on the order.

Only the copied parent mutes the later club blackout during preroll. The pour caches now explicitly hide at their existing out points so later camera warmups cannot freeze the jet or duplicate the drink. Check the bottle at frame 219 and the empty rail at 257. The original level, parent, bar take and feature cuts are unchanged.

## Reproduce

The saved Unreal assets are in commit `559792c5`. Run these commands in this directory from the existing Unreal and EXR grading environments. The finish uses NumPy, OpenCV, OpenEXR and Pillow, the existing Night Transit print functions, FFmpeg and the project machine’s Noto Sans fonts.

```bash
bash editor.sh check.py
python3 mrq.py Print
python3 finish_bar.py Print
python3 review.py
```

For a fresh reconstruction run `bash editor.sh build.py` and `bash editor.sh liquid.py` before the checks. The map and sequence are isolated copies. The full print uses Lumen, 1920 × 1080, 24 fps and three temporal samples. The club uses streaming and a bounded rendering cache for this job. The print applies fixed per-shot trims to scene-linear EXRs and the existing optical finish. No global render settings change.

This review used a 51-frame pickup for frames 210–260 after the liquid visibility correction. To reproduce that workflow, run `python3 mrq.py Service` after Print, then use `python3 finish_bar.py WithService` instead of the ordinary Print finish. The two MRQ jobs reported 8m 15s and 1m 37s, respectively. The offscreen pickup process needed release during shutdown after the completion marker. The collected linear frames were checked for size, sample count, frame number and finite values. Temporary EXRs live under Saved and are excluded from the checkpoint.
