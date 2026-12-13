# Into the Abyss · Undercurrent

[Compare all three stills with the original references](Comparison.jpg)

[Original portrait](Baseline.png) · [Refined portrait](Portrait.png) · [Widescreen](Wide.png)

Upper Line at 00:00:17, frame 408 at 24 fps. The original portrait is a byte-for-byte copy of the image at `54829fbd`. Both new angles are single-frame studies for visual review on `experiment/abyss-refinement`. Episode 1, Pressure House 09 and the previous Abyss shot are unchanged.

## Reading the frame

The strongest test of scale is the dark opening below the service train. The original blue wash outlined both piers at once. Now the left pier disappears into shadow, a second pool of light catches the braces to the right, and the freight line curves out of sight roughly 86 m below the upper tram. Its intermittent markers suggest a continuing route without revealing a bottom.

The portrait gives the longest uninterrupted descent. The 16:9 camera sits 21.3 m higher, steps back and to the side, and turns eight degrees along the railway. The tram passes between two dark foreground structures. The upper-left cable carrier and the right-hand riser bring the viewpoint inside the plant. The tradeoff is a smaller tram and a more prominent VESPER display. Judge the wide frame at episode size as well as UHD.

| Reference | Closest correspondence | Remaining difference |
| --- | --- | --- |
| 01 · Foreground | The wide camera looks through infrastructure with dark shapes across three edges. | The reference leaves air above the towers. The high angle here directs attention below the train. |
| 02 · Rail and vapor | The crossing above isolated cyan vapor, crimson signal light and unlit gaps comes closest in the portrait. | The rail silhouettes stay sharper and the pools of light are more distinct here. |
| 03 · Display spill | Blue spill breaks over the roof under VESPER, striking the sides of the arches and a few panes. | The reference lets glare swallow much of the display. The face and lettering remain deliberately legible here. |

## Construction and finish

The two simple tower forms below Pressure Exchange give way to deep mechanical bays, a warm raised control room, a service gallery, changing louver sizes and connected return pipes. Rails and offsets interrupt the highlights. Zinc, aged plate, steel, copper, painted panels and laminated glass reuse the established Pressure House and surface study materials. The old arcade below VESPER has alternating recessed glazing and dark infill. The wide angle also reveals the return bends and bearing beneath the service bridge. The lower track follows a 33 m radius with a shallow grade. Only the visible run is staged.

Both frames use the Unreal Path Tracer and separate matching world-depth passes. The local copies disable the old depth wash, engine bloom and MRQ tone curve. The external composite integrates lit vapor in world space up to the first depth surface. Only the depth and atmosphere masks receive subpixel edge filtering. Light spreads at three radii with a weak warm halation component. Local luminance contrast and highlight compression precede the filmic display transform and fine grain. The archived radiance files remain ungraded.

## Render checks

| View | Output | Camera, f/8 | MRQ path trace | MRQ depth | Peak Vulkan allocation, color / depth |
| --- | --- | --- | --- | --- | --- |
| Portrait | 2400 × 3000 | 28 mm, 53° down | 26.98 s | 4.70 s | 6531 / 7080 MB |
| Wide | 3840 × 2160 | 19.5 mm, 53.4° down | 30.84 s | 4.91 s | 6731 / 7282 MB |

Unreal Engine 5.8, Vulkan, RTX 4080 SUPER. Each color pass used 4 spatial × 32 temporal samples. Times exclude launch and finishing. Camera positions, orientations, frame numbers, sample counts, output dimensions and finite EXR pixels were checked. Both original color EXRs match their archived copies. The depth files retain the Z channel in centimeters. The six FBX assemblies also rebuilt independently in Blender. Vulkan logged a 512-byte image allocation at shutdown after rendering, as in the previous study.

**Limits.** The vapor and optical finish are external, so the editor viewport will differ. A single depth surface approximates glass and thin cable coverage. Some peripheral towers still use simplified distant facades. This is a still review only. Motion, changing occlusion and temporal stability remain untested.

## Reproduce the stills

Open the matching map and sequence pair, `L_Portrait` with `LS_Portrait` or `L_Wide` with `LS_Wide`, in `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Undercurrent`. Each range is one frame. The local MRQ launch flags leave production rendering settings untouched.

From the [authoring directory](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/Undercurrent), run the following on the render workstation. The first two commands are optional when using the [archived EXRs and depth](Linear/) with an empty render scratch folder. The finish uses NumPy, OpenCV, OpenEXR 3.3 or later, Pillow and a C++17 compiler with OpenMP. The comparison uses the supplied ref1 through ref3 PNGs under ~/Pictures/AetherMecha, DM Mono and Space Grotesk.

```sh
bash run.sh Portrait PortraitZ
bash run.sh Wide WideZ
python finish.py Portrait Wide
python board.py
```

For geometry changes only, regenerate the shot-local FBXs with `blender -b --python-exit-code 1 --python fabricate.py` and then `blender -b --python-exit-code 1 --python detail.py`. Rebuild the two experimental maps with `bash run.sh compose.py` before rerendering. No rebuild is needed to view the saved frames.
