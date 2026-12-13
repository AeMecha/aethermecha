# EX-47E starboard shin

The most visible improvement is the way the armor wraps around the hydraulic assembly. In the original close-up, several flat bands cross the white casting and the orange hose appears to disappear into a plain collar. The replacement carries a continuous highlight around that casting. A threaded-looking retaining stack, dark seal, recessed drives and a slightly different replacement cover give the assembly a readable construction sequence. At full-mech distance the cover and hose termination still read. The grain and smaller scratches mainly earn their cost in inserts. [Bay close-up](Detail_comparison.png) · [Full maintenance bay](Wide_comparison.png)

## Review the evidence

| Comparison | What to inspect |
| --- | --- |
| [White-light finishes](Finish_comparison.png) | Painted steel, dark elastomer and bright metal under the same neutral lights, with the original and revised materials on their respective meshes. |
| [Neutral clay](Neutral_comparison.png) | The reflection band across the broad cowl, the sharp outer brow, and the actual thickness of the lid and fittings. Both meshes use the same gray material. |
| [Wireframes](Wire_comparison.png) · [Blender solid and clay views](Blender_inspection.png) | The extra control edges follow the arcs and bore. The long, flat armor faces retain their planar shape. |
| [Texture and material sheet](Materials.png) · [UV layouts](UV_comparison.png) | Four authored maps, native-resolution render crops and the change from projected detail coordinates to a unique atlas. |
| [Original close-up EXR](OriginalDetail.exr) · [Refined close-up EXR](RefinedDetail.exr) | Ungraded files for viewing the painted and bare-metal response at display exposure of your choice. |

## Geometry and fit

The subject is the production module named `ShinStarboard`, the shin on the viewer’s left in the bay frame. Inspection found an existing bevel and weighted normals, a closed cage, 224 manifold edges with inconsistent winding, and a ten-sided bearing aperture. The folded outer guard and hard knee brow are intentional. The flat bands around the round cowl and polygonal inner bearing are the defects addressed here. [Source measurements](Original_geometry.json)

The revised cowl uses more samples around its circumference. The bearing retains ten outer forging faces around a 60-sample machined bore. Blind hex recesses have a floor, a chamfer at the opening and a washer at the seat. The access cover follows the casting, has an 8 mm wall and sits on a separate gasket. The hoses enter fittings aligned with their centerlines. Small controlled bevels and weighted normals finish the machined edges. The editable cage and separate high-resolution stamping die are in the Blender file’s **Editable source** collection. [Editable Blender assembly](../../../Research/EX47E_Shin/Starboard_Shin.blend) · [Production FBX](../../../Research/EX47E_Shin/SM_EX47E_ShinService.fbx)

| Geometry check | Production | Refined |
| --- | ---: | ---: |
| Evaluated triangles | 106,432 | 143,828 |
| Edges with inconsistent winding | 224 | 0 |
| Open edges | 0 | 0 |
| Nonmanifold edges | 0 | 0 |

The original pivot and mounting locations carry over. The largest change at any of the six outer bounds is 0.18 mm. I checked the added cover against the original foot and thigh at every one of the 337 recorded articulation frames, with zero intersecting frames. That test covers the added panel’s moving clearance. Seated fittings, seal compression and other internal mechanical contacts were assessed visually. [Refined measurements](Refined_geometry.json) · [Articulation results](Fit.json)

## UVs, baking and finishes

The original detail UV extends outside the first tile and reuses regions. The replacement has a unique 4096 × 4096 bake atlas. A raster check found 9,222,526 covered pixel centers, 54.97% occupancy and zero overlapping occupied pixels. The removable cover receives a median of 2,616 pixels per metre. Smaller hidden parts receive less area. World-scale sampling keeps the grain size consistent as island density changes. Opaque slots use the atlas for tangent-space shading. The amber elements, coolant and transparent hose sleeve retain their original material assignments and detail coordinates. [Bake measurements](Bake.json)

The high-resolution die supplied the shallow stamped ribs and coined border at 369,411 lid texels. The DirectX tangent normal combines that projection with fine relief. The packed ORM holds ray-baked contact occlusion, roughness and metallic. A second packed map holds proximity to convex edges, paint loss and sheltered residue. The contact bake used 24 hemisphere rays per texel over 8 cm. The four final maps are also packed into the Blender file. [Texture sources for this assembly](../../../Research/EX47E_Shin/Textures/)

The enamel, replacement panel, steel, chrome ram, fittings, graphite, rubber and gasket have separate finish settings. Broad reflectance variation, fine grain, interrupted abrasion and grime at protected interfaces draw on the project's existing Poly Haven iron scan and geometry-derived masks. The enamel and elastomers are authored approximations. The most useful missing references are scale-calibrated orange-peel enamel, honed hydraulic rod stock under grazing light, and the molded grain of an actual hose or EPDM seal. Those references would be especially valuable for a closer macro shot. [Existing scan and license manifest](../../../Environments/RefluxCity/MaintenanceRoom/JaysQuarters/Surfaces/Sources.json)

## Render controls and playback

All comparison pairs use Unreal’s native Vulkan Path Tracer at 1920 × 1080, 256 spatial samples and nine bounces. Each pair shares its camera, focus distance, exposure and display transform. The cinematic close-up uses 43 mm at f/8. The full view uses the original 35.5 mm bay camera at f/4.5. The isolated white-light material and clay inspections use 38 mm at f/8. The two cinematic maps matched on all nine checked lights and fog entries. The clay and finish maps are separate inspection rigs. [Camera metadata](Cameras.json)

Open `/Game/AetherMecha/Research/EX47E_Shin/L_Refined` and `LS_RefinedDetail` for the close-up, or `LS_RefinedWide` for the full bay. Original, neutral and white-light finish maps and Movie Render Queue presets are in the same folder. To reproduce all eight stills, run the following in the benchmark authoring directory.

```bash
cd /mnt/MECHA/AetherMecha/Research/EX47E_Shin
python3 render.py
```

This benchmark validates a close-up asset and its fit in the existing assembly. The extra 37,396 triangles are most defensible for this camera distance. Long-range LOD cost, in-motion texture stability and an extreme macro of the hose remain outside the measured result.
