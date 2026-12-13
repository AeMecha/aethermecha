# EX-47E · Service light

Frame 094 catches the heel making contact while the front pads are still rolling down. The pale band beside the orange hose, the dark casting behind it and the small warm opening under the sole are the three places to watch. Together they establish the light direction, the thickness of the assembly and its position above the slab. [Matched comparison](Comparison_094.jpg) · [5.5-second film](EX47E_PhotographicBay.mp4)

| Frame 094, 1920 × 1080 | Treatment |
| --- | --- |
| [A · Previous finish](Frames/094_A_previous.png) | An exact copy of the finished frame from the loaded-step experiment. |
| [B · Relit bay](Frames/094_B_relight.png) | Path-traced environmental and lighting changes, viewed with the benchmark’s standard display transform. |
| [C · Photographic composite](Frames/094_C_composite.png) | The same beauty render as B, finished from linear light with scene depth. |

## What changed in the frame

The wall panel under the pipe is now a pressure station with two dials, a valve wheel, connected hoses and a caged work light. A steel inspection cover, a heavy feeder and a thinner companion cable sit beside the existing drain in the near foreground. The heel passes in front of both the work light and the old pipe as the camera moves. Neither piece of equipment enters the tread path.

The slab retains the production concrete scan. An 8-metre world-space mask places absorbed stains beside the drain, paired cart scuffs along the aisle, fine cracks at selected joints, and interrupted ochre service markings. The dark patches broaden or sharpen reflections through roughness as well as changing pigment. The panel faces, original floor seams and contact plane are retained. [Floor mask authoring](../../../Research/EX47E_PhotographicBay/floor.py) · [Existing texture source record](../../../Environments/RefluxCity/MaintenanceRoom/JaysQuarters/Surfaces/Sources.json)

A cool side light grazes the enamel and cooler lips. An amber return enters low from the back, where it can be seen through the moving linkage. The overhead contribution was reduced. A suspended cable ladder interrupts the industrial spot on its way to the apron. The first trial threw a bright wash across the floor and made the far leg compete with the near foot. Subsequent frame-094 renders reduced those sources and tied the ladder into the overhead structure. The final still was reviewed before rendering motion.

The original 32 mm lens, low dolly, shutter and manual exposure are retained. The new lens setting is f/5.6 with focus at 2.72 m, down from f/7.1 at 2.95 m. The rear wall softens while the toe blocks, fasteners and floor junction remain available for inspection. The saved-level comparison found the same 52 moving mesh references and material assignments, plus identical animation on all 53 bound actors including the camera. All 76,287 transform keys matched. [Stage audit](StageAudit.json)

## The finish

Unreal exports the beauty with its tone curve disabled. A separate MRQ pass supplies camera depth. The finishing script integrates a drifting bank of air above the service station, stopping along each ray at the first visible surface. A sparse population of depth-tested particles passes through that air. A soft bright pass redistributes highlight energy over two radii, followed by a small warm halation contribution. Local contrast on log luminance, cool shadow and warmer highlight balances, and a photographic shoulder run before the display transfer. Fine grain is seeded independently at each frame. Exposure and grade do not adapt frame by frame.

B and C receive one scene-to-display transform each. The linear beauty and linear depth are archived separately and can be regraded without opening Unreal. Stills are sRGB. Video is tagged BT.709. [Linear still](Frames/094_ServiceLight_linear.exr) · [Still depth in centimetres](Frames/094_depth_cm.exr) · [Motion EXRs](LinearPreview/) · [Motion depth](DepthPreview/) · [Grade controls](../../../Research/EX47E_PhotographicBay/Grade.json)

The successful change is the separation of distances across a single moving foot. The strongest remaining giveaway is the identical, sharply angular outer shape of the three toe pads. Another limitation is that the supplemental atmospheric pass uses the nearest opaque surface. It cannot reproduce multiple scattering or sharp secondary reflections of individual dust motes. The Astartes reference stills were unavailable in the accessible project files, so direct image matching was not verified.

## Motion review and render cost

I inspected the finished output at load, lift, mid-swing, approach, heel contact and final settle. At lift the moving shin uncovers the amber pool on the floor. At touchdown the shadow closes under the foot and the warm light narrows to a slit. The pressure dials and the cover by the drain give stable scale references throughout. The far leg still catches a strong highlight early in the swing. The depth-of-field setting leaves its simpler construction visible.

Both 1280 × 720 previews decoded to 132 frames at 24 fps, or 5.5 seconds. A motion-compensated check at 640 × 360 measured changes between successive frames in low-gradient areas. For the finish, the median pair’s 95th-percentile change was 2 levels on an 8-bit scale. The largest was 4, during lift at frames 55–56. This check is less sensitive to fine subpixel edge chatter. [Ungraded motion](EX47E_ServiceLight_Ungraded.mp4) · [Comparison and temporal measurements](Validation.json)

| Final MRQ pass | Sampling, spatial × temporal | MRQ time | Peak renderer GPU memory |
| --- | --- | ---: | ---: |
| 1920 × 1080 beauty, frame 094 | 32 × 4 | 6.94 s | 4,566 MiB |
| 1920 × 1080 depth, frame 094 | 1 × 1 | 1.23 s | 4,407 MiB |
| 1280 × 720 motion beauty | 24 × 4 | 3 min 21 s | 4,073 MiB |
| 1280 × 720 motion depth | 1 × 1 | 5.85 s | 3,989 MiB |

The beauty passes used Vulkan Path Tracer, nine bounces and shutter sampling before denoising. Preview finishing, archiving and encoding both movies took another 39.1 seconds. The motion beauty and depth archives occupy about 427 MiB combined.

## Reopen or regrade

Open the [research map](../../../../UnrealProjects/AetherMecha/Content/AetherMecha/Research/EX47E_PhotographicBay/L_ServiceLight.umap) and the [Level Sequence](../../../../UnrealProjects/AetherMecha/Content/AetherMecha/Research/EX47E_PhotographicBay/LS_ServiceLight.uasset). Play frames 0–131 at 24 fps. The map shows the practical relight. The separate finish is visible in the exported movie.

The authoring directory contains the Blender dressing source, Unreal stage builder, MRQ runner, compositor and checks. To regrade, run the following from that directory using Python with OpenEXR, NumPy, OpenCV, SciPy and Pillow, plus FFmpeg on PATH. [Authoring files](../../../Research/EX47E_PhotographicBay/)

```sh
python composite.py Still --archive
python composite.py Motion --archive
```

The independent research branch starts at `e8cc836f`. The earlier loaded-step film and its archived EXRs remain at that revision, and the original Variant D checkpoint is `535aca05`. [Original motion benchmark](../EX47E_LoadTransfer/Benchmark.md)
