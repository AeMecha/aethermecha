# Pressure House 09
### Reflux City · Environment art study · 13 December 2026

[Full cinematic still](Pressure_House_09.png) · [Neutral comparison](Comparison.jpg) · [Intake inspection](Intake.png) · [Railway inspection](Railway.png) · [Editable Blender scene](../../../Research/PressureHouse/PressureHouse.blend)

**Keep the existing city for distant views. Build the few places the camera approaches as working sections.** In the neutral pair, look through the first arch, then follow the stair down to the railway. The change in apparent scale comes from seeing several metres of interior, understanding how a person could get from one level to another and seeing which pieces carry the weight. These relationships survive when the small bolts and scratches disappear at reduced size.

![Pressure House 09 from the elevated line](Pressure_House_09.png)

## The comparison

![Two halls in the same inspection setup](Comparison.jpg)

The left side is the [existing Condenser 04 assembly](Condenser_04.png). I loaded the benchmark warehouse shell, retrofit and wheel by reference, shifted the assembly 7.7 m in depth to register the front and left its scale intact. The right side is a separate [pressure house and rail section](Neutral.png). Both use the same 31 mm camera, framing, manual exposure, focus distance, lights and sampling. Both keep the light emitted by their own materials. The isolated warehouse has no surrounding city or railway. These are two different designs photographed on one inspection stage. The pair tests architectural legibility, not the effect of swapping a single variable. The [earlier wide shot at 17 seconds](../../RefluxCity/NightTransit/UpperLine/Condenser04/After_408_finished.png) shows the original asset in production context.

The old hall already has a strong skyline, projecting housings, window returns, service rails and a readable sign. The roofs and large conduits still carry well in that wide. Close in, the large repeated rectangles, deep unbroken wall areas under the gallery, and pipes with limited variation in their support detail flatten the elevation. The new intake reads as a deep opening because the front guard, blade plane, mounting ring, and lit inner throat overlap. The first window has a silhouette even with the interior lights turned down. Under white light the repair panels and the separate rail structure remain visible.

## What is in the existing library

I imported seven source meshes into Blender and queried the corresponding static meshes in Unreal. The counts below describe the original sources, including the original Upper Condenser shell. The neutral comparison uses the later surface benchmark shell with the retrofit on top.

| Asset | Unreal LOD0 triangles | UV channels | Blender four-vertex islands / total | Area facing principal axes | Best use and visible limitation |
|---|---:|---:|---:|---:|---|
| Cistern Leases | 4,644 | 1 | 1,530 / 1,786 | 84.34% | Stepped tower, terrace galleries, projecting plant bands. The glazing reads across broad skins at street distance. |
| Twin Return | 4,916 | 1 | 1,394 / 1,546 | 85.76% | Good paired shaft silhouette. Long floor stacks rely on material windows, with sparse bridging floors. |
| Upper Condenser | 24,336 | 1 | 8,566 / 9,448 | 85.36% | Strong warehouse massing. Four 8.7 m bays each use a 7.8 m glass box behind separate mullions. The repeat is conspicuous at track level. |
| Penstock Arcade | 7,020 | 1 | 2,718 / 2,948 | 78.59% | Useful precedent for recessed arches with a second lining. Five similar bays terminate against shallow back walls. |
| Return Viaduct | 20,904 | 1 | 6,620 / 8,000 | 42.70% | Follows a real curve over roughly 265 m. A simple deck section and six-sided rail tubes work at distance. Close views need distinct rail profiles, seats and bearings. |
| C04 Retrofit | 63,086 | 2 | 24 / 908 | 71.84% | The strongest existing source of trim, framed glazing and service hardware. 529 islands have 32 vertices. Its original carrier still determines the silhouette. |
| C04 Wheel | 348 | 2 | 0 / 15 | 68.02% | Clean, reusable impeller silhouette. Use behind a deeper assembly and guard. |

Each asset reported one LOD. An island here is a set of vertices connected by edges. The source exporter often emits separate faces. A four-vertex island need not be a window or a defect. Area uses absolute normal alignment above 0.99996 on any principal axis. A well-made wall can score high and a simple bent rail low. These figures flag where to inspect. The visual judgment comes from the construction, camera distance and rendered result. [Blender measurements](../../../Research/PressureHouse/Blender_inventory.json) · [Unreal measurements](../../../Research/PressureHouse/Unreal_inventory.json) · [Hall and arcade source](../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/foundry.py) · [Tower and viaduct source](../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/ward.py)

The Unreal library is organized by shot. I found 18 static mesh packages named SM_* beneath Night Transit/Panorama and 494 beneath OpeningDream, including characters and machinery. The top-level Architecture and Props folders yielded none by that naming convention. Cable galleries, station foundations and the original arcade are useful references. The most portable parts were the [Condenser wheel](../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/Condenser04/Source/SM_C04_Wheel.fbx) and [EX-47E service manifold](../../../Research/EX47E_PhotographicBay/SM_ServiceManifold.fbx). The first is an unchanged Unreal asset, scaled 1.925× in this scene. The second supplied the gauges and hoses for the control stand after removing unrelated floor dressing in a local copy. I found no complete, verified modular industrial building library here.

## How the section works

- **The old hall.** Three 8.8 m bays share masonry piers, built-up spring points and wedge-shaped arch blocks. Steel rings and radial fanlights sit in the openings. Tilted vent panes, different glazing types, interior rails and pipe risers give the eye successive distances. The relationships between steel frame, brick enclosure, metal windows and large plant bays draw from [Battersea Power Station](https://historicengland.org.uk/listing/the-list/list-entry/1357620?section=comments-and-photos).
- **The retrofit.** A flared intake occupies its own structural bay. The hub support crosses the ring, a guard stands proud of the wheel, and a replacement ochre segment interrupts the older finish. Service lines feed the instrument stand and enter housings beneath the fan. The sign has a back box, brackets and cable feeds. [Intake and window detail](Intake.png)
- **The line.** Six 12 m plate-girder spans comprise one continuous section. Rail heads, webs, seats, sleepers, longitudinal stringers and cross members lead down to steelwork, layered bearings and concrete supports. The elevated maintenance gallery steps down to the track walk. A signal and supported cable runs share its edge. Older supports carrying newer steelwork were informed by the documented deck replacement at [Jack Lane](https://historicengland.org.uk/listing/the-list/list-entry/1452193?section=official-list-entry) and the cross-members at [Oaklands Road](https://historicengland.org.uk/listing/the-list/list-entry/1451848?section=comments-and-photos). [Track and access detail](Railway.png)
- **Screen hierarchy.** The original three cyberpunk references informed the dark foreground signal, diagonal track, compact cyan lettering, isolated red and warm bays falling away behind the piers. The Astartes stills were unavailable in the accessible files. The prior [EX-47E photographic study](../EX47E_PhotographicBay/Comparison_094.jpg) supplied the local reference for casting relief, enamel highlights, readable joints and restrained backlight. There is no direct Astartes match claim.
- **Surface history.** Metric UVs carry tileable finishes. A second elevation projection carries a 3072 × 2048 mask for drainage, handling wear and deposits around sills, flange joints, braces and gallery edges. It is a placement mask with intentional overlap. The local copy of the Condenser finish uses distinct coating, exposed metal, turned metal and elastomer responses. The transit glazing is shared read-only. The masonry uses tinted concrete detail and modeled joints. A dedicated close-range brick and mortar scan is still missing. [Mask](../../../Research/PressureHouse/Source/T_PH_Leaks.png) · [Authoring rules](../../../Research/PressureHouse/history.py)

Existing CC0 stock includes ambientCG [Metal027](https://ambientcg.com/a/Metal027), [Metal009](https://ambientcg.com/a/Metal009) and [Rubber002](https://ambientcg.com/a/Rubber002), plus Poly Haven [Rusty Metal 03](https://polyhaven.com/a/rusty_metal_03) and [Concrete Floor Worn 001](https://polyhaven.com/a/concrete_floor_worn_001). The original maps and license records are in the [EX-47E manifest](../../../Research/EX47E_Finishes/Sources.json) and [quarters manifest](../../../Environments/RefluxCity/MaintenanceRoom/JaysQuarters/Surfaces/Sources.json).

## Build or acquire

**Use a hybrid library.** Custom Blender modeling is sufficient for the main form, building section and repeated engineered parts in this view. Procedural modeling alone has not established the desired final quality. This test also relies on authored gauges, existing surface stock, localized wear and multiple manual changes after reviewing renders. It contains no controlled trial against purchased art. The repeating tilt patterns in adjacent arches, similar clean lintels and unworn edges on the line still betray a common template. A third-party kit would be valuable if it supplies more convincing junctions or saves measurable authoring time.

I compared the following listings against the actual gaps. Counts, materials and format availability below are publisher claims. No external models were purchased, downloaded or imported.

| Candidate | Geometric and material evidence | Recommended use and integration risk |
|---|---|---|
| [Free Industrial Pipes Sample](https://www.fab.com/listings/060bde6d-33f7-46b8-9c8a-b209d6036d5e) | 15 meshes, 1,328–8,348 triangles each, 50 base color, ORM and normal textures. Separate gauges and valves. Supplied as UE 5.8 content. | **First trial after approval.** Compare its gauge, valve and elbow with the current stand under the same white light. The seller describes Blender scripting. Editable Blender delivery is advertised for the full kit, so verify export and pivots on the sample. |
| [Industrial Structures Kit](https://www.fab.com/listings/015dec4f-1e85-4056-be97-bf1a9fa6680e) | 117 pieces on a 4 m grid. Base plates, bracing, railings, grated stair modules, tank welds and open flanges. Weathered PBR maps. Blender, FBX, glTF and UE5. | Best candidate for galleries, structure and industrial yards. Model a transition bracket between its grid and the hall's 8.8 m pitch. Inspect weld scale, cutouts and material slots in Path Tracer before relying on it for foreground shots. |
| [Foundry Service Pipe Kit](https://www.fab.com/listings/c88df7a8-bcbb-4e70-8ef0-02b1a385133e) | 40 props, three LODs each, 640–6,144 triangles at LOD0, four 2K PBR atlases. Packed Blender source, FBX, UE 5.8.4. | Good fit for the 5 cm port grid and repeated penetrations in tunnels or pump rooms. The author lists stylized static valves and AI assistance. Check close-up texture density and project sourcing requirements. |
| [KitBash3D Refineries](https://kitbash3d.com/products/refineries) | Collection of 141 models, 47.6 million polygons across the kit, 45 PBR materials, Blender and Unreal support. The [technical notes](https://help.kitbash3d.com/en/articles/6449661-what-are-the-tech-specs-of-your-kits-polycount-pbr-materials-real-time) describe tiled PBR and 2K or 4K choices. | Most useful as a source of process skids, heat rejection equipment and a few distinctive industrial silhouettes. Test the actual source-file delivery on Linux, segmentation and UVs on one assembly. Isolate a component, resurface it and keep Reflux-specific massing. Defer this purchase. |

The sample listing permits commercial renders under its Fab terms. Confirm the selected license, source access and applicable tier for each listing before acquisition. Where the [Fab Standard License](https://www.fab.com/eula) applies, adaptation and commercial use in a finished project are allowed. Keep source files private to authorized project collaborators and exclude standalone redistribution. For KitBash3D, select the [license for the actual team](https://kitbash3d.com/pages/licenses) and observe the [source distribution restrictions](https://help.kitbash3d.com/en/articles/7053973-end-user-license-agreement-restrictions). Keep any future licensed downloads outside the public Git remote. Record the invoice, license version, permitted users and source hash privately.

### Production recommendation

1. **Start with the shot.** Block one service route and one equipment bay in section. Check the height of doors, handrails, treads and access clearances against a human scale guide. Keep the existing buildings for far views. Reserve real openings and interior volumes for the surfaces the camera can see through.
2. **Create interchangeable connections.** Split at a pier, girder splice or equipment port. Place pivots on those interfaces and publish socket locations in metres with Unreal centimetre checks. Package three pane and vent patterns, a repaired bay and an interrupted gallery as alternatives. Reuse the sign family, individual equipment and controllers across locations.
3. **Spend texture effort locally.** Acquire or photograph fired brick, mortar and mineral efflorescence with measured scale. Author threshold wear, field welds and occasional replaced clamps by hand. The elevation mask works in this fixed composition but can repeat across different depths. Use separate masks for the rail and building when reusing either.
4. **Test at two distances before buying.** Frame the same junction in the neutral close-up and a small area of a wide composition. Compare visible improvement, artist time, slot count, peak memory, pivots, normals and persistence under camera motion. Reject a component that takes longer to adapt than to build. Keep pack assets in a separate review project during evaluation.
5. **Optimize only after selection.** This cinema prototype has 1,221,596 imported triangles and 85 material slots across 11 modules, plus the existing 348-triangle impeller. The girder assembly alone has 442,788 triangles. Instance repeated sleepers, bolts and cable hangers, partition by span and author lower-detail versions for distant use. Rear surfaces, gameplay collision, motion, Lumen performance and memory at city scale remain untested.

## Validation and reuse

All five frames were rendered by Unreal Movie Render Queue on Linux Vulkan Path Tracer, RTX 4080 SUPER. All use a 36 × 20.25 mm filmback, f/11 and six bounces. The native PNGs are unaltered. The [cinematic EXR](Pressure_House_09.exr) carries Unreal's production tone curve in linear display values. For scene-linear compositing, rerender with that curve disabled in a separate preset. There is no external finish or fog overlay here. The camera looks obliquely along the line, so the signal separates from the control stand and the gantry leads to the first warm interior. The neutral views disable bloom.

| Output | Resolution | Lens | Spatial × temporal | MRQ time |
|---|---:|---:|---:|---:|
| [Condenser 04](Condenser_04.png) | 2560 × 1440 | 31 mm | 4 × 24 | 5.406 s |
| [Pressure House section](Neutral.png) | 2560 × 1440 | 31 mm | 4 × 24 | 6.376 s |
| [Intake](Intake.png) | 2560 × 1440 | 35 mm | 4 × 24 | 5.893 s |
| [Track](Railway.png) | 2560 × 1440 | 37 mm | 4 × 24 | 5.799 s |
| [Cinematic](Pressure_House_09.png) | 3200 × 1800 | 27.39 mm | 4 × 48 | 10.811 s |

Times exclude application startup and asset compilation. The denoiser ran on CPU. I checked the images, confirmed valid EXR pixel values, verified camera and sampling metadata, and matched the two inspection cameras. Reducing the gallery bevel from 6 mm to 4 mm eliminated collapsed washer faces. Final Blender and Unreal triangle and slot counts agree on all 11 imports. Each module has both UV channels. [Validation and image hashes](Validation.json) · [Blender assembly](../../../Research/PressureHouse/Assembly.json) · [Unreal imports](../../../Research/PressureHouse/Imports.json)

### Reopen

Use the Unreal project on the MECHA drive. All new packages are in `/Game/AetherMecha/Research/PressureHouse`. Open [L_PressureHouse](../../../../UnrealProjects/AetherMecha/Content/AetherMecha/Research/PressureHouse/L_PressureHouse.umap), select `LS_Hero` and use `MRQ_Hero` for frame 0. For the neutral passes use `L_Inspection` with the matching LS and MRQ suffixes Section, Detail or Track. The older assembly is in `L_Archive` with suffix Archive. No existing level, sequence, material, project default or episode render was replaced.

The [authoring folder](../../../Research/PressureHouse/) contains the Blender assembly in metres, FBX exports, mask and scripts. Blender shows material groups in solid colors. The actual PBR shading lives in Unreal. The scene refers to the original project libraries. Keep this repository layout when restoring the checkpoint. To regenerate the study on this workstation, use Blender 5.3 with its FBX tools, the installed Unreal 5.8 build and Python with NumPy, Pillow and OpenEXR. The first two commands rescan the production assets read-only. The remaining commands overwrite this experimental assembly and its renders.

```sh
cd /mnt/MECHA/AetherMecha/Research/PressureHouse
blender -b -t 8 --factory-startup --python-exit-code 1 -P audit.py
bash run.sh inspect_ue.py
blender -b -t 8 --factory-startup --python-exit-code 1 -P fabricate.py
python3 history.py
bash run.sh build.py Archive Section Detail Track Hero
python3 publish.py
```

The research branch is `research/pressure-house` from `f0a7eb9a`. The existing city, EX-47E research and Episode 1 remain at their original paths.
