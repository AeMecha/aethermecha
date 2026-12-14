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
