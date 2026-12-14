# Lock Nine · Nightglass

[Finished film](../../../../../../Renders/RefluxCity/TheRuby/SensualPrime/Nightglass/Lock_Nine_Nightglass.mp4) · [Review and comparisons](../../../../../../Renders/RefluxCity/TheRuby/SensualPrime/Nightglass/Review.md) · [Project checkpoint index](../../../../../../../CHECKPOINTS.md#quality-checkpoint-index)

This cut uses the same practical-light approach and scene-linear print as [Night Transit](../../../../NightTransit/Panorama/Authoring/Nightglass/README.md). Its own fixtures follow the evacuation, the shutter and the emergency power change. The red alarm, flashes and heat sources already in the edit keep their timing. The cyan light comes from the side returns and overhead service fixtures. The louver shadows use world coordinates so someone running under a light moves through them.

## Preview in Unreal

Open `/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Nightglass/L_Exchange`, then open `LS_LockNine` beside it. Lock the viewport to Camera Cuts and play the sequence from frame 0. Autoplay is off for this map. The master includes the standalone soundtrack, thirteen copied subsequences and a new `LS_Practicals` layer. The finished movie uses the original MP4’s AAC stream. The viewport shows Unreal’s own display transform.

The production files remain at `SpyderEscape/L_Reflux_PumpExchange` and `SpyderEscape/Edit/LS_LockNine_Standalone`. The new map points to copies of the performances because the actor paths change when a map is duplicated. The copies still reference the existing animations, geometry caches, hair, facial tracks and effects. Use `verify.py` to compare section ranges, source offsets, camera assignments, binding counts and the audio section against the originals. The expected root actor names are in `BindingIndex.json`. The resolved counts and camera cuts are in `Checked.json`.

## Render from saved assets

Run from this directory on the production workstation. The launchers use the installed Unreal 5.8 build under `/mnt/MECHA`. Work on a branch when reprinting because a successful delivery replaces the Nightglass alternate at its own path. The standalone film and the episode assembly are never output targets.

```bash
bash editor.sh verify.py
bash render.sh Scout
python3 checks.py Scout 54 135 297 918 1134 1161 1350 1512
bash render.sh Exchange
python3 develop.py plates
python3 develop.py deliver
python3 review_print.py
```

Use the production Python environment with OpenEXR, NumPy, OpenCV, Pillow, FFmpeg and FFprobe. Both MRQ presets use Lumen with frame-open shutters. Scout samples every 27th frame at half resolution. Exchange covers frames 0–1704 at 1920 × 1080 with five temporal samples. The EXRs are linear RGB with the Unreal tone curve disabled. The Warmth print integrates light in linear space before the display transform. Hush adds the fine temporal grain. Frame 0 is black in the published film, matching the source leader.

Scratch files go in `Saved/MovieRenders/LockNight`. While Exchange runs, `python3 develop.py plates --follow --resume` can print and archive completed groups. After a stopped job, `bash render.sh Exchange --resume 585` starts again at that cut. Other supported master section starts are listed in `resume.py`. The helper uses a separate MRQ preset and checks for earlier frames first. Resume printing using the same command so a changed negative invalidates its batch. Run a fresh print if you change a shared grading module.

For a reprint from the archived linear reels, run `python3 develop.py restore` with an empty scratch Exchange folder. Follow with `python3 develop.py plates --no-archive`, `python3 develop.py deliver` and `python3 review_print.py`. Delivery checks video timestamps, the full decode, original soundtrack packet hashes and timing, and the licensing credits. Review compares the display print and decoded film on both sides of each cut.

## Rebuild only if changing the stage

On a working branch, run the following in order. The map builder and material functions replace their own generated assets. The Blender step is only needed when changing the metalwork. The stored FBX is sufficient for a normal rebuild.

```bash
bash editor.sh survey.py
bash editor.sh light.py
bash editor.sh bindings.py
blender -b -t 4 --python-exit-code 1 --python metal.py
bash editor.sh fit.py
bash editor.sh verify.py
```

The vent rack, cable guards and shutter hardware reuse the Hush fabrication tools and Pressure House finishes. The `M_ThroughVent` light function derives from the tram’s wayside material. The MRQ settings are confined to Nightglass. The earlier lighting and edited film remain recoverable independently.
