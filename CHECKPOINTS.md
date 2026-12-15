# AetherMecha checkpoints

The working copy on this workstation starts at `/mnt/MECHA`. Open the Unreal project in `UnrealProjects/AetherMecha`. Its sibling `AetherMecha` holds the authoring scripts, character sources, references, audio and renders. Git tracks those two trees together. The engine, build products and Unreal caches are excluded.

GitHub holds the Git history, text sources and LFS pointers. The binary contents and a mirror of the named checkpoints are on the separate OS NVMe at `/home/jasonr/Documents/AetherMecha-Backups/CheckpointAssets.git`. Keep that directory, including its `lfs/objects` folder. Restoring the assets on another machine requires a copy of this directory. The project still uses its installed UE 5.8 toolchain. The Night Transit source dialogue and score are backed up in `AetherMecha/Audio/NightTransit`. Its authoring script expects those filenames in `~/Downloads`. Other authoring scripts also refer to external downloads, tools and model caches by workstation-specific paths.

[Quality checkpoint index](#quality-checkpoint-index) lists the look studies, cast changes, lighting passes and finished cuts. Add each new quality improvement with its Git revision and a link to its review.

## Save a successful iteration

Save the assets in their editors, finish the render you want to preserve, and review `git status --short` from the repository root. The script stages all tracked production changes, commits them, creates an annotated tag, backs up the objects and tag to the second drive, and publishes the branch and tag to GitHub. Give each approved iteration a new name. If a push was interrupted, rerun the same command with a clean working tree to finish publishing that tag.

```bash
cd /mnt/MECHA
UnrealProjects/AetherMecha/Scripts/checkpoint.sh night-transit-v2
git tag --list 'checkpoints/*' --sort=-creatordate
```

## Revisit a checkpoint

For a clean working copy, `git switch --detach checkpoints/night-transit-baseline` opens the baseline and `git switch main` returns to the latest main commit. Close Unreal first so it can reload changed packages on reopening. To experiment from a checkpoint, create a branch.

```bash
git switch -c experiment/night-transit checkpoints/night-transit-baseline
```

For a separate copy that leaves active work alone, clone into an empty directory. The tracked LFS configuration points to the second drive.

```bash
git clone --branch checkpoints/night-transit-baseline git@github.com:AeMecha/aethermecha.git /path/to/review
```

On another machine, copy the checkpoint store first. Clone with `GIT_LFS_SKIP_SMUDGE=1`, set `git config --local lfs.url file:///absolute/path/to/CheckpointAssets.git` in the clone, and run `git lfs pull`. The second-drive bare repository can also serve as the clone source when offline.

## Quality checkpoint index

The project keeps each finished cut separate from the experiments that led to it. Select the Git reference to see the exact revision on GitHub. The review links open files in this working copy. Binary assets and full-resolution renders live in the second-drive LFS store described in [the recovery guide](#revisit-a-checkpoint).

### Current reviews

- [Night Transit with Ryder’s blue eyes and orange lenses](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Nightglass/Night_Transit_Nightglass.mp4) · [Ryder in motion at frame 951](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Nightglass/Ryder_motion.png)
- [Lock Nine in the original light](AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime/Lock_Nine.mp4) · [Lock Nine in the revised light](AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime/Nightglass/Lock_Nine_Nightglass.mp4)

To compare the cuts, keep their frame rates at 24 fps. Open the same frame in each file. The MP4s have their original soundtrack timing.

### Look development and dialogue

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`96eea3f3`](https://github.com/AeMecha/aethermecha/commit/96eea3f3bd0f8e36209cdb932726fd9eb2782a33) | Original workstation snapshot, including the signed-off Lock Nine mix | `checkpoints/night-transit-baseline` |
| [`de2ef284`](https://github.com/AeMecha/aethermecha/commit/de2ef284ebedf2e536524ba0364472c422aaec65) | Upper Line exterior | `checkpoints/night-transit-upper-line` |
| [`e21b6240`](https://github.com/AeMecha/aethermecha/commit/e21b62405daf64b8eb8fe41eb66324a6918f215f) | Condenser Ward industrial skyline | `checkpoints/night-transit-condenser-ward` |
| [`d56584be`](https://github.com/AeMecha/aethermecha/commit/d56584bed3a457c5604155834df2241322322fb9) | Jay’s recorded dialogue and Draftworks exterior | `checkpoints/night-transit-jay-and-draftworks` |
| [`f4a90e00`](https://github.com/AeMecha/aethermecha/commit/f4a90e00c00db4dea24dfedacc0097a09795dded) | Jay and Ryder’s conversation about Lock Nine | `checkpoints/night-transit-jay-ryder-lock-nine-exchange` |
| [`72c401e2`](https://github.com/AeMecha/aethermecha/commit/72c401e230c2399409c50463adcd8152c58985bf) | Animated VESPER display and cyan spill | `checkpoints/night-transit-vesper-loop` |
| [`b7c44cd2`](https://github.com/AeMecha/aethermecha/commit/b7c44cd23836deab0fd270d5196b9de86a242079) | [Compare the three lighting directions](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/LookDevelopment/Look_Notes.md) | `checkpoints/upper-line-look-review` |
| [`d9100ec7`](https://github.com/AeMecha/aethermecha/commit/d9100ec72f30b205ab506c76a8d2072fff537c7c) | [Refined Ethereal Cyberpunk light and atmosphere](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/LookDevelopment/B_Refined/Review.md) | `checkpoints/upper-line-ethereal-refinement` |
| [`09ef609a`](https://github.com/AeMecha/aethermecha/commit/09ef609a4e2603f79ed19ffafc1cddf5f0dbcbf7) | [Local surface response and reflection study](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/LookDevelopment/SurfaceBenchmark/Review.md) | `checkpoints/upper-line-surface-benchmark` |
### EX-47E and the service bay

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`ea54c495`](https://github.com/AeMecha/aethermecha/commit/ea54c495fd9caf60a21c2f3b13ae15b5015e4892) | [Real-time, MRQ and Path Tracer comparison](AetherMecha/Renders/Research/MechBay/Benchmark.md) | `checkpoints/ex47e-service-bay-render-benchmark` |
| [`6a4e3f84`](https://github.com/AeMecha/aethermecha/commit/6a4e3f84a70341688a69e6b4314fe38fc92f3f3c) | [Starboard shin geometry and baked maps](AetherMecha/Renders/Research/EX47E_Shin/Benchmark.md) | `checkpoints/ex47e-starboard-shin-surface-benchmark` |
| [`9940fd8b`](https://github.com/AeMecha/aethermecha/commit/9940fd8baac4ad16a2fb487e2992c86f3dd1cc63) | [Layered industrial surfaces and wear](AetherMecha/Renders/Research/EX47E_Finishes/Benchmark.md) | `checkpoints/ex47e-industrial-material-benchmark` |
| [`535aca05`](https://github.com/AeMecha/aethermecha/commit/535aca055d2cb4e933fb983406a4e14d709ca968) | [Variant D casting and construction](AetherMecha/Renders/Research/EX47E_ServiceCasting/Benchmark.md) | `checkpoints/ex47e-service-casting-artistry` |
| [`e8cc836f`](https://github.com/AeMecha/aethermecha/commit/e8cc836fd113d9c0534d7513acd8d065314935ef) | [Weight transfer, foot contact and motion sampling](AetherMecha/Renders/Research/EX47E_LoadTransfer/Benchmark.md) | `checkpoints/ex47e-loaded-step-motion` |
| [`59cb4282`](https://github.com/AeMecha/aethermecha/commit/59cb42822d347983b05a05de94764c5dd2348aa4) | [Local set dressing, light shaping and linear compositing](AetherMecha/Renders/Research/EX47E_PhotographicBay/Benchmark.md) | `checkpoints/ex47e-photographic-bay` |
### Architecture and scale

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`2032973a`](https://github.com/AeMecha/aethermecha/commit/2032973ab7d1a1bce0f9691a0d743d7fdea870da) | [Condenser 04 in the tram reveal](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Condenser04/Benchmark.md) | `checkpoints/condenser-04-production-slice` |
| [`f0a7eb9a`](https://github.com/AeMecha/aethermecha/commit/f0a7eb9a99b852f777b0e468916a6507fd318ac9) | [Urban Canyon and Architectural Flyby camera tests](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Immersive/Camera_Study.md) | `checkpoints/upper-line-camera-study` |
| [`bb12c1d7`](https://github.com/AeMecha/aethermecha/commit/bb12c1d7ed0fffa43f14d13bab5aea9fb2fd0f8f) | [Pressure House 09 construction, fabrication tools and finishes](AetherMecha/Renders/Research/PressureHouse/Benchmark.md) | `checkpoints/pressure-house-environment-study` |
| [`e657e608`](https://github.com/AeMecha/aethermecha/commit/e657e608c380cec20468f6869fce4d29bac56a99) | [Pressure House tram passage](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/PressureHouse/Passage.md) | `checkpoints/pressure-house-passage` |
| [`54829fbd`](https://github.com/AeMecha/aethermecha/commit/54829fbd927078cfb29355e9e9ee281f8f7b17f7) | [Original vertical Into the Abyss composition](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/IntoTheAbyss/Review.md) | `checkpoints/into-the-abyss-still` |
| [`061d31de`](https://github.com/AeMecha/aethermecha/commit/061d31deb4aadaba288627b65e7c314e17b54d8f) | [Undercurrent portrait and widescreen atmospheric depth](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Undercurrent/Review.md) | `checkpoints/into-the-abyss-refinement` |
| [`b7454809`](https://github.com/AeMecha/aethermecha/commit/b7454809a054f7d1024710dbc2a08119a8947d17) | [Inhabited levels, storefronts and footbridges](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/NightMarket/Review.md) | `checkpoints/into-the-abyss-night-market` |
### Night Transit and the cast

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`b6b4e9f8`](https://github.com/AeMecha/aethermecha/commit/b6b4e9f8e49129ea5b7d3d59d9da4311b1c41186) | [Complete Warmth cut and shared scene-linear print](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Warmth/Review.md) | `checkpoints/night-transit-warmth` |
| [`58434d40`](https://github.com/AeMecha/aethermecha/commit/58434d402ea05db599fdca3e5f45bcb7018f11a5) | [Skin, eyes, layered clothing and groom study](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Cast/Review.md) | `checkpoints/night-transit-cast` |
| [`c74fe518`](https://github.com/AeMecha/aethermecha/commit/c74fe518569b6dbfd8b8e47f7185611747138631) | [KiKi exchange and seated performances](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/KiKi/Review.md) | `checkpoints/kiki-exchange` |
| [`d5cca6fd`](https://github.com/AeMecha/aethermecha/commit/d5cca6fd4923b60a507889db6143f88c593d0536) | [Study A, carriage interior and reflected light](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Hush/Review.md) | `d5cca6fd` |
| [`feabbc00`](https://github.com/AeMecha/aethermecha/commit/feabbc00acaa0e62db548ac5797b6e81c3197689) | [Study B, carriage exterior and crossing](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Hush/Review.md) | `feabbc00` |
| [`f82912dc`](https://github.com/AeMecha/aethermecha/commit/f82912dc2dedde8a2a220a6f84761f33542a6036) | [Study C, the exchange in motion](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Hush/Review.md) | `f82912dc` |
| [`f9d09af3`](https://github.com/AeMecha/aethermecha/commit/f9d09af3b8d8cc1858a17ce019f591b91d325ee1) | [Hush interior, exterior and motion review](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Hush/Review.md) | `checkpoints/night-transit-hush` |
| [`6eee05bd`](https://github.com/AeMecha/aethermecha/commit/6eee05bdc5882122c28d2140337e51c1ab00b5e8) | Complete Nightglass before the change to Ryder’s eyes and lenses | `checkpoints/night-transit-nightglass` |
| [`80e38b48`](https://github.com/AeMecha/aethermecha/commit/80e38b483f8c4ae7595ecfb10470ad67c2dc2b62) | Ryder’s blue iris material on three Nightglass maps | `80e38b48` |
| [`687a77c7`](https://github.com/AeMecha/aethermecha/commit/687a77c740d0f5ff49883c411e28afbd3b676833) | [Orange-tinted lenses with the blue irises and original bulletin reflection](AetherMecha/Renders/RefluxCity/NightTransit/UpperLine/Nightglass/Review.md) | `checkpoints/night-transit-ryder-amber` |
### Lock Nine

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`a19d9d76`](https://github.com/AeMecha/aethermecha/commit/a19d9d76c349a9f2ad844ce2255474ca77f4d68c) | Isolated stage, camera bindings, vent guards, practical lighting and MRQ presets | `a19d9d76` |
| [`69ddc3e5`](https://github.com/AeMecha/aethermecha/commit/69ddc3e5e700f10aaf1986f292393a374b20c63a) | [Linear reel archive, print settings, resume and cut validation](AetherMecha/Environments/RefluxCity/TheRuby/SpyderEscape/Authoring/Nightglass/README.md) | `69ddc3e5` |
| [`5e760c0a`](https://github.com/AeMecha/aethermecha/commit/5e760c0abc087c1870fa4deedb83812f43b1d7e1) | [All 1,705 scene-linear frames in 24 reels](AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime/Nightglass/Linear/) | `5e760c0a` |
| [Release](https://github.com/AeMecha/aethermecha/tree/checkpoints/lock-nine-nightglass) | [Full motion print, matched frames and playback checks](AetherMecha/Renders/RefluxCity/TheRuby/SensualPrime/Nightglass/Review.md) | `checkpoints/lock-nine-nightglass` |

### Off the Clock · Stage A for artistic review

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`753070cd`](https://github.com/AeMecha/aethermecha/commit/753070cd29279ce5a33be5938d527e4824f7f705) | [Unmodified recordings and dialogue timing for shots A–H](AetherMecha/Environments/RefluxCity/OffTheClock/Authoring/ShotInventory.md) | `753070cd` |
| [`fc6f97b7`](https://github.com/AeMecha/aethermecha/commit/fc6f97b730c430d9ce665d566144c761a3c27801) | [Transfer 06 house, garage and 28 Blender modules](AetherMecha/Environments/RefluxCity/OffTheClock/Authoring/TransferSix.blend) | `fc6f97b7` |
| [`5fc12834`](https://github.com/AeMecha/aethermecha/commit/5fc128346ad6cb136634830b8dfd0aed58954b84) | [Nightglass characters, four cameras and rendering presets](AetherMecha/Environments/RefluxCity/OffTheClock/Authoring/README.md) | `5fc12834` |
| [`19167c1f`](https://github.com/AeMecha/aethermecha/commit/19167c1f517f4076066f2ecd2acdbd0c599c43ba) | [Scene-linear originals, finished stills and continuity review](AetherMecha/Renders/RefluxCity/OffTheClock/Home/Review.md) | `checkpoints/off-the-clock-home` |

### Off the Clock · Residence refinement for Stage A review

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`0b2ae082`](https://github.com/AeMecha/aethermecha/commit/0b2ae08240008345c19a760cb18706af3146ba35) | [Blender set, domestic layer, four original prints, lights, service details and shutter](AetherMecha/Environments/RefluxCity/OffTheClock/Residence/Residence.blend) | `0b2ae082` |
| [`640ff749`](https://github.com/AeMecha/aethermecha/commit/640ff7491894bd5154a3b7be86be8d77d4f40269) | [Separate Unreal map, camera matches, reach, circulation and shutter tests](AetherMecha/Environments/RefluxCity/OffTheClock/Residence/README.md) | `640ff749` |
| [`0346c5bf`](https://github.com/AeMecha/aethermecha/commit/0346c5bfbd95acf3101f5543ae6f43acdc24391d) | [Path Tracer frames, EXRs and local comparison with 23f179cd](AetherMecha/Renders/RefluxCity/OffTheClock/Residence/Review.md) | `checkpoints/off-the-clock-residence` |

### Off the Clock · Stage B for review

The approved residence remains available at `checkpoints/off-the-clock-residence`. The new maps live alongside it.

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`504c7c9e`](https://github.com/AeMecha/aethermecha/commit/504c7c9ed85a7b51e5ecea0079f6133f069c11f3) | [Jay’s full groom and the original beanie on the coffee table](AetherMecha/Environments/RefluxCity/OffTheClock/Contacts/OffDuty.blend) | `504c7c9e` |
| [`1ed243d6`](https://github.com/AeMecha/aethermecha/commit/1ed243d6b4dfdc51c367f9416c3cd2e5677668db) | [Blender courier, bent guard, carton and work surfaces](AetherMecha/Environments/RefluxCity/OffTheClock/Contacts/Delivery.blend) | `1ed243d6` |
| [`0a40a5ea`](https://github.com/AeMecha/aethermecha/commit/0a40a5ea5712783e0e85bce833972062f76a399a) | [Sequencer impact, smoke, prop states and physical checks](AetherMecha/Environments/RefluxCity/OffTheClock/Contacts/README.md) | `0a40a5ea` |
| [`1f0b80d7`](https://github.com/AeMecha/aethermecha/commit/1f0b80d7eae25b0205708a343e93ab8f137fc2ed) | [Crash preview, Stage A continuity and Stage B Path Tracer comparisons](AetherMecha/Renders/RefluxCity/OffTheClock/Contacts/Review.md) | `checkpoints/off-the-clock-contacts` |

### Off the Clock · Stage C performance review

The three independent rehearsals continue from `cc73124f`. Stage D remains separate.

| Git revision | Improvement | Restore point |
| --- | --- | --- |
| [`d8945e2d`](https://github.com/AeMecha/aethermecha/commit/d8945e2db2d9343a319e9e4086e5bce37df77334) | [Incoming propeller recording and dialogue phonetics](AetherMecha/Environments/RefluxCity/OffTheClock/Performance/audio.py) | `d8945e2d` |
| [`f25665d3`](https://github.com/AeMecha/aethermecha/commit/f25665d3d6feb625e861dd31ed46b3d8688b9c54) | [Timed dialogue, delivery impact, room beds and shot list](AetherMecha/Environments/RefluxCity/OffTheClock/Performance/blocking.py) | `f25665d3` |
| [`b05dc39e`](https://github.com/AeMecha/aethermecha/commit/b05dc39e3b193dc8ebce3d89e599256a0b9f4c01) | [Jay, Ryder and prop animation with three editable Unreal sequences](AetherMecha/Environments/RefluxCity/OffTheClock/Performance/README.md) | `b05dc39e` |
| [`5310fa4a`](https://github.com/AeMecha/aethermecha/commit/5310fa4aa2c37a2a79fd6db296a2af29a777a7db) | [Review reels, six linear frames, Path Tracer comparison and sync checks](AetherMecha/Renders/RefluxCity/OffTheClock/Performance/Review.md) | `checkpoints/off-the-clock-performance` |

### Off the Clock · Four refinement passes

These build on `68a4a53f`. The original Stage C levels and reels remain in Performance. See the [rebuild guide](AetherMecha/Environments/RefluxCity/OffTheClock/Refinement/README.md) for the separate maps and final picture treatment.

| Git revision or tag | Improvement | Restore point |
| --- | --- | --- |
| [`acece075`](https://github.com/AeMecha/aethermecha/commit/acece07534adcb82e2b5c9b5eb5f9de223200a62) | [Jay’s hair, keys and diagnostic controls](AetherMecha/Renders/RefluxCity/OffTheClock/Refinement/Workshop_compare.jpg) | `checkpoints/off-the-clock-refinement-a` |
| [`0ff9d20c`](https://github.com/AeMecha/aethermecha/commit/0ff9d20cb0d0495ee86de5fcedc8b5ccd3ec0087) | [Impact, rise, foot plants, door and two new recordings](AetherMecha/Renders/RefluxCity/OffTheClock/Refinement/Delivery_compare.jpg) | `checkpoints/off-the-clock-refinement-b` |
| [`18b412d5`](https://github.com/AeMecha/aethermecha/commit/18b412d5fc5c80b206f9d5f5600b9f98b3b536ff) | [Carton, lid, two-part cheese transfer and bite](AetherMecha/Renders/RefluxCity/OffTheClock/Refinement/Supper_compare.jpg) | `checkpoints/off-the-clock-refinement-c` |
| [Pass D](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-refinement-d) | [Continuous 96.5-second film, switch grip, final balance and render checks](AetherMecha/Renders/RefluxCity/OffTheClock/Refinement/Review.md) | `checkpoints/off-the-clock-refinement-d` |
| [Performance polish](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-polish-v1) | [Dark brown groom, contact poses, transferred stride, drone and dinner timing, twelve clips and matched comparisons](AetherMecha/Renders/RefluxCity/OffTheClock/Polish/Review.md) | `checkpoints/off-the-clock-polish-v1` |
| [Identity and contacts](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-identity-v1) | [Cloud-based light-brown groom, revised dialogue, contact and impact checks, full cut and matched renders](AetherMecha/Renders/RefluxCity/OffTheClock/PerformanceV2/Review.md) | `checkpoints/off-the-clock-identity-v1` |
| [Naturalism trials](https://github.com/AeMecha/aethermecha/commit/0d4d72101cf77c1fc1e660cf61dd806d05ac70f7) | [Hand anatomy, localized groom, retargeted motion, food performance and real-time comparisons](AetherMecha/Environments/RefluxCity/OffTheClock/Naturalism/README.md) | `checkpoints/off-the-clock-naturalism-trials` |
| [Naturalism film](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-naturalism-v1) | [96.5-second cut, contact sheets, audio continuity and Path Tracer checks](AetherMecha/Renders/RefluxCity/OffTheClock/Naturalism/Review.md) | `checkpoints/off-the-clock-naturalism-v1` |

### Off the Clock · Evening

The branch `experiment/off-the-clock-evening` starts at [Naturalism](https://github.com/AeMecha/aethermecha/commit/8959d4cc). The [authoring guide](AetherMecha/Environments/RefluxCity/OffTheClock/Evening/README.md) lists the three maps and sequences.

| Pass | Review | Git reference |
|---|---|---|
| [A](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-evening-a) | [Workshop and diegetic music](AetherMecha/Renders/RefluxCity/OffTheClock/Evening/Workshop.mp4) | `checkpoints/off-the-clock-evening-a` |
| [B](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-evening-b) | [Drone and walk](AetherMecha/Renders/RefluxCity/OffTheClock/Evening/Delivery.mp4) | `checkpoints/off-the-clock-evening-b` |
| [C](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-evening-c) | [Carton, first bite and couch lighting](AetherMecha/Renders/RefluxCity/OffTheClock/Evening/Supper.mp4) | `checkpoints/off-the-clock-evening-c` |
| [D](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-evening-d) | [Integrated film and comparison reel](AetherMecha/Renders/RefluxCity/OffTheClock/Evening/Review.md) | `checkpoints/off-the-clock-evening-d` |

### Off the Clock · Foundry

The separate Foundry branch preserves Evening at `6d613897`. [Playback and authoring](AetherMecha/Environments/RefluxCity/OffTheClock/Foundry/README.md) lists the maps and retarget sources. Binary files require the second-drive LFS store.

| Checkpoint | Review | Tag |
|---|---|---|
| [Motion tests](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-foundry-trials) | [Six matched excerpts](AetherMecha/Renders/RefluxCity/OffTheClock/Foundry/Before_after.mp4) | `checkpoints/off-the-clock-foundry-trials` |
| [Integrated film](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-foundry-v1) | [96.5-second cut, evidence and remaining limitations](AetherMecha/Renders/RefluxCity/OffTheClock/Foundry/Review.md) | `checkpoints/off-the-clock-foundry-v1` |

### Off the Clock · Meridian

The [new scene branch](AetherMecha/Environments/RefluxCity/OffTheClock/Meridian/README.md) preserves Foundry at `6cd4ab19`. Each tag is independently recoverable with the second-drive LFS store.

| Revision | Review | Tag |
|---|---|---|
| [85efe5c0](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-meridian-a) | [Hardware under neutral and scene lighting](AetherMecha/Renders/RefluxCity/OffTheClock/Meridian/Controls.png) | `checkpoints/off-the-clock-meridian-a` |
| [fdfdd7cd](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-meridian-b) | [Hands, upper body and footwork](AetherMecha/Renders/RefluxCity/OffTheClock/Meridian/Neutral_performance.mp4) | `checkpoints/off-the-clock-meridian-b` |
| [7088bb33](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-meridian-c) | [Drone, one carton and return to the couch](AetherMecha/Renders/RefluxCity/OffTheClock/Meridian/Trials/SupperBack.mp4) | `checkpoints/off-the-clock-meridian-c` |
| [Final integration](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-meridian-d) | [96.5-second film and matched comparison](AetherMecha/Renders/RefluxCity/OffTheClock/Meridian/Review.md) | `checkpoints/off-the-clock-meridian-d` |

### Off the Clock · Aside

Meridian `800e65d1` remains the production reference. [Shot notes and reproduction](AetherMecha/Environments/RefluxCity/OffTheClock/Aside/README.md).

- [Reaction](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-aside-reply) · [Matched takes](AetherMecha/Renders/RefluxCity/OffTheClock/Aside/Reply.mp4) · The 57-frame Ryder insert begins at 00:14 in the comparison.
- [Alley](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-aside-alley) · [Doorway preview](AetherMecha/Renders/RefluxCity/OffTheClock/Aside/Alley.mp4) · Wind in the Delivery and Supper copies. Use 11e6d3eb for the workshop alone.

### Off the Clock · Accord

[Performance findings and review notes](AetherMecha/Environments/RefluxCity/OffTheClock/Accord/README.md) · Isolated copies from `5358e11a`. The original workshop take remains at `11e6d3eb`.

- [Reaction](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-accord-reaction) · [Matched 1080p takes](AetherMecha/Renders/RefluxCity/OffTheClock/Accord/Reply.mp4) · Compare 00:05 and 00:14. The jacket correctives are specific to these 57 frames.
- [Receipt](https://github.com/AeMecha/aethermecha/tree/checkpoints/off-the-clock-accord-receipt) · [Alley preview](AetherMecha/Renders/RefluxCity/OffTheClock/Accord/Alley.mp4) · The inverted display is shared by the Delivery and Supper copies. The workshop-only checkpoint is `0b5b9b77`.

* `checkpoints/off-the-clock-purchase-workshop` — [Ryder ratchet, clearance and matched comparison](AetherMecha/Environments/RefluxCity/OffTheClock/Purchase/README.md) on top of Accord.
* `checkpoints/off-the-clock-cinder-alley` — [Alley lighting, draft and loose papers](AetherMecha/Environments/RefluxCity/OffTheClock/Cinder/README.md) with Accord’s delivery display.
* `checkpoints/off-the-clock-latch-return` — [Carton pickup, control and shutter closure](AetherMecha/Environments/RefluxCity/OffTheClock/Latch/README.md) with five extra seconds in the standalone review.

### Off the Clock · Steer

* `checkpoints/off-the-clock-fulcrum-workshop` — [Staggered reach, braced palm and matched workshop print](AetherMecha/Environments/RefluxCity/OffTheClock/Fulcrum/README.md) from the Purchase comparison and Accord take.
* `checkpoints/off-the-clock-threshold-return` — [Carton flip, handoff, shutter tap and workshop return](AetherMecha/Environments/RefluxCity/OffTheClock/Threshold/README.md) with the separate 16-second edit.

### Off the Clock · Together

* `checkpoints/off-the-clock-tact-workshop` — [Lower supporting hand and pickup, steady truck display and seating sound](AetherMecha/Environments/RefluxCity/OffTheClock/Tact/README.md) with Fulcrum for comparison.
* `checkpoints/off-the-clock-sill-return` — [Continuous carton support and local hair response](AetherMecha/Environments/RefluxCity/OffTheClock/Sill/README.md) using Threshold's 16-second cut and audio.
* `checkpoints/off-the-clock-together-review` — [Complete 1080p review](AetherMecha/Renders/RefluxCity/OffTheClock/Together/Off_the_Clock_Review.mp4) · [Cut list, sources and checks](AetherMecha/Environments/RefluxCity/OffTheClock/Together/README.md). Separate 96.5-second print with the existing Meridian dinner.

### The Ruby · Azure Cloud

* `checkpoints/azure-cloud-after-hours-review` — [1080p bar review](AetherMecha/Renders/RefluxCity/TheRuby/RyderBar/AfterHours/Ryder_Azure_Cloud_After_Hours.mp4) · [Matched frames](AetherMecha/Renders/RefluxCity/TheRuby/RyderBar/AfterHours/Before_After.jpg) · [Unreal sources and checks](AetherMecha/Environments/RefluxCity/TheRuby/RyderBar/AfterHours/README.md). Ryder’s Off the Clock appearance, KiKi’s material pass and the original bar performance. Isolated from the feature on `d36c5fab`.

### Recording future work

Keep a separate commit for each independently reversible change. When a render passes review, record its tag here with the comparison, the review notes and any inherited limitations. Keep the previous tag available. Save new binary assets to the second-drive store before publishing their pointers.
