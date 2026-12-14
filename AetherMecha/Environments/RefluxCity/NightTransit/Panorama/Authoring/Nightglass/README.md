# Night Transit · Nightglass

[Watch the 70-second cut](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/Nightglass/Night_Transit_Nightglass.mp4) · [View the matched lighting study](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/Nightglass/Comparison.jpg)

This standalone edit branches from Hush at `f9d09af3`. The original takes and the episode assembly remain on their existing paths. To return to the previous study, open the Hush folder or use `checkpoints/night-transit-hush`. The earlier complete edit is still available in Warmth.

## Playback

Open the corresponding level and Level Sequence in Unreal under `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Nightglass`. The MP4 joins the three worlds at 24 fps and carries the complete recorded mix. The editor's coach sequence has the two original audio sections. Play the MP4 to hear the score continue over the two exterior maps.

| Film frames, inclusive | Level and sequence | Local frames, inclusive | Render jobs |
| --- | --- | --- | --- |
| 0–1175 | L_Coach and LS_Coach | 0–1175 | Coaches, First, Exchange |
| 1176–1505 | L_Works and LS_Works | 0–329 | Crossing, Reverse |
| 1506–1679 | L_Depths and LS_Depths | 330–503 | City, CityDepth |

## Light and continuity

The carriage uses Hush's three shells, pressings, seat assemblies, trim and laminated glass. The passing public works and occupied gallery still sit at fixed positions. Only the nearby gallery meshes in the coach map leave the camera's sightline for the two display inserts. The original pilot canopy returns for the moving Lumen shots.

The fixture names in Sequencer retain their original binding labels. The previous warm eyelight is now a broad cyan return at the window. The brass kicker is off. The ceiling and seat returns use the same cool palette as the other bays. A world-space light function softens the projected shadow of girders at two different depths. The window lights respond to the train’s position along the line. Fixture positions include the suspension travel. This supplements the actual frame and rider shadows. The exterior levels' three long banks have their own reduced levels to account for the detailed lighting in the lead car.

Jay, Ryder, Neoma and Harlan use the existing KiKi animation assets. Ivo and Tomas keep their own seated animations. Camera cuts, train travel, the closing aerial composition and the sound cues follow the existing edit. The Hush angle opens up for the joke. The shot at the windows continues to use the slowed, silent tail of the conversation.

## Reproduction

Use the production workstation with Unreal 5.8.4. Work from this directory. The launcher uses project-local paths on /mnt/MECHA and enables Path Tracer only for the three still jobs. Saved packages are ready to render. For a source rebuild on a working branch, run `bash pass.sh carriage.py`, `bash pass.sh exterior.py`, `bash pass.sh inserts.py`, `bash run.sh blue_iris.py` and `bash run.sh orange_lens.py` in that order. The sparse lighting checks are `python3 mrq.py Survey Runout`. Use `checks.py` with a job and frame numbers to inspect samples.

```bash
bash run.sh verify.py
python3 mrq.py First Exchange Coaches Reverse Crossing CityDepth City
python3 mrq.py TogetherPath JayPath RyderPath
python develop.py Coaches Crossing City mux review stills
python review_cut.py
python develop.py save:Coaches save:Crossing save:CityDepth save:City
```

Print development uses Python with OpenEXR, OpenCV, NumPy, SciPy and Pillow, FFmpeg with ffprobe and the OpenMP C++ compiler. Keep the sibling Warmth, Hush and Undercurrent tools available. The Hush print texture and Warmth display transform are shared. The last angle uses world depth to integrate Undercurrent's atmospheric scattering in linear light. The frame-open jobs replace the centered exposures at frame 0, the mech display cut at 340, and the pressure hall reverse at local frame 186. The archive stores these actual selected negatives.

For a new print from the archive, extract the Linear/Reel tar files under a clean `UnrealProjects/AetherMecha/Saved/MovieRenders/Nightglass` directory. Run the two print and review commands above. The stills can load the saved Linear/*.exr negatives directly. Keep the source Warmth MP4 available for the audio stream.

## Ryder · Blue irises and orange lenses

The previous print and maps remain accessible at `6eee05bd`. The eye override lives at `80e38b48`. The subsequent Ryder_Lens override uses the Night Transit bulletin shader with an orange coating that falls off towards the optical centre. The two changes affect Ryder in these three maps. BlueCheck and LensCheck inspect frame 951 before and after the orange coating. The response follows the original iris drawing and corneal highlights under the passing light. To reprint this change use the Coaches, TogetherPath and RyderPath jobs. Keep the existing opening shutter, display inserts and exterior negatives when working from the previous checkpoint. The dialogue, performance tracks and character masters stay linked to their approved sources.
