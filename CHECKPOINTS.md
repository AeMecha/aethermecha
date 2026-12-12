# AetherMecha checkpoints

The working copy on this workstation starts at `/mnt/MECHA`. Open the Unreal project in `UnrealProjects/AetherMecha`. Its sibling `AetherMecha` holds the authoring scripts, character sources, references, audio and renders. Git tracks those two trees together. The engine, build products and Unreal caches are excluded.

GitHub holds the Git history, text sources and LFS pointers. The binary contents and a mirror of the named checkpoints are on the separate OS NVMe at `/home/jasonr/Documents/AetherMecha-Backups/CheckpointAssets.git`. Keep that directory, including its `lfs/objects` folder. Restoring the assets on another machine requires a copy of this directory. The project still uses its installed UE 5.8 toolchain. The Night Transit source dialogue and score are backed up in `AetherMecha/Audio/NightTransit`. Its authoring script expects those filenames in `~/Downloads`. Other authoring scripts also refer to external downloads, tools and model caches by workstation-specific paths.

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
