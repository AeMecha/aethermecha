# EX-47E starboard shin · industrial finishes

**C is the strongest treatment for the maintenance-bay close-up.** Start with the return line at the left of the frame. In A, a narrow white reflection runs down a smooth orange tube. In C, that reflection sits on a reinforced jacket, breaks slightly across its weave, and ends against a smooth metal collar. In the same exposure, the black seal catches a broader, dimmer highlight. These adjoining surfaces do more to establish scale than the scratches on the armor. [Bay comparison at native pixel size](Bay_detail.png)

The off-white cowl shows a smaller gain. The raised lip of the service panel carries a second highlight in the grazing view. The broad front panel remains quiet in the neutral shot. C recovers the panel marking, worn edges, and sheltered deposits that disappear in the clean B treatment. On the rear-facing guard, a few wear marks still read as stripes at this angle. This experiment improves the separation of the finishes in a close-up. It provides weaker evidence for a pronounced change to the perceived weight of the entire machine. [Grazing comparison](Grazing_detail.png) · [White-light comparison](Neutral_detail.png)

## Matched Path Tracer renders

| View | Comparison | Unmodified linear EXRs |
| --- | --- | --- |
| Maintenance bay, original 43 mm inspection camera | [Full frames](Bay_full.png) · [1:1 crop](Bay_detail.png) | [A](A_Bay.exr) · [B](B_Bay.exr) · [C](C_Bay.exr) |
| Neutral inspection, original 38 mm camera | [Full frames](Neutral_full.png) · [1:1 crop](Neutral_detail.png) | [A](A_Neutral.exr) · [B](B_Neutral.exr) · [C](C_Neutral.exr) |
| Grazing reflection, 70 mm inspection camera on the same neutral rig | [Full frames](Grazing_full.png) · [1:1 crop](Grazing_detail.png) | [A](A_Grazing.exr) · [B](B_Grazing.exr) · [C](C_Grazing.exr) |

**A** uses the checkpointed material assignments. **B** uses clean authored finishes, the common stamped-relief normal, and the reinforced hose jacket. **C** adds the original unique 4K finish, wear, and occlusion. Both B and C share the jacket, fitting design, and moving coolant material. This makes the B/C comparison on the armor independent of changes to the hose.

All nine stills use Unreal 5.8.4 Vulkan Path Tracer, 1920 × 1080, 256 spatial samples, nine bounces and f/8. All PNGs use the same display transform. The third camera is the only new observation point and has its own A control. Geometry, actor transforms, camera settings, lights and non-shin material assignments matched within each triplet. The mean absolute linear-RGB difference between the newly rendered A and the preceding benchmark was below 0.00000004 in both inherited views. Shader compilation and EXR validation passed for the published renders. These are still-frame tests. [Scene fingerprints](Matched_scenes.json) · [Camera metadata and per-frame MRQ durations](Camera_and_render.json)

## Material construction and scale

| Surface | Construction | Detail repeat on this module |
| --- | --- | --- |
| Cowl and service lid | Off-white dielectric enamel, a separate binder reflection, powder-coat relief, two roughness bands, and a distinct rolled-steel substrate. Where the existing curvature and wear masks expose steel, the coat thins and metallic response rises. | 19 cm cowl, 16 cm lid, 12 cm substrate |
| Bearing and dark housing | Iron relief at lower contrast. Broad satin reflections distinguish the casting from smooth axial fittings. The first test used stronger variation that looked mottled under white light. | 16–17 cm |
| Steel and fittings | Directional brushed relief, separate roughness and anisotropy for exposed hardware. The finished steel slot uses brushed steel, including fabricated components that share that slot. | 11–15 cm |
| Rubber seals | Dielectric, low reflectance, softer relief and a wider highlight. The published 75 cm rubber tile was reduced to gasket scale as an artistic proxy for molded elastomer. | 6–7.5 cm |
| Orange tube | Existing fluid core beneath an amber translucent sleeve, with crossing reinforcement and a subdued return legend. The ribs, fittings and clamps retain their own material assignments. | 14 cm axial polymer repeat, about 31 cm between print repeats |

The opaque shaders project the tiles in the component’s local reference coordinates, measured in centimeters. Projection weights follow the local surface normal. The shader transforms projected relief slopes into tangent space and combines them with the baked normal using reoriented normal mapping. The unique masks follow the existing atlas UVs. The hose uses its original longitudinal and circumferential UVs. The material coordinates therefore travel with the leg. Normal maps use DirectX orientation and Unreal normal-map compression. Packed roughness, luminance variation, and broad roughness are linear data. The new tiles use mipmaps, zero LOD bias and standard streaming. Color from the unique atlas retains its original sRGB interpretation. [Enamel graph overview](Graph_enamel.png) · [Coat and substrate outputs](Graph_interfaces.png) · [Sleeve graph](Graph_sleeve.png)

[Native 2K texture crops by finish](Texture_tiles.png) · [Co-registered 4K atlas crops and shading comparisons](Texture_layers.png)

## Assets and provenance

| Source | Use | License |
| --- | --- | --- |
| [ambientCG Metal027](https://ambientcg.com/a/Metal027) | Powder-coating grain, roughness and enamel relief | [CC0](https://docs.ambientcg.com/license/) |
| [ambientCG Metal009](https://ambientcg.com/a/Metal009) | Directional brushed steel | [CC0](https://docs.ambientcg.com/license/) |
| [ambientCG Rubber002](https://ambientcg.com/a/Rubber002) | Rubber seals and gasket relief | [CC0](https://docs.ambientcg.com/license/) |
| [ambientCG Plastic012A](https://ambientcg.com/a/Plastic012A) | Molded sleeve surface | [CC0](https://docs.ambientcg.com/license/) |
| [Poly Haven rusty_metal_03](https://polyhaven.com/a/rusty_metal_03) | Existing project iron maps, reused for casting detail with a controlled neutral tint | [CC0](https://polyhaven.com/license) |

ambientCG identifies the four downloaded sets as procedurally authored PBR. The project library supplied the existing iron maps and the unique 4K atlas. The return legend and crossing reinforcement were authored for this experiment. No calibrated physical sample of the exact enamel, EPDM seal or reinforced transparent hose was available. The scale and roughness ranges are art-directed approximations. Published source identifiers, archive hashes and per-map hashes are in the [acquisition manifest](../../../Research/EX47E_Finishes/Sources.json).

## Open in Unreal

Open `/Game/AetherMecha/Research/EX47E_Finishes/L_C_Bay` and its `LS_C_Bay` sequence. Each map has a matching `LS_` sequence and `MRQ_` preset. Substitute A or B for the other treatments, or Neutral or Grazing for the other inspection views. The three reusable masters are `M_StovedEnamel`, `M_IndustrialFinish` and `M_ReinforcedSleeve`. The two series of nine instances are prefixed `MI_B_` and `MI_C_`. Their shared translucent jacket is `MI_HoseJacket`. All treatment assignments live on the benchmark map actors. [Authoring source](../../../Research/EX47E_Finishes/build.py)
