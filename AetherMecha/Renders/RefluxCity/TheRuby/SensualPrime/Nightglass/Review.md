# Lock Nine · Nightglass

[Play the film](Lock_Nine_Nightglass.mp4) · [Original](../Lock_Nine.mp4) · [The exchange](Exchange.jpg) · [The shelter](Refuge.jpg)

Look at **00:47–00:49**. Cold overhead light gives the shelter depth as the shutter closes. The power drops. Red emergency lamps return first, then a sliver of blue picks out the shoulders and hands. At **00:56** the grille throws a faint green reflection onto Wren’s face. At **01:03** the clearest light is on the hand Sera offers her.

The lighting follows the principle used in [Night Transit](../../../NightTransit/UpperLine/Nightglass/Review.md). The room, the crowd and the foreground faces share the same light. The contrast between the two films comes from the action and existing local sources. The exchange retains orange veins, red cockpit lights and the light of the blast. The refuge has a new set of louvered returns, shutter guards and overhead conduits using Pressure House materials. The camera positions, action, shelter performances and soundtrack remain those of the original standalone cut.

## Playback and checks

- Unreal 5.8.4 Movie Render Queue produced 1,705 frames at 1920 × 1080, 24 fps, with Lumen diffuse lighting and reflections, five temporal samples and a frame-open shutter. The motion print uses the Night Transit linear light diffusion, highlight response and fine grain. The archive contains [24 linear OpenEXR reels](Linear/) totaling 9.34 GiB.
- All 8,865 actor and component bindings resolved on the new map. The original thirteen performance and effects sequences have matching camera assignments, section ranges and offsets. The fourteenth sequence controls the practical lights. The new map does not replace the original level.
- The final MP4 decoded completely. Frame timestamps are consecutive. All 3,332 original AAC packets match in content, duration and timestamp. The film retains the original credits and asset attribution. [Playback measurements](Playback.json) include the 49 camera shots and the checked frame indices for pre-roll.
- Unreal flagged some first-frame animation sections during temporal pre-roll. I inspected those transitions and checked 158 decoded frames around cuts, the power change and the ending against the developed frames. The largest mean difference was 2.77 out of 255 at the 640-pixel comparison width. The only identical adjacent frames in the 384-pixel scan fall in the original near-black action beat and the shelter power loss. Some detail in the darkest silhouettes may be hard to see on a bright display.
- The first full render process stopped partway through a shot. I resumed from the cut at frame 585 and regenerated that entire shot. The camera transform matched at the restart. Frames 0–584 and 585–1704 come from those two runs. The finishing job was also restarted and checked the complete set of frame numbers and sample counts.

## Edit or restore

Open [the Unreal playback and reprint instructions](../../../../../Environments/RefluxCity/TheRuby/SpyderEscape/Authoring/Nightglass/README.md). The completed alternate is tagged `checkpoints/lock-nine-nightglass`. See the [quality index](../../../../../../CHECKPOINTS.md#quality-checkpoint-index) for the stage at `a19d9d76`, the print and verification scripts at `69ddc3e5` and the negatives at `5e760c0a`. The original episode assembly is unchanged.
