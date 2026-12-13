# Night Transit • Ethereal Cyberpunk

Variant B is the working visual baseline for Reflux City. This independent treatment covers the Upper Line exterior at **00:17.000**, frame **408** at 24 fps. Open [the comparison](Ethereal_Comparison.png) at 100% to inspect the original on the left and the refinement on the right. Each panel contains the full native 1920 × 1080 render. [Refined frame](Ethereal_Refined.png) · [Original frame](../B_Ethereal_Cyberpunk.png)

## Visual review

Under the passing tram, cyan light picks out a second row of supports and occupied windows behind the dark crossing. A deeper blue separates the silhouettes above the RELAY sign. The existing steel vessels catch narrow highlights on their rolled edges. The nearest vessel keeps a dark face. The roof lamps, the crimson pressure display and the warm rooms still give the eye points of orientation.

VESPER remains the principal light in the frame. World-space scattering around its carrier extends beyond the face of the sign. Convolution bloom and a small horizontal diffusion restricted to bright display pixels soften the brightest sources. The portrait, letters and black margins are legible at delivery resolution. The exposure is fixed at the Variant B setting. The fine grain is weighted toward midtones.

## Unreal review and rollback

In the Content Browser, open `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/LookDevelopment/B_Ethereal_Refined`. Use `L_Refined`, `LS_Refined` and `MRQ_Refined` together. The preset writes frames 399–408 with six temporal samples per frame. Use `B_Ethereal/L_Review`, `LS_Review` and `MRQ_Review` to return to the original study. The production movie and the three comparison variants retain their own assets.

The A/B audit matched 422 static meshes and their transforms, 69 bound track sections, and five master sections including the camera cuts, looping media and audio. The PNG comparison preserves the RGB pixels of each source. Scope of motion verification was the ten-frame sample. Unreal reported its existing virtual shadow map performance warning for large non-Nanite meshes during warm-up and completed the render.
