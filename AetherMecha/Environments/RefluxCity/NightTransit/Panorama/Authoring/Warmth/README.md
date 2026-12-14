# Warmth Within the Abyss · experimental edit

Branch `experiment/night-transit-warmth` starts at `b7454809`. The [film, comparison and review](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/Warmth/Review.md) live alongside the linear masters. Only the Warmth directories belong to this experiment.

## Conform

Open the matching map and Level Sequence below in `/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/Warmth`. The master cut is assembled offline. Each sequence uses its own world and the sound in the MP4 is authoritative.

| Map and sequence | Local frames, end excluded | Film frames | MRQ jobs |
|---|---|---|---|
| L_Coach / LS_Coach | 0–1176 | 0–1175 | Coaches, First |
| L_Works / LS_Works | 0–330 | 1176–1505 | Crossing, Reverse |
| L_Depths / LS_Depths | 330–504 | 1506–1679 | City, CityDepth |

The original dialogue take contains a camera handle past 1176. The production movie uses the Upper Line panorama there. The new edit follows the original camera boundaries through the conversation, then divides the panorama into three shots. The 14 picture cuts are at frames 63, 116, 170, 270, 340, 395, 506, 650, 798, 882, 1098, 1176, 1362 and 1506. The first carriage shutter uses First/000000.exr, and the cut to the intake uses Reverse/000186.exr. Both open on the frame to avoid sampling the preceding pose or lens.

The conversation begins at frame 49. Turn boundaries below are measured from the film start and include the quiet margins assigned to each line.

| Seconds | Speaker and cue |
|---|---|
| 2.04 | Jay remembers the hologram |
| 6.94 | Ryder asks about the mumbling |
| 8.68 | Jay says he was thinking |
| 11.13 | Ryder teases him |
| 12.98 | Jay asks about Lock Nine |
| 16.00 | Ryder brings up the bar and KiKi |
| 21.19 | Jay suggests asking her out |
| 27.03 | Ryder takes his time |
| 30.84 | Jay warns someone else might get there first |
| 36.31 | Ryder jokes, then dismisses the closure |
| 45.72–48.44 | Jay's last doubt |

X-999 falls under the conversation, opens out after the last line and swells through the pullback. The two later cuts fall on the pulses at 56.75 and 62.75 s. Preserve the fade into the end at 70 s.

The source camera, track, groom and skeletal take inventories are in NightTransitInventory.json, PassageInventory.json and WideInventory.json. Inspection.json records the saved binding and facial checks. Playback.json records the encoded review scan. The carriage follows the recorded edit's piecewise time map on the original 340 cm/s track with its speed variation. The works continue from source frame 677. The two leads hold the silent tail at reduced speed beyond the window. Commuters continue on their own clocks. Existing body motion and cached hair are retained, with new face, head, gaze and finger accents isolated in two local takes.

## Reproduce on the production workstation

Work from this directory and use the installed Unreal 5.8 build. The script uses the existing workstation paths and process-local Vulkan settings. Each job overwrites only its experimental scratch output. Run the following jobs for a fresh render from the saved packages, or use the restoration instructions below to skip rendering.

```bash
bash run.sh Coaches First Crossing Reverse City CityDepth
bash run.sh QuietPath FriendPath SmilePath IntakePath DropPath PrintDepth
```

For authoring from the original checkpoints, the editor script order is `bash run.sh survey.py coach.py scenery.py match.py sampling.py batch.py verify.py shutter.py`. Rebuilding the packages is optional. The packaged MRQ presets and jobs.txt are sufficient for rendering. Glance, Whisper, Return and Lean are short performance tests, SeatMatch and Junction cover the exterior, and Drift and DriftDepth cover the final camera.

The external compositor needs FFmpeg and ffprobe, GCC with OpenMP and Python with NumPy, OpenCV, OpenEXR and Pillow. Tested with Python 3.13, NumPy 2.5.5, OpenCV 5.1, OpenEXR 3.5.5 and Pillow 13. The comparison uses the installed Space Grotesk and IBM Plex Mono fonts.

```bash
python trace.py QuietPath FriendPath SmilePath IntakePath DropPath
python print_cut.py Coaches Crossing City mux
python review.py
# Archive fresh MRQ output after review
python archive.py Coaches Crossing City CityDepth
```

To regrade from the archive instead, use an empty Warmth scratch directory in a clean checkout, extract the reels, then run the first three Python commands. The stills fall back to Linear/*.exr when the corresponding raw jobs are absent. The review commands replace the local review files, so use a working branch.

```bash
root=$(git rev-parse --show-toplevel)
scratch="$root/UnrealProjects/AetherMecha/Saved/MovieRenders/Warmth"
mkdir -p "$scratch"
for reel in "$root"/AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Warmth/Linear/Reel/*.tar
do
    tar -xf "$reel" -C "$scratch"
done
```

MRQ writes linear RGB with the UE tone curve disabled. The Lumen color passes use five temporal samples and one spatial sample. The hero stills use 40 temporal and two spatial samples. The print uses luminance-dependent diffusion, warm halation and a single filmic display transform. The final shot reuses Undercurrent's camera-aware world-space volume and depth pass before display conversion. Keep the original Undercurrent code and volume.cpp alongside this folder. The source EXRs remain ungraded.
