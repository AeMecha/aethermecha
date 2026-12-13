# Condenser 04 · Upper Line

**Keep the Lumen take for this shot.** The adjacent bands of cyan and amber glazing, curved duct and ladder survive at tram distance. The dark roof between them and the gallery keeps the tram separate. The most useful visual change is the readable route from the gallery to the rooftop air return. The new fasteners and bearing stains only become clear in the inspection views.

[Finished preview](Condenser_04.mp4) · [Original engine output](Condenser_04_Ungraded.mp4) · [Before and after at 17 seconds](Matched_17s.png) · [Enlarged warehouse crop](Warehouse_at_17s.png)

## What changed

The [elevation comparison](Elevation_pair.png) places the previous warehouse inspection render alongside the new pass at frame 408. In the [gallery](Gallery_Inspection.png), the glazing follows the existing steel divisions. Interior casings interrupt the light behind the windows. The louvres have side supports. The overhead cables terminate at the service cabinet, and the plate on the handrail identifies the works.

The [rooftop inspection](Extraction_Drive.png) shows the scroll, moving wheel, stationary guard, motor bed, shaft covers, isolation pads, discharge elbow, clamps and access landing. The original main roof, twin drums, machinery underneath the gallery, tram, city and background remain. The new static assembly has 63,086 imported triangles. The impeller is independent, driven in Sequencer at 4.35 degrees per frame. Its deliberately slow rotation avoids reversing the fourteen-blade pattern between adjacent frames at 24 fps. This is a visual model for the established camera.

The folded roof and divided glazing take cues from [Rock Valley Works](https://historicengland.org.uk/listing/heritage-gateway/results/record/76c9bc61-08e9-4341-9959-143093ac5149/MNT29190). The mounting, cover and flanged connection logic draws on the [Twin City Fan industrial catalogue, page 7](https://www.tcf.com/wp-content/uploads/2018/06/HAF-High-Efficiency-Industrial-Airfoil-Fans-Catalog-1150.pdf#page=7). The supplied city references informed the separation of warm occupied space from cyan transit infrastructure. The original Astartes stills were unavailable on disk. The [teaser](https://www.warhammer-community.com/en-gb/articles/8ovvyar9/astartes-ii-teaser-trailer-watch-it-right-now/) served as a lighting reference for small, directional reflections on dark machinery.

## Techniques carried forward

| Preserved research | What applies here |
| --- | --- |
| [Maintenance bay](../../../../Research/MechBay/Benchmark.md) and [shin](../../../../Research/EX47E_Shin/Benchmark.md) | Match the production lens and shot time, then use separate inspection cameras to diagnose construction and shading. |
| [Industrial finishes](../../../../Research/EX47E_Finishes/Benchmark.md) · [texture sources, hashes and CC0 records](../../../../../Research/EX47E_Finishes/Sources.json) | Reuse Metal027 enamel, Metal009 stock, Rubber002 seals and rusty_metal_03 relief. Use surface data independently of the original palette. |
| [Variant D service casting](../../../../Research/EX47E_ServiceCasting/Benchmark.md) · 535aca05 | Give the belt cover a perimeter, shaft seats and support. Place runoff and abrasion at joints, gutters and bearing caps. Keep most of the enamel intact. |
| [Load transfer](../../../../Research/EX47E_LoadTransfer/Benchmark.md) · e8cc836f | Give the moving wheel its own origin and track. Check motion against a stationary guard. |
| [Photographic bay](../../../../Research/EX47E_PhotographicBay/Benchmark.md) · 59cb4282 | Use a hooded cool return at the blower and one warm bench return behind the glazing. Let occlusion and grazing light expose relief. Preserve the raw linear plates separately. |

M_WorksFinish combines metric surface maps on UV0 and a 2048² elevation mask on UV1. The mask stores runoff, substrate exposure and residue in R, G and B. It projects through the facade, so parts sharing the same elevation can share streaks. It is specific to this assembly. UV0 stays attached to each part. A reoriented normal blend combines broader iron relief with each finish's micro normal. The roughness and metal response differ across cast, galvanized, coated, elastomer and exposed metal surfaces. The tile widths are art-directed. The existing translucent laminate sits ahead of the workroom lights.

## Render decision

Both Lumen comparison panels are fresh 1920 × 1080 MRQ outputs, 24 fps, frame 408, 32 mm, f/11, one spatial and six temporal samples. All 26 checked EXR metadata fields match. The main preview runs 15.000 to 18.500 seconds, frames 360–443. It carries the same interval of UpperLine.wav at unity gain, encoded to AAC. The two encoded audio tracks correlate at 0.9995 with the source at zero offset.

| Job | MRQ time | Peak Vulkan device heap |
| --- | ---: | ---: |
| Lumen preview, 84 frames | 24.32 s | 7,107 MB |
| Lumen linear pass, 84 frames | 23.38 s | 7,107 MB |
| Path Tracer, 12 frames | 43.36 s | 8,495 MB |

Timings exclude process startup and finishing. Heap figures are Unreal's logged allocation peaks. On the RTX 4080 SUPER, heavy spatial batching exhausted the Vulkan budget even after restart. Two spatial × 24 temporal samples, reference motion blur and six bounces completed the full HD diagnostic. All overrides are local to this job. [Renderer comparison](Renderers.png) · [Path Tracer motion, 0.5 seconds, silent](Path_sample.mp4)

In the traced frames, the rail catches a strong amber streak and the screen edges spill more intensely onto the tower. The haze separates the central buildings differently, and small highlights shift between frames. The mean absolute adjacent-frame RGB difference over the same window and roof area was 4.30 levels for Path Tracer and 1.56 for Lumen on an 8-bit scale. Camera drift and the shutter sampling also contribute. This measures change in the delivered region, not pure noise. Lumen holds the mullions more steadily in this test. No longer traced take was rendered.

The moving tram and changing VESPER portrait are visible in both samples. Rectified portrait motion best matched the intended 16 fps image source at zero offset in both checks. [Lumen screen samples](Preview_VESPER.png) · [Traced screen samples](Path_VESPER.png) · [Camera, sample, audio and motion data](Validation.json) · [Scene comparison](Sequence_audit.json)

## Finishing and reuse

[Engine still](After_408_ungraded.png) · [Finished still](After_408_finished.png) · [Finish comparison](Finish_pair.png) · [Original linear still](Before_408_linear.exr) · [New linear still](After_408_linear.exr)

The ungraded preview includes the established UE display treatment. [Linear](Linear/) holds all 84 pre-tone-curve EXRs. [UE_Display](UE_Display/) holds corresponding UE display-linear EXRs. The [finishing script](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/Condenser04/publish.py) uses the scene-linear plate for highlight diffusion and bounded local separation. It adds the difference between two fixed shoulder responses to the native display plate through a feathered projection of the warehouse. This leaves the surrounding city on its approved transform. The projection is a soft region, not a pixel-accurate object matte. Keep both passes when regrading. In the authoring directory, Python with numpy, OpenEXR, OpenCV and Pillow plus FFmpeg with zscale can regenerate the finished clip with `python -c 'import publish; publish.regrade()'`.

## Opening the candidate

Open `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Condenser04/L_Condenser04` and play `LS_Condenser04`. Use frame 408 for the match. LS_Elevation, LS_Gallery and LS_Drive are separate inspection sequences. Their camera overrides stay out of the reveal.

The [authoring directory](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/Condenser04/) includes the Blender generator, FBXs, mask authoring, Unreal build, presets and verification. For a clean rebuild from that directory, run the generator in a fresh background Blender process, then generate the maps, rebuild the isolated assets and render serially.

```bash
blender -b -P fabricate.py
python maintenance_masks.py
bash run.sh build.py presets.py audit.py Before BeforeLinear Wide WideLinear Elevation Gallery Drive Path Preview PreviewLinear
python publish.py
python verify.py
```

The optional matched elevation plate uses the earlier SurfaceBenchmark/AfterWarehouse render if present in Saved. The original production map and sequence remain at `Panorama/LookDevelopment/SurfaceBenchmark`. Use them directly to return to the prior look. No production master was redirected. The audit matched 422 original mesh actor records, 91 light transforms and selected properties, 69 bound sections and five master sections. Only the two new meshes, two local light returns and the impeller animation are added. The conversation, remaining episode and global configuration are unchanged.
