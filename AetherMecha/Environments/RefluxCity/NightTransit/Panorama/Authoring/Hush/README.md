# Night Transit • Hush

The study starts on the KiKi branch at `c74fe518`. It lives in three sibling Hush directories for authoring, Unreal content and [renders](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/Hush). The episode and its assembly script do not use this level. No global renderer changes are needed.

## Stage A • Read the shared look

The matched camera, 39 mm lens, aperture, focus, frame time, path samples and display transform stay fixed. Compare [the old and new prints](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/Hush/Comparison.jpg). The shared soft return opens both sets of eyes under the cap and glasses. Greenish fluorescents fall off toward the next coach. The signal and steel frame sit behind the conversation. The original KiKi performances, background glances, seated origins and pole stay linked.

[Blender source](LowerLine.blend) uses metres. The shell, fixtures, transmission surface, six seats and seventh companion seat are independently replaceable. The companion module is stored at the carriage datum for instancing. Translate it by (−0.48, 0.16, 0) metres for the lead passenger compartment in Unreal. The metric UVs use the existing Iron and Canvas scanned maps, Pressure House finishes and Surface Benchmark library. The inset seals and reveals enclose one two-sided, partially reflective transmitting surface. A secondary projection simulates the weaker return from the laminate. The glass is an optical approximation. The path-traced view also reflects the actual animated riders. The reflected ducts beyond the seat follow the train’s world position.

Quick rebuild in this directory on the original workstation, with Unreal closed and a clean tree on the experiment branch. Run Blender only when changing the meshes. The UE import uses timestamps in Saved. A fresh clone can play the committed assets directly.

    blender -b -P interior.py
    bash run.sh saloon.py
    bash run.sh glazing.py
    bash run.sh validate.py
    python3 mrq.py PairPath WidePath PanePath
    python printroom.py A

For print development use Python with OpenEXR, NumPy, SciPy, OpenCV and Pillow. The fixed Warmth transform diffuses highlights before its display curve. The MRQ jobs produce EXR with the Unreal tone curve disabled. Each Path job enables path tracing for that process. The launcher checks the completion record and counts only new files. A Linux offscreen process sometimes hangs after completing its EXR write. The watchdog only intervenes after both the completion and engine shutdown markers. If Python faults at shutdown after a level save, independently verify the saved level with validate.py before rendering.

## Stage B • At the return arches

[Passenger pressings](Coachworks.blend) are grouped by fitting location. SM_RM_Pressings replaces the outer skin on each moving coach. SM_RM_Crown and SM_RM_Bogies attach at its origin. Roof louvers, fan guards and coupler bellows are fixed scenic parts. The bogies ride with the cars and have no separately driven axles in this excerpt. The Azure Gate driving unit keeps its shell, helmeted pilot, instrument panel, headlights and running animation. Its old SceneColor windshield has no background sample in the Path Tracer. L_Crossing and its motion copy L_Return override that material slot with the existing TransitLaminate from the Abyss study.

[The break room](Transom.blend) hangs in the middle arch of the reused hall. Window blinds interrupt the Night Market returns. The one working pendant lights a little counter. The camera can see both the occupied recess and the empty opening next to it. The gallery light and its cooler reflection stay at fixed points along the track.

    blender -b -P exterior.py
    blender -b -P upper.py
    bash run.sh crossing.py
    bash run.sh validate.py
    python3 mrq.py ClosePath MediumPath
    python printroom.py B

Both stills are at frame 826. Open L_Crossing with LS_Close or LS_Medium and the corresponding Path preset. LS_Crossing is the original cut timing on this map. The material overrides belong to this level. The close angle studies the shoulder of the carriage and the medium angle shows the whole approach.

## Stage C • The last shift

Open `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Hush/L_Return` and `LS_Return`. Play frames 716–921 inclusive at 24 fps. MRQ_Return renders the full excerpt. Start at 716, since rendering only the cut at 798 with centered temporal samples mixed both angles on that frame. Rendering the three shots together resolved it. MRQ_ReturnPath is the 31 mm comparison print at 826. See the [review](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/Hush/Review.md).

The middle angle uses a small inward move and an instance of the transom room in the sightline of the market. The adjacent gallery remains dark. The original entry and exit close-ups are preserved. The prior locked 26 mm take is saved at `f82912dc` with L_Coach, LS_Wide, MRQ_Lines and the Lines archives. The selected take uses all the exterior fittings from L_Crossing. The first and second studies remain independently available at `d5cca6fd` and `feabbc00`.

    bash run.sh return_window.py
    bash run.sh validate.py
    python3 mrq.py Return ReturnPath
    python printroom.py C
    python motion.py
    python deliver.py
    python playback.py
    python archive.py

Each level is forked once. To carry a change to an earlier level forward after the fork, update its dependent level explicitly. Further runs load the existing levels. The import steps select the FBX modules for their stage only. The render jobs restore their process-specific settings on exit. The linear motion archives contain frame-numbered EXRs beneath Return/ or Lines/ in [Linear/Reel](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/Hush/Linear/Reel/). Unpack the three Return archives to Saved/MovieRenders/Hush to redevelop without rendering. Run the final steps from motion.py through playback.py. The alternate uses HUSH_TAKE=Lines. Use a separate worktree to keep new exports independent.

The finish reuses Warmth for both prints and motion. The final Return pair adds fine midtone grain after the display transform. Diffusion, warm halation and local contrast happen in linear space. There is no global exposure animation or sound remix. [Metadata](Print.json), [motion scan](Performance.json), [binding and mesh report](Validation.json) and [audio checks](Playback.json) are stored alongside these scripts.
