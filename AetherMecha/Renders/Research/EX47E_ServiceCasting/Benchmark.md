# EX-47E starboard shin · service casting study

**D gives the clearest improvement at the joints.** In the bay, follow the reflection around the upper cover. It runs up a drafted shoulder, turns over the crown and breaks at two recessed bolt seats. Below it, the cooler now lets you see through eleven tapered fins. In the original C render the equivalent cues were a flat cover, two dark fasteners and six heavy slats. These construction changes carry farther in the frame than the enamel grain. [Matched bay frames](Bay_full.png) · [Native-pixel bay comparison](Bay_comparison.png)

## Matched results

| View | What to inspect | Images |
| --- | --- | --- |
| Bay, 43 mm | The gasket between the two cover flanges, the light across the enamel and the cooler profile | [C / D crop](Bay_comparison.png) · [C EXR](../EX47E_Finishes/C_Bay.exr) · [D EXR](Bay.exr) |
| Neutral, 38 mm | The fit of the two seats and accessible plug, clean armor flats, and the return line beside the metal gland | [C / D crop](Neutral_comparison.png) · [C EXR](../EX47E_Finishes/C_Neutral.exr) · [D EXR](Neutral.exr) |
| Grazing, 70 mm | The previously striped guard, the crown shoulder and the stamped lower service panel | [C / D crop](Grazing_comparison.png) · [C EXR](../EX47E_Finishes/C_Grazing.exr) · [D EXR](Grazing.exr) |
| Dedicated macro, 54 mm | The curved reflection, protective lacquer crossing the bolt joint, polished seat, exposed hose jacket and stacked fins | [Display still](Macro.png) · [Linear EXR](Macro.exr) |

D starts with C’s material families, tiled finishes, stamped lower panel and orange fluid system. Intact areas of the guard recover the quiet surface of B. The three comparisons use C’s actual reference frames and cloned research levels. The camera, exposure, light transforms and intensities, other meshes and their material assignments matched in each pair. All four final frames use Unreal Vulkan Path Tracer, 1920 × 1080, 256 spatial samples, nine bounces and f/8. The PNGs share the same display transform. Only the independent macro uses a closer lens position, a lower camera-side fill, a narrow cool source and a warm edge light. [Scene fingerprints](Matched_scenes.json) · [EXR metadata and measured render times](Render.json)

## What caused the black stripes

The old baker measured the distance to convex mesh edges in 3D across the assembly. On the guard, the mask marked repeated construction edges as worn metal. The same calculated wear had already darkened the baked base color. Three extra Path Tracer renders isolate the inputs on the original C mesh. The color-only render retains a faint striped pattern. The original occlusion/roughness/metallic atlas alone produces a nearly clean flank. Restoring the curvature/wear mask brings back the hard metal bands, even with a constant base color. The clean control shares C’s UVs and normal map. [Six-panel diagnostic](Stripe_diagnosis.png)

D discards the blanket edge rule. Small service marks are placed around accessible fasteners and the lid’s tool contact, with a narrow trace down from one screw. The 4K atlas retains the original contact occlusion and the projected relief of the lower stamped lid. Roughly 0.03% of the painted texels in that atlas pass the authored service-mark threshold. The new cover has a separate 2K set, including a tool number in relief and a slight dishing of the surface near the seats. [Surface accounting](Surface.json) · [Authoring source](../../../Research/EX47E_ServiceCasting/surface.py)

## Reference observations and their use

| Reference studied | Visible cue | Use on the shin |
| --- | --- | --- |
| CAT 785B suspension overhaul | A concentrated reflection follows the turned shaft. The annular flange and body around it scatter the same light more broadly. | Machined seats are separate surfaces inside a painted boss. Socket interiors and the compression gasket stay darker. [Winnellie Hydraulics](https://winnelliehydraulics.com.au/project/cat-785b-suspension-overhaul/) |
| ZX135US-5N boom-cylinder inspection | The inspection photographs localize leakage around a seal. The surrounding barrel retains much of its paint. | One short, directional service stain. Neighboring flats remain clean. [Finning inspection, page 12](https://www.finning.com/content/dam/finning/Shared/products/used/inspection-reports/ZX135US-5N-HCMDAF60C00100107-INSPECTION.pdf#page=12) |
| ABB IRB 6640 foundry robot | Large painted links carry broad, continuous highlights. Distinct bosses, fasteners and hose connections establish the scale of the assembly. | The cover has a shallow crown and drafted shoulder. The reflective changes across the shoulder are modeled, with sub-millimeter draw variation beneath the coat. [Robot photographs](https://www.fiss-machines.si/product/abb-irb-6640-livarski-robot-hr1830-rabljen) |
| Schaeffler CORADIA/LIREX axlebox | The cutaway and housing image show how a cover, bearing and housing locate against one another. | The rear flange, compressed joint, removable front cover, counterbores and seats have independently defined profiles. [Schaeffler, page 2](https://www.schaeffler.com/remotemedien/media/_shared_media/08_media_library/01_publications/schaeffler_2/publication/downloads_18/wl_07547_de_en.pdf#page=2) |

The reference photographs were used for observation. The enamel grain, brushed steel, elastomer and sleeve relief reuse the project's licensed finish maps. The service marks, surface-form maps and hardware are original to this study. [Texture sources and licenses](../EX47E_Finishes/Benchmark.md)

## Construction, fit and limits

The old upper cover, its two fasteners and the six outer cooler slats were replaced. The new cover includes a rear retaining flange, compressed seal, two blind hex sockets with faced seats, and an offset flush grease plug. Two tiny dabs of inspection lacquer span the last torqued fastener and its fixed seat. The eleven cooler leaves taper from thicker roots to thinner tips. The steel fittings, dark rubber seal, orange jacket and inner fluid remain separate. The sleeve’s outer highlight is slightly broader. [Part inventory](Construction.json)

Unreal reports the same local bounding box as the earlier refined shin. Added parts were tested against the production foot and thigh through all 337 recorded poses. There were zero intersecting frames. The nearest sampled distances were 298 mm to the foot and 183 mm to the thigh in the neighbor’s reference coordinates. Those distances are sampled estimates. The overlap test used every triangle on the new parts. This is a clearance check for the recorded motion. [Fit results](Fit.json)

The grazing frame is the strongest evidence that the wear defect is gone. The outer folded guard still has broad planar facets, and the symmetric coolant bends and printed hose remain stylized at macro distance. The roughness and coating depth are artistic estimates from photographs. These stills demonstrate better construction and material separation. Perceived weight in motion remains untested.

## Open and reproduce

Open `/Game/AetherMecha/Research/EX47E_ServiceCasting/L_Macro` with `LS_Macro` and `MRQ_Macro`. The three matched maps use the same naming pattern with `Bay`, `Neutral` and `Grazing`. The Unreal mesh has its finishes assigned directly for reuse. The editable Blender source contains the individual cover, hardware and cooler parts with packed preview textures. The Unreal material instances carry the final multi-layer shading. [Blender assembly](../../../Research/EX47E_ServiceCasting/EX47E_ServiceCasting.blend) · [Unreal authoring script](../../../Research/EX47E_ServiceCasting/build.py)

The source sequence is `surface.py`, Blender `casting.py`, `bind_source.py` and `validate_fit.py`, Unreal `diagnose.py` and `build.py`, then `render.py` and `publish.py`. Earlier A/B/C frames, materials and levels remain at the previous checkpoint.
