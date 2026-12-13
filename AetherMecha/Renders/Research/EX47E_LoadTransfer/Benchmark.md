# EX-47E · A loaded step

A single 5.5-second take brings the starboard shin out of the shadows and toward the lens. The heel touches first. The toe pads roll down, then the chassis makes one small recovery while the foot stays on the slab. The opposite leg and a fixed floor seam give the viewer two references for the movement. [Finished film](EX47E_LoadTransfer.mp4) · [Ungraded viewing copy](EX47E_LoadTransfer_Ungraded.mp4) · [Side-by-side frames](Comparison.jpg)

## Performance

| Time at 24 fps | What to look for |
| --- | --- |
| 0:00–1:12 | The support leg takes the load. The near heel rises while its front pads still touch. |
| 1:12–3:10 | The starboard foot clears the floor and advances. Peak measured clearance is 21.7 cm at frame 65. Watch the changing gap between the sole and its shadow. |
| 3:10–4:18 | The heel leads the approach, with first sustained contact near frame 93, about 3.9 seconds. The toe pads rotate onto the floor, spreading contact from the heel to the whole tread. |
| 4:18–5:12 | The foot has stopped translating. The suspension continues moving, recovers and settles under load. |

Times in the table are seconds and frames. The take uses production articulation frames 873–940. These include the existing knee, ram, toe springs, hatch, arms and segmented pressure hoses. The sequence samples their retimed transforms twice per display frame. One segment near the top of the pressure line passes through an Euler angle singularity. Choosing continuous equivalent angles preserves that segment’s smooth sweep. The visible orange coolant return is secured to the moving casting. Its collars travel with the leg.

For contact, the convex support vertices come from the evaluated production soles and all three individual toe meshes per foot. The port foot is pinned. The starboard pivot travels 189.8 cm in plan and the actual ground adjustment peaks at 1.64 cm. The clearance check uses the continuous flat top of the bay slab. It measures the rigid treads and leaves the existing spring action on the toes. [Support traces for every frame](Contact.json)

## Camera, light and finish

A 32 mm lens moves about half a meter and rises from 27 to 31 cm above the slab. Manual focus stays at 2.95 m and f/7.1. The existing grated floor rail enters the lower corner. The warm rear gantry separates the knee and rear wall. A narrow cool inspection light grazes the casting, fastener seats and fittings. As the leg turns, the socket rims catch light briefly while the orange jacket carries a longer reflection and the cooler recesses stay dark.

The path-traced master is a sequence of 132 scene-linear half-float RGB+A OpenEXRs. It retains the render before finishing and carries Unreal camera and sampling metadata. The ungraded MP4 uses the same base display transform as the earlier still benchmark. In the separate composite, a selective linear-light diffusion pass softens concentrated highlights, a gentle color adjustment separates the cool shadows from the warm bay, and a soft shoulder preserves headroom. Fine grain is applied at display size. The haze comes from the bay and the soft scatter around existing sources. The shot is silent. [Original EXRs](Linear/) · [Native-resolution stills in pairs](Frames/)

## What survives in motion

The strongest impression of weight comes just after heel contact. The pads are still rolling while the rear leg stays planted, followed by a visible settling of the loaded linkage. The broad reflection traveling across the upper cover and the narrower moving glint on the orange jacket separate the two materials through the swing. The fixed wall pipe, hanging chain and grated drain establish the scale without a camera shake or dust burst. The simpler, uniformly shaped toe blocks remain the clearest visual limitation at this distance. The suspended haze is barely perceptible in the final exposure. The shin’s larger forms and gasket gap read more readily than its fine enamel grain.

I reviewed the sequence at lift, peak swing, heel contact and recovery and decoded both final movies in full. A motion-compensated check against all 131 consecutive ungraded frame pairs also looked for changes in smooth shaded areas. The median pair had a 95th-percentile luminance change of 2 levels on an 8-bit scale, with a maximum of 3. The resumed-render join also measured 2. This check is performed at 960 × 540 and is less sensitive to sub-pixel shimmer on fast-moving fin edges. [Decoded streams and temporal measurements](Validation.json)

## Render cost

| Output | Movie Render Queue time | Measured renderer GPU memory |
| --- | ---: | ---: |
| Hardware Lumen blocking, 960 × 540 | 10.0 seconds | 3,697 MiB peak |
| Vulkan Path Tracer, 1920 × 1080 | 7 minutes 46 seconds, across two runs | 4,174 MiB peak during the resumed portion |

The final used an RTX 4080 SUPER, 32 spatial × 4 temporal samples, nine bounces and reference motion blur. MRQ accumulated the shutter samples before denoising. The installed neural denoiser ran on the CPU and took about 1.40 seconds per invocation. The EXR sequence occupies 819 MiB. The separate grade, two encodes and stills took another 40.2 seconds.

The main render process stopped after frame 112. I resumed at frame 107 and compared its six overlapping frames with the first run. Their mean differences were 0.51 encoded luminance levels or less at half resolution. The final film uses the first run through frame 112 and the resume from frame 113 onward. The MRQ time includes those six repeated frames. A whole-run peak GPU memory figure for the interrupted process is unavailable. [Path Tracer measurements](Path_metrics.json) · [Lumen measurements](Lumen_metrics.json) · [Finishing measurements](Finish.json)

## Open in Unreal

Open the map and then the Level Sequence from the research folder. Play frames 0–131 at 24 fps. For a repeat render, choose the matching MRQ preset in that folder. The blocking preview is included for comparison. [Map](../../../../UnrealProjects/AetherMecha/Content/AetherMecha/Research/EX47E_LoadTransfer/L_LoadTransfer.umap) · [Sequence](../../../../UnrealProjects/AetherMecha/Content/AetherMecha/Research/EX47E_LoadTransfer/LS_LoadTransfer.uasset) · [Lumen preview](Lumen_blocking.mp4)

The scene branches from Variant D at `535aca05` and references its mesh, materials and maintenance set directly. The new map, Sequencer tracks, camera, lights and MRQ settings live under `/Game/AetherMecha/Research/EX47E_LoadTransfer`. [Authoring and finishing source](../../../Research/EX47E_LoadTransfer/)
