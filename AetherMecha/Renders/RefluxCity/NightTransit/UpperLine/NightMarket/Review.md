# Into the Abyss · Night Market

[Open the 4K still](Wide.png) · [Compare the views, references and native crops](Comparison.jpg) · [Previous wide](../Undercurrent/Wide.png) · [Previous portrait](../Undercurrent/Portrait.png)

**Frame 408 at 24 fps, 17 seconds on the Upper Line timeline.** The camera stays 53.4° down at 19.5 mm and f/8. The experiment changes the view through the foreground by opening up the right-hand tension assembly in a copy of the level. The near cable tray, left riser, crossing wires and a slender span along the lower edge keep the vantage point inside the works. The geography of the tram and VESPER stays fixed.

## Reading the city

- **On the left**, look for the red inn sign beyond the near riser and the light spilling from the trading level below it. Individual dwellings share space with the public arcade, each with a different amount of its window screened.
- **Between the trains**, a suspended walk passes a lift and a small noodle counter. The sheltered retail levels project farther than the private balconies. Look for silhouettes along the rail. The short spacing between storeys gives a useful human measure to the giant bridge piers.
- **On the right**, the baths, hotel and later additions on the power building step away into the dark. Distinct shafts, offset service runs, canopy brackets, vents and small condensers interrupt the glazing. The gaps between bright interiors still lead down to the blue freight bend.

| Supplied reference | What carries into this still | Where the images differ |
| --- | --- | --- |
| 01 · Monumental structures | Sparse silhouettes interrupt the edges. Smaller windows bring the inhabited elevations into scale. | The steep camera sees much more of the tops of the galleries. |
| 02 · Layered transport | Small pools of blue sit behind the two main lines and the curve below. Red identifies a few commercial and industrial landmarks. | The passenger platforms remain sharper and the warm trades are more distinct here. |
| 03 · Commercial life | VESPER still owns the upper left. Smaller signs and windows give the surrounding buildings their own activity. | The reference pushes glare farther into the surrounding silhouette. The lettering and cable edges are more legible here. |

**Assessment.** The largest improvement over the baseline is on the right. Space that previously read as a close dark girder now contains several separately lit floors at different distances. Small stair landings and the footway make the number of levels easier to judge. At reduced size the signs and broken window patterns sell the neighborhood. The crossing is easier to read at full size. The center remains largely unoccupied so the depth has somewhere to disappear.

The room fronts use varied setbacks, projecting sills, door leaves, offset shades, counter lamps, individual emissive back walls and dark intervals. Nine short-range rectangular lights support the signs and counters, with the same exposure, bloom and atmospheric integration as the previous wide. The panes and light breaks are more important to this view than the microdetail. The room backs are shallow and pedestrians are simplified small silhouettes. The service runs and supports are dressed for this camera only. This still does not establish walkable interiors, continuity around the far side, animation or temporal stability.

## Validation

Unreal Engine 5.8, Vulkan, RTX 4080 SUPER. The Path Tracer accumulated 4 spatial × 32 temporal samples at 3840 × 2160. All 24 checked camera, frame and sampling metadata fields matched the previous wide. Color and depth matched in position, orientation, frame and dimensions. The EXRs contained finite values and the archived color matched the raw file byte for byte.

| MRQ pass | Render time | Peak Vulkan allocation |
| --- | ---: | ---: |
| Scene-linear color | 31.42 s | 7,086 MB |
| World depth | 5.47 s | 7,793 MB |

Times exclude launch and finishing. Both jobs completed successfully. Vulkan reported the same 512-byte image allocation on exit seen in the previous study.

For a repeatable density check, the [validation script](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/NightMarket/checks.py) counts separated highlights measuring 8 to 420 pixels with display luminance above 92/255. The right crop went from 21 to 317 such highlights while median brightness rose from 2 to 3 on an eight-bit scale. At the lower drop the 98th percentile stayed at 78. The measurement includes reflections and lettering, so it cannot estimate resident counts. The lift, signs and individual rooms need to be judged in the comparison.

## What came from the library

Pressure House supplied the industrial structure, metric surface mapping, gallery construction, cast parts and metal finishes. Its existing line girders and intake are extensively modeled. Several residential pieces in the original view use shallow openings and repetitive window treatments. In the inspected level, Cistern Leases has 4,644 triangles at LOD 0, Twin Return 4,916 and Lease Steps 6,032. The issue at this angle is the lack of different setbacks, window depths and shared access visible from above. Triangle count alone cannot diagnose that.

Two outside components made it into the actual Unreal render. [Modular Urban Apartments Facade](https://polyhaven.com/a/modular_urban_apartments_facade) by James Ray Cock supplied three window assemblies and a glazed doorway. The [Exterior Aircon Unit](https://polyhaven.com/a/exterior_aircon_unit) by Monsta3D supplied the small condensers. Both come from Poly Haven under [CC0](https://polyhaven.com/license). No purchases were made. The [source manifest](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/NightMarket/Sources/Sources.json) records the upstream links, publisher MD5 hashes and local SHA-256 hashes for both Blender libraries and the eleven used images. Unused parts of those libraries may reference texture files outside this subset.

The five extracted fittings retain the authors’ original mesh UVs. The new materials use sRGB color, linear packed occlusion, roughness and metallic channels, DirectX tangent normals and separate opacity masks where provided. The glass uses the existing Transit Laminate material to match the city's reflections. The 1K atlases are adequate for this viewing distance. Most of the impression of life comes from the difference between whole rooms and the public spaces in front of them. Individual condenser grilles and frame hardware are well below reading size. Reuse the fittings selectively and reserve higher resolution maps for closer shots.

## Working files

The map and one-frame sequence are `L_Wide` and `LS_Wide` under `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/NightMarket`. All new actors are grouped under Night Market / Tenancies. The prior support assembly is hidden only in this copy. For a clean return to both approved compositions and their render configurations, open the sibling `Undercurrent` folder at `061d31de`.

The [authoring folder](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/NightMarket/) holds the sources and launch scripts. The saved map can be rendered directly. To regenerate the geometry and relink, first run the optional Blender and compose steps on the render workstation.

```sh
blender -b --disable-autoexec -t 8 --python-exit-code 1 --python imports.py
blender -b --disable-autoexec -t 8 --python-exit-code 1 --python build.py
bash run.sh compose.py
```

Use the matching color and world-depth jobs, then run the finish in Python with OpenEXR, NumPy, OpenCV, Pillow and a C++17 compiler with OpenMP. The comparison reads the three supplied PNGs from ~/Pictures/AetherMecha and uses Space Grotesk and DM Mono.

```sh
bash run.sh Wide WideZ
python finish.py Wide
python board.py
python checks.py
```

The original scene-linear EXR and Z in centimeters are [archived together](Linear/). The same Undercurrent compositor integrates localized vapor up to the measured scene depth and applies the existing optical spread and highlight response before the display transform. The engine viewport lacks that finishing pass. Single-surface depth approximates coverage through glass and along fine cables.
