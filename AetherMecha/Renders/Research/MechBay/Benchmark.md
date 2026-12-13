# EX-47E in the service bay

The strongest improvement in this test is the path-traced windshield. A cool overhead reflection describes the curve of the glass, a warmer strip turns the lower corner, and the seat is still visible between them. In the two Lumen renders the rim and the cabin read clearly, but much of the pane disappears. Look at the same area in the first row of the material crops. For a hero shot through this canopy, use the path tracer. For the full-body view, hardware Lumen gets much of the armor and lighting for about a quarter of the MRQ time.

[Three-render comparison](Rendering_comparison.png) · [Matched material crops](Material_crops.png) · [Neutral and composited views](Finishing_comparison.png) · [Final image](EX47E_Composited.png)

## Test controls

One parked EX-47E uses the project's closed-canopy DeckFit assembly and production markings. Both feet meet the slab. The Blender-built bay includes drainage channels, pipe brackets, hanging chains and recessed service panels. The near pipe frames the right side. A broad cool work light defines the armor, a smaller warm source separates the back edge, and a narrow inspection light gives the glass a reflection with a recognizable shape. The rear wall and the oil-dark concrete carry less light than the machine.

All three images are frame 0 at 1920 × 1080 from the same level and sequence. Camera metadata in all three EXRs confirms 35.5 mm, f/4.5 and an 8.484 m focus distance. The camera uses a 36 × 20.25 mm sensor, manual exposure with a fixed −6.8 EV adjustment and zero motion blur for the still. Geometry, exposure, material assignments and lamp positions are shared. Each comparison panel uses the same neutral display transform. Differences in the way Lumen and the path tracer handle translucency, secondary light and fog are part of the test.

## Measured rendering cost

Unreal Engine 5.8.4 on Linux, Vulkan SM6, NVIDIA GeForce RTX 4080 SUPER with 16,376 MiB, driver 595.112.07. Each row is one warm-cache, single-frame MRQ job in a fresh process. The jobs ran consecutively. The pipeline time comes from Unreal's completion log and includes job overhead. Launch-to-exit includes engine startup and shutdown. Peak renderer memory is a per-process NVML measurement sampled every 0.1 seconds. Adapter peak also includes the desktop and other resident processes. These are single-shot timings, not sequence throughput.

| Render | Spatial × temporal samples | MRQ time | Launch to exit | Renderer peak | Adapter peak |
|---|---:|---:|---:|---:|---:|
| A · Production software Lumen | 1 × 6 | 1.476 s | 10.773 s | 3,466 MiB | 11,211 MiB |
| B · Hardware Lumen with hit lighting | 16 × 1 | 2.047 s | 11.315 s | 3,965 MiB | 11,723 MiB |
| C · Unreal Path Tracer | 256 × 1 | 7.953 s | 18.063 s | 4,068 MiB | 11,844 MiB |

A uses the existing EX-47E cinematic preset, with the output range, resolution and EXR transform standardized for the comparison. B adds hardware-traced Lumen reflections, full-resolution reflection lookups and a finer volumetric fog grid. C uses the native Unreal path tracing pass, nine bounces and denoising. The renderer log and the EXR pass name both confirm path tracing. On this installation, the final denoise ran on the CPU in 1.575 seconds. Ray tracing was enabled only for the B and C processes. Native Vulkan path tracing succeeded, so the comparison required no translation to Cycles. [Measurement data](Measurements.csv) · [Epic hardware ray tracing guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-ray-tracing-in-unreal-engine)

## Material inspection

- **Enamel and steel.** A low-metallic paint layer transitions to exposed steel through the wear mask. The warmer original enamel contrasts with a cleaner, slightly cooler replacement forearm panel. Existing bevels produce narrow highlights on the plate edges. Broad finish variation, fine roughness and tangent-space normals use different texture scales. The strongest variation is around the armor hardware. The larger flat panels still look comparatively fresh.
- **Joints and rubber.** The pistons have a narrower, directional highlight. The dark steel beneath the gauntlet has a broader one. The gaskets use a nonmetallic, high-roughness finish with lower relief. These differences read in A as well as C. At this framing the reflection across the canopy contributes much more to the perceived improvement than small changes to the rubber.
- **Glass, toes and floor.** The exterior pane retains the existing curved shape and inner glazing. Its edge treatment and the reflected rectangular lamps reveal the laminate most clearly in C. In the running-gear crops, look beneath the toe segments for the difference in floor contact and at the shin for the separation between enamel and hose. A second source of softness in C is the denoiser. Small marks are clearer at native size than in a scaled browser preview.
- **Texture resources.** The test reused the project's authored wear mask and existing scanned iron color, roughness and tangent normals. The bay uses the project’s worn concrete finish. For a closer product shot, the most valuable missing assets are a plate-specific curvature and contact-wear bake, a calibrated brushed-steel direction map for machined components, and a dedicated canopy roughness map with localized wipe marks. Increasing samples alone will not add those features. [Iron scan](https://polyhaven.com/a/rusty_metal_03) · [Concrete scan](https://polyhaven.com/a/concrete_floor_worn_001)

## Finishing

The highest-quality master is a scene-linear half-float EXR written with the Unreal tone curve disabled. The neutral PNG is a display view of that master using an ACES-style fitted curve and sRGB encoding. The finished image adds a restrained, depth-weighted cool air layer largely behind the mech, soft halation on bright lamps, a luminance-aware highlight shoulder and fine monochrome grain. Compare the open air at the back right and the amber edge at the left shoulder at native size. The raw EXRs contain the original values above display white for an independent grade. An aligned depth EXR in centimeters accompanies them. [Path-traced original](C_Unreal_Path_Tracer.exr) · [Depth](Bay_depth_cm.exr) · [Epic cinematic image settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/cinematic-rendering-image-quality-settings-in-unreal-engine)

## Reproduce the frame

Open level `/Game/AetherMecha/Research/MechBay/L_ServiceBay` and sequence `/Game/AetherMecha/Research/MechBay/LS_ServiceBay`. The three presets in that folder are `MRQ_A`, `MRQ_B` and `MRQ_C`. The command below applies the required launch-only settings for B and C and records the measurements. Run it once for each letter. The separate Depth job supplies the Z pass for compositing.

```bash
cd /mnt/MECHA/AetherMecha/Research/MechBay
python3 render.py C
```

[Scene builder](../../../Research/MechBay/build_bay.py) · [Blender set source](../../../Research/MechBay/fabricate_bay.py) · [Compositing script](../../../Research/MechBay/finish.py) · [Production EXR](A_Production_Lumen.exr) · [Hardware Lumen EXR](B_Hardware_Lumen.exr)

## Limits of the result

The comparison establishes that this workstation can produce a more convincing hero still through the existing Unreal and Blender pipeline. It does not establish temporal stability, performance across a city-scale scene, or the best renderer for every Episode 1 shot. Before adopting path tracing for moving close-ups, the next discriminating test would be the same canopy reflecting a moving lamp for two seconds, inspected for denoiser shimmer and continuity at the glass edge. The Astartes reference stills were unavailable in this workspace, so this pass was judged against the written criteria and the matched rendered evidence.
