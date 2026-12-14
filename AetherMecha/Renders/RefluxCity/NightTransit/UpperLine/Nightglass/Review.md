# Night Transit · Nightglass

[Play the complete film](Night_Transit_Nightglass.mp4) · [Compare the movie frames](In_motion.jpg) · [Compare the 31 mm stills](Comparison.jpg)

**Watch the exchange at 00:31–00:37.** Ryder looks across at Jay, Jay needles him about KiKi, and the camera opens up to include the aisle. A small amber window slips past the left of frame. Their faces stay in the same cold light as the other passengers. Ryder's reply lands as the room outside recedes.

| Film time | What to look for |
| --- | --- |
| 00:02–00:14 | The driving cab cuts through the dark. In the carriage the window posts divide the signs into moving pools of light. Jay looks away from the pane and back to Ryder. |
| 00:14–00:21 | The rotating EX-47E display gives way to the green Lock Nine bulletin. A support passes in front of its trailing edge. |
| 00:21–00:49 | The reflection on Jay's jacket comes and goes. His eyes dip under his fringe. A cool return catches Ryder's glasses and the metal rails behind him. The passengers keep their own timing. |
| 00:49–01:10 | The view moves outside, crosses Pressure House 09, then looks down past the rails into Night Market. The occupied rooms are small points of light at this distance. |

## What changed

The old warm face light now provides dim cyan bounce from the window. The amber rim light is off. Window frames, passengers and a projection of passing steelwork break up the light across the car. The train's position drives the changes. The ceiling fixtures and side windows still give the audience places to look when the faces pass into shadow. The original orange piping on Jay's coat and the amber destination board remain visible.

The brief look between them still reads to me in the wider shot. The close-ups carry the subtler expressions. Jay's far eye is sometimes hidden by his fringe, and the green reflection in Ryder's lenses is faint in motion. The seated riders at the back are largely silhouettes. The close-ups have clearer glass reflections in the Path Tracer studies than in the moving render.

## Picture and sound checks

The movie is 70 seconds at 1920 × 1080 and 24 fps. Unreal Movie Render Queue rendered the motion with Lumen and five temporal samples. [Jay](JayPath.png), [Ryder](RyderPath.png) and the [two-shot](TogetherPath.png) are separate 2560 × 1440 Path Tracer studies at 72 samples. Both halves of the two-shot comparison match in camera transform, lens and sample count at frame 826. The motion comparison samples the encoded Hush and Nightglass movies at frames 756, 826 and 907.

All 1,680 frames decoded. The only near-black frames are at the two fades. No consecutive duplicate frames were detected. In the nine dialogue angles tested, the largest frame-to-frame change in average brightness was 0.627 on a 0–255 scale. This is a check for abrupt whole-frame changes. Local reflections and the railings crossing the lens can move much faster.

The original soundtrack is copied intact. The 3,283 AAC packets match the full Warmth film in content, duration and start times. The source dialogue starts at frame 49. Correlation against the recording at 24 kHz found zero sample offset in all 47 windows tested.

The saved Unreal worlds reopened with their camera cuts and actor bindings intact. All six riders kept their acting clips. The Linux Python editor intermittently reported a shutdown error after the map checks. All three maps confirmed the new material overrides before shutdown. The movie and both updated still jobs completed in separate GPU sessions.

## Production files

[Reproduction instructions and checks](../../../../../Environments/RefluxCity/NightTransit/Panorama/Authoring/Nightglass/README.md) · [Linear EXRs and reels](Linear/)

The three picture jobs took 307.3, 112.2 and 84.3 seconds in MRQ. The city depth pass took 23.7 seconds. Three single-frame shutter fixes took another 16.5 seconds. These times exclude editor startup, compositing and encoding. The 23 archive files include the selected 1,680 picture negatives and 174 depth frames.

This is a standalone alternate on the branch `experiment/nightglass-lock-nine`. The Hush checkpoint at `f9d09af3`, the prior Warmth film and the episode assembly remain available unchanged.

## Ryder’s glasses

[Frame 951 from the actual film](Ryder_motion.png) shows the blue irises, the translucent orange tint and the green bulletin reflection beginning on the bridge. The Path Tracer study catches more reflection at 957. Through the stronger orange reflection, the blue can read violet. The original print is at `6eee05bd`. The eye-only map revision is at `80e38b48`. Use `checkpoints/night-transit-ryder-amber` for the combined appearance. No tint was applied to his skin, the lighting, the frame of his glasses or the shared character assets.
