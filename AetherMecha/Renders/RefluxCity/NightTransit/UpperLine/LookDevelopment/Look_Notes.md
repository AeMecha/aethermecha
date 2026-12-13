# Reflux City • Upper Line look review

Exterior shot time **00:17.000** · frame **408** · 24 fps · 1920 × 1080. The baseline is the approved production still. The other three pictures are direct Movie Render Queue outputs. The comparison places all four frames at native resolution with labels outside the picture.

| Look | What to look at |
| --- | --- |
| A · Luminous Industrial | Amber rakes across the condenser roof and the cylindrical pressure shell. Reflected bands pick out the rail and coach roof. This treatment makes the machinery easiest to read. |
| B · Ethereal Cyberpunk | A subdued warehouse and fewer bright windows leave room for the cyan VESPER carrier and the blue space behind it. Silhouettes overlap across the lower track. This is the quietest, most ominous treatment. |
| C · Cinematic Hybrid | The sign reads first. A patch of warm light on the roof leads the eye down to the train. Blue light in the deeper canyon gives the two lit structures a common setting. This is the suggested direction for Night Transit. |

## What the production frame showed

The diagnostic sheet contains the installed renderer’s base color, roughness, metallic, world normal, scene depth, lighting only, detail lighting, Lumen scene, Lumen surface cache and Lumen reflection views. A beauty frame and the standalone ambient occlusion buffer are included for orientation. Diagnostics were taken at the same sequence frame at 960 × 540 with one temporal sample. They are inspection views, not presentation renders.

- **Surface finish.** The roughness and world-normal passes show long planar runs across the facades alongside distinctly textured rusted sections. Lighting Only picks out pipework and trusswork that nearly disappears in the approved beauty. The existing office glazing has a metallic value of 0.42. The review glazing uses a tinted dielectric base, retains the patterned lit rooms and gives the surrounding steel a separate metal response.
- **Depth and exposure.** The depth pass shows distinct near decks, central works and far towers. The approved beauty compresses those layers through height fog plus a second, after-tonemap extinction pass. The histogram was already pinned at EV100 0. The tests retain the −1.08 compensation, keep highlight and shadow local-exposure contrast neutral and change the light distribution and shoulder/toe. There is no exposure ride between the stills.
- **Indirect light and reflections.** The production preset uses software Lumen GI and reflections, global distance-field tracing, screen traces, and full-resolution reflection sampling. The GI scene and reflection views resolve the station much better than the distant occupied facades. Surface Cache shows pink missing coverage along the high crossing and yellow culled surfaces on the left tower. These are real coverage limits. The variants extend the scene distance to 540 m and max trace to 520 m, retain the existing animated sign spill, and add area lights where an off-screen emitter needs to leave a stable highlight. The leased facade lights remain their original animated or patterned sources. [Epic’s Lumen visualization guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/lumen-technical-details-in-unreal-engine)
- **Shadows.** The project enables Virtual Shadow Maps, but the final production MRQ preset switches them off. The tests enable them per preset, add short contact shadows on the supplemental area lights and raise the per-pixel one-pass light limit after a render warning. The standalone AO buffer was white. It cannot be used to infer that software Lumen has no contact occlusion.
- **Atmosphere and optics.** The project already renders volumetric fog at a four-pixel grid with 128 depth slices. The variants thin the global fog, place radial volumes by the carrier and in two deeper canyons, and shape the remaining depth-clipped air by world position. A and C use standard bloom. B uses the engine convolution kernel on Vulkan SM6. Highlights on VESPER receive more gain than the face midtones. The stock video texture, screen UVs and Sequencer clock are shared. [Epic’s bloom guide](https://dev.epicgames.com/documentation/en-us/unreal-engine/bloom-in-unreal-engine)
- **Material scope.** The same source meshes receive shot-level component overrides. Six surface finishes use existing concrete and iron roughness and normal textures. Rough concrete, dielectric enamel, brushed nickel, weathered cladding, a locally damp roof and polymer each have distinct responses. Tinted glazing is treated separately. No global specular boost was used.

In the delivered SDR stills, the fifth and 99.5th luma percentiles are 19 and 155 for the baseline, 4 and 221 for A, 4 and 208 for B, and 4 and 216 for C on a 0–255 scale. The wider separation comes from the treatment at the same exposure.

## Reproduce a still

In the Content Browser, open one of the following folders under `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/LookDevelopment`.

| Folder | Map | Sequence | MRQ preset |
| --- | --- | --- | --- |
| `A_Industrial` | `L_Review` | `LS_Review` | `MRQ_Review` |
| `B_Ethereal` | `L_Review` | `LS_Review` | `MRQ_Review` |
| `C_Hybrid` | `L_Review` | `LS_Review` | `MRQ_Review` |

Use all three assets from the same folder in the render job. The preset renders frames 399–408 to `Saved/MovieRenders/UpperLineLooks/<folder>`. Review **000408.png**. The preceding frames establish camera, fog, reflection and media history. Beauty renders use six temporal samples and one spatial sample, 24 engine warm-up frames and 12 render warm-up frames. The working environment was UE 5.8.4, Linux Vulkan SM6, RTX 4080 SUPER.

Each study resolved all 64 top-level Sequencer bindings. The 69 bound track sections, five master sections and 422 static mesh actor/asset pairs matched the production shot in the comparison audit. Vulkan completed the stills with the intended materials. It did report a non-Nanite shadow-page marking queue overflow, a performance warning on these large meshes. These are single-frame artistic tests. A moving-shot approval would require a separate review for shadow and reflection stability.
