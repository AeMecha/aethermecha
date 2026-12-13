# Night Transit · Reflux City surface benchmark

The [cinematic comparison](Wide_Comparison.png) shows the Upper Line at **00:17.000**, frame 408 at 24 fps. Refined B is on the left. The benchmark is on the right. Each panel contains an ungraded 1920 × 1080 Movie Render Queue image. The three inspection shots use matched camera position, focus, time and lighting across each pair.

| Asset | What limited the original | What reads in the render |
| --- | --- | --- |
| [Atmospheric processing tower](Tower_Comparison.png) | The upper shell had flat face normals and broad panels of nearly constant color. Cyan light traced the facets. | Highlights roll around the curved steel courses. Dark gaskets, overlapping edges and differently aged replacement panels break up the shell at city scale. The fasteners and access hatch read in the close-up. |
| [Condenser 04 warehouse](Warehouse_Comparison.png) | The roof already had standing seams, but the roof bays reflected light almost identically. The pale surrounds drew more attention than the recessed glazing. | The roof catches amber and blue across separate sheets and repairs. Darker window returns set the glazing behind the frame. Flashing at the flues and saddles at the pipes establish how the equipment attaches. |
| [Night local tram](Tram_Comparison.png) | The trim and wheels picked up the cyan lights almost as strongly as the windows. The pale carriage read as one illuminated object. | The cabin and its occupants remain visible through tinted glass. Painted sides, door infills, running gear and narrow exposed metal edges catch different amounts of light. The coach and fitted metalwork retain their original triangle counts. |

## Materials and diagnosis

I inspected the source meshes, normal and UV data, Unreal material graphs and assigned texture maps. The original production iron and concrete sets already contain 2048 × 2048 color, roughness and normal images. Much of the original coating graph used a tint with a narrow brightness range. The original meshes also used flat shading throughout. These two features were especially visible on the tower.

The benchmark uses the existing image sets at different physical scales. Base color and roughness carry separate variation. The new cladding has a second UV channel that locates runoff and cavity shading at panel edges. The finishes distinguish paint, exposed and oxidized steel, slightly damp flashing, rubber, ceramic, concrete, roof sheets and glazing. Maintenance appears in selected repairs and replacement panels. The [Unreal buffer comparison](Buffer_Comparison.jpg) shows base color, roughness, metallic and world normals in the delivery composition.

## Preview and recovery

Open the following Content Browser folder.

`/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/LookDevelopment/SurfaceBenchmark`

Open **L_SurfaceBenchmark** and **LS_SurfaceBenchmark**. In Movie Render Queue use **Review/MRQ_AfterWide** for the delivery view. For an inspection angle, select the corresponding **LS_AfterTower**, **LS_AfterWarehouse** or **LS_AfterTram** sequence and matching preset in **Review**. The Refined B map and sequence are available in the sibling **B_Ethereal_Refined** folder.

Validation covered the ten-frame cinematic sample and the matched close-ups. The comparison matched all 422 static-mesh placements, 69 bound track sections, five master sections, and the audited properties of 93 lighting, fog and post-process actors. Only the components belonging to these three assemblies received new mesh or material assignments. The inspection cameras live in separate review sequences.
