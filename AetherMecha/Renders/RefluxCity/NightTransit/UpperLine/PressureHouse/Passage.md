# Pressure House 09 · Upper Line

[Watch the passage](Pressure_House_09.mp4) · [Three path-traced frames](Three_frames.jpg) · [Compare the original panorama](Comparison.jpg) · [Validation data](Checks.json)

**The shot works best when the passenger window passes under the fan.** Jay and Ryder provide a human scale for the guard, the warm arch behind it and the maintenance gallery. Pulling away from that window lets the same tram become a small part of the city. I would use this angle for the transition from the carriage to the wider district. The panorama remains stronger for explaining the rail network.

![Opening, midpoint and final image](Three_frames.jpg)

## Stills reviewed before rendering motion

| Upper Line frame | What I checked | Decision |
| --- | --- | --- |
| [271 · opening](Opening.png) | A dark return support frames the car. Bolts hold sharp against the turning blades. The edge of the next arch disappears into shadow. | An earlier angle centered the motor car and lit a near support almost white. Moving back along the consist brought the riders into the frame. I reduced the local wash and retained the blue edge on the arch. |
| [340 · middle](Intake.png) | The signal crosses the car, the nose clears the works, and the light picks up the louvers. The interior recedes behind the radial window bars. | Kept a brief partial occlusion for parallax. The right-hand support cuts across a window. It clears the fan and both passengers are visible again as the signal passes. |
| [408 · reveal](City.png) | VESPER, the upper tanks, distant cyan light and the lower passage become visible around the near hall. The tram and intake retain distinct silhouettes. | The change in apparent size and successive reveals justified motion. The view sacrifices some of the panorama’s lower railway and the length of the vanishing line. |

![Original and experimental Lumen frames at the same instant](Comparison.jpg)

The time match is 17 seconds into Upper Line. Both pictures use native Lumen output. The differing camera, local light, shutter and foreground construction make this a comparison of complete compositions. The original cyberpunk images informed the near-black framing, obstructed sightlines, smaller colored accents and luminous scale cue in the distance. The final path is more broadside than the steep street canyons in references 1 and 3. The original Astartes stills were unavailable for a direct check. I used the [EX-47E photographic comparison](../../../../Research/EX47E_PhotographicBay/Comparison_094.jpg) for guard relief, highlights on worn metal and motivated illumination.

## The take

Open `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Passage/L_Passage` and `LS_Passage` in the same folder. Lock the viewport to Camera Cuts. Play frames **271–408 inclusive** at 24 fps. The experimental level and sequence live on `experiment/pressure-house-passage`, based on **bb12c1d7**. The [original Pressure House study](../../../../Research/PressureHouse/Benchmark.md) and the Night Transit production assets remain unchanged.

- One copy of the 11-part assembly sits on the passenger alignment. Its 72 m deck replaces overlapping spans in this shot only. The neighboring stubs meet it at either end. Two existing return supports frame the near plane. No new district or crowd was built.
- A fixed 26.5 mm lens on a 36 mm wide gate moves from 5.2 m above the rail to 11.5 m. The camera retreats from the track and rises, with focus moving from 15.2 to 58 m at f/11. The centered shutter covers 45% of each frame, equivalent to 162 degrees.
- The 14-blade wheel turns at 17.4 rpm behind a fixed grille. A small bleed at the pipe flange uses the existing exhaust shader at a smaller scale on the exterior clock. It is deliberately faint and easiest to see near the start. It has no fluid simulation. The old roof exhaust and animated billboard remain in place.
- The shot uses less saturated pipework and rail finishes, the original repair segments and drainage masks, and different illumination in the three bays. A warm reflected band and cooler service strip travel across the car as it moves. Those surface details read mainly in the first half. At the widest point the arches, guard, signal and relative movement carry the image.
- The original exterior has car transforms without the interior pose tracks. I restored the seven existing clips from Night Transit on this sequence alone, offset by 677 frames to match its clock. The source sound, camera cut binding, media and atmosphere sections and 68 other inherited non-camera sections passed comparison. No dialogue edit or new performance was created.

## Rendering and limits

Unreal Movie Render Queue on Vulkan, RTX 4080 SUPER. All deliveries are 1920 × 1080. Times are the pipeline durations and exclude editor launches and encoding. Memory values are peak device heap allocations reported by Unreal, rounded to MB.

| Output | Spatial × temporal | Duration | Peak MB |
| --- | ---: | ---: | ---: |
| [Opening EXR](Opening_display_linear.exr) | 2 × 32 | 9.20 s | 9,124 |
| [Intake EXR](Intake_display_linear.exr) | 2 × 32 | 7.63 s | 8,996 |
| [City EXR](City_display_linear.exr) | 2 × 32 | 7.75 s | 8,932 |
| [Lumen motion](Pressure_House_09.mp4) | 1 × 6 | 45.05 s | 7,274 |

The stills use Path Tracer with reference motion blur, denoising and a six-bounce limit. Its arch recesses and spill around VESPER are richer. Its cab bubble reads as a flatter blue shape than the reflective glass in Lumen. The stills cannot establish path-traced temporal stability. The motion preview uses the established Lumen finish, with the original Upper Line audio interval. Unreal applied its display look once. The retained EXRs contain tone-curved linear display values. There was no external compositing or scene-linear grade. The full Lumen frame sequence remains in the local Saved/MovieRenders/Passage/Motion directory.

The movie has 138 distinct rendered frames and 5.75 s of stereo audio. The decoded audio correlation with the original interval is 0.9993. Over the final 25 frames, VESPER matched its source best at zero offset. Tracking the 14-blade pattern in the moving image yielded 4.36 degrees per frame on average, with no apparent reversals. I checked sampled decoded frames for popping, occlusion and passenger placement. Fine rail detail softens in motion. Virtual shadow map light and marking queues reported overflow during startup and warm-up. The shot preset allows 32 lights per pixel during Lumen capture. No capture-time recurrence was logged. Vulkan also reported one 512-byte image allocation at shutdown. The jobs completed and produced the requested files.

## Reproduction

In the [shot authoring directory](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/Passage), use the saved assets directly. The optional `integrate.py` rebuild writes the experimental copy. Run `bash run.sh check_sequence.py ScoutA ScoutB ScoutC PathA PathB PathC` and `python deliver.py --stills` for still review. After visual acceptance, run `bash run.sh Motion` then `python deliver.py`. The publisher uses the existing Condenser 04 helpers, OpenEXR, Pillow, NumPy, OpenCV, FFmpeg and FFprobe. Path Tracer launch switches apply to the render process only.
