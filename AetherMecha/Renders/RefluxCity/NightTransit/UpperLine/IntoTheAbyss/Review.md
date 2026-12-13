# Into the Abyss

[Full frame](Into_the_Abyss.png) · [Comparison with Pressure House and the three references](Comparison.jpg) · [Display-linear EXR](Into_the_Abyss_display_linear.exr)

**Still for visual review.** Upper Line, frame 408 at 24 fps. This is the same instant as [the last frame of Pressure House 09](../PressureHouse/City.png) at 00:00:17. The original shot at `e657e608` and the production sequences are unchanged. No motion pass was made.

## What to look for

Start at the small warm windows in the passenger car, then follow the supports down past the second train. The lower viaduct gives the viewer a second scale reference before the rails, shafts and red signals disappear into the blue. The crossed lines at the bottom belong to the structure beside the camera.

The original view gives a clearer silhouette of the intake and distant skyline. The new angle sacrifices the skyline and most of the interior performance to make the depth beneath the train legible. The cab and the passengers read at full size. At small sizes, VESPER and the two railway lines carry the image.

- **Reference 01.** The cut-off harness overhead and the dark cable bank below put the viewer inside the service structure. The reference leaves more space above its towers.
- **Reference 02.** The diagonal crossing above luminous haze is the closest match. The new frame leaves the support structure clearer through the mist and uses the lower train to lead into the drop.
- **Reference 03.** The cyan portrait marks one side of the canyon. Pressure House and the smaller red network sign provide opposing landmarks. The billboard is legible here, where the reference almost dissolves its display into light.

## Shot and limitations

The 4:5 portrait gate keeps both rail levels and the descent in the same picture. A 28 mm lens looks down 53° from 42.3 m above the upper rail, at f/8 with focus at 64.8 m. The viewpoint is locked. This composition would lose much of its depth in a centered widescreen crop.

This is a single sightline. The experimental copy uses Pressure House track construction across the approach, additional pier sections, rigging, a local VESPER facade, a service train staged about 24 m below the passenger deck, and existing towers and crossings extending down into the haze. The service train is static. The unseen district is suggested with depth-limited shafts of blue light. The drop is dressed only where this lens can see it. There is no navigable new district.

The original cab material depends on screen color and rendered as a flat blue patch in the path-traced proof. The existing Transit Laminate on the same curved windshield restores the pilot and reflected strip in this level alone. Check the glass, the junction ahead of the cab, the arcade below VESPER and the lower silhouettes at full size. The far windows are simpler than the intake and track details. Parallax and temporal stability remain untested.

## Files and verification

Open `L_Abyss` and `LS_Abyss` in `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Abyss`. Camera Cuts and the output presets use the single frame 408. The master assets live on `experiment/into-the-abyss`.

Movie Render Queue, Unreal Path Tracer on Vulkan, RTX 4080 SUPER. 2400 × 3000 pixels, 4 spatial × 32 temporal samples. The final job took 27.48 s within MRQ and Unreal reported a peak device heap allocation of 7,360 MB. Vulkan logged a 512-byte image allocation at shutdown after the render completed. The output pair passed file and dimension checks. The EXR contained finite pixels and its camera, frame and sampling metadata were checked. Both files are direct MRQ output. Unreal applied its display look once, including the local depth treatment. The EXR contains tone-curved linear display values and should not receive a second filmic transform.

From the [authoring folder](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/Abyss), run `bash run.sh Path` to reproduce the still from saved assets. `python publish_still.py` checks the output and lays out the comparison with Pillow, NumPy, OpenEXR and the three local reference images. The optional `blender -b --python-exit-code 1 --python service.py` and `bash run.sh compose.py` rebuild only the experimental geometry and level. Render overrides apply only to the launched process.
