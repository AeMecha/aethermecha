# Reflux City · Upper Line camera study

[Watch the 6.5-second flyby](Architectural_Flyby.mp4) · [Compare frame 408](Camera_Comparison.png) · [A at full resolution](A_Urban_Canyon.png) · [B at full resolution](B_Architectural_Flyby.png)

**B is my choice for the moving shot. A is the stronger single image of the canyon.** The time match is 17 seconds into Upper Line, six seconds into the preview. All three panels use Unreal's Lumen display output with the same aperture, shutter, sensor and sampling. The [original panorama](../Condenser04/After_408_ungraded.png) is the saved Condenser 04 control. No extra grade, enlargement, reframing or artificial lens blur was applied to either camera.

| View | What establishes scale | Limitation |
| --- | --- | --- |
| Panorama · 32 mm | The higher view makes the layout, signs and two rail levels easy to read. | Seeing most of the rooflines and the warehouse at once puts the observer outside the action. |
| A · Urban Canyon · 27 mm | Red balconies overhang the right edge. The upper train, converging tracks and narrow blue slot below VESPER lead the eye deep into the city. The framing comes closest to the vertical street enclosure in references 1 and 3. | The visible train is the existing westbound freight consist. The passenger line sits behind the works. VESPER is seen very obliquely and the near wall has simpler windows. |
| B · Architectural Flyby · 28 mm | The shot begins between the passenger train and the gallery. A signal passes below the lens, the warehouse edge uncovers the ad, and the lower line curves into the drop under the bridge. The diagonal crossing echoes reference 2. | The open side of the passenger viaduct gives less enclosure than A. The most convincing scale cue is the change in size of the moving train against the distant sign. |

The main line has a clear camera corridor on its south side. Looking straight along it exposed a large empty wedge. Crossing the rails obliquely uses the existing gallery, abutment and pressure tower to frame that gap. The fixed lens holds the architectural lines steady while the camera pulls away and eases to rest.

## Unreal playback

Open `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Condenser04/L_Condenser04`. In the sibling `Immersive` folder open `LS_ArchitecturalFlyby`, enable camera cuts and play frames 264–419 at 24 fps. For A use `LS_UrbanCanyon` at frame 408. Each has a matching `MRQ_` preset with its own output folder and range. The source map and sequence remain at checkpoint `2032973a`.

The [checks](Checks.json) compare the master tracks and non-camera sections against the saved sequence, read the MRQ camera metadata, test the revealed VESPER loop against the original frames, and compare the decoded audio with the corresponding Upper Line WAV interval. Unreal logged virtual shadow map marking queue warnings during rendering. No configuration changes were made to suppress them. In the review frames the near signal cleared the camera and the return support stayed at the right edge.

To reproduce from the project camera study directory, run `bash run.sh camera.py check_sequence.py UrbanCanyon ArchitecturalFlyby`, then `python review.py` with the Condenser 04 publishing dependencies and FFmpeg.
