# Off the Clock · Ryder at the bench

[Matched motion](../../../../Renders/RefluxCity/OffTheClock/Accord/Reply.mp4) · [Face](../../../../Renders/RefluxCity/OffTheClock/Accord/Face.png) · [Shoulders and sleeve](../../../../Renders/RefluxCity/OffTheClock/Accord/Sleeve.png) · [Frame 545](../../../../Renders/RefluxCity/OffTheClock/Accord/Ryder.png)

The first nine seconds are the approved Aside performance from `11e6d3eb`, still current at `5358e11a`. The second nine seconds repeat the same passage with a new take. Watch 00:05 and 00:14. Both play movie frames 384–599 inclusive at 24 fps, starting mid-word. The comparison uses the existing locked 38.5 mm camera at f/4.5, Lumen, three temporal samples and the Meridian EXR finish. The contact sheets show native-resolution crops from the two renders.

In Unreal, open `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Accord/L_Workshop` and `LS_Workshop`, enable camera cuts and play from 384. Only frames 504–560 use Ryder Accord. A pair of visibility tracks switches back to the approved mesh and performance at frame 561. The existing production maps, shared skeleton and film remain intact. For the prior reaction open the same pair in Aside. This review has no new episode master.

## What changed and why

**Blocking.** The error was in the direction of the authored glance. At frame 528 Jay is behind Ryder's left shoulder, almost level with his eyes. In the revised world pose the eye centres are at (20.09, −56.02, 119.81) and (257.03, 2.21, 120.52) cm respectively, 2.44 m apart. Using the neutral forward direction of both eye bones and the saved Unreal poses, the original glance missed Jay by 176.38° at that frame. The new error is 0.40°. The head reaches 73° in the local bearing convention, with the eyes supplying the remaining turn toward 104°. The pupils and highlights move while the whites follow the head. The angle measures bone aim. It cannot establish how convincingly the pupils read through tinted lenses.

**Performance.** Ryder starts occupied with the rig. He exhales into the blink, the braced shoulders settle unevenly by about 1 and 1.9 cm, and his eyes lead the rotation and find the work again ahead of his head. The chest, collarbones, neck, skull and eyes use separate timing. The brief full turn during the break after “Yeah” costs a few frames of facial visibility. The amused corner of the mouth comes back into view on “your problem.” Different onset, hold and release times break up the old regular transitions. This is still an authored 24 fps performance. Both wrist position deltas stayed under 0.001 cm when read back from Unreal.

**Clothing.** The dark fragments were partly the chest pocket, bindings and stitching projecting through the upper sleeve. The original jacket has 51,622 vertices, linear skinning and no dedicated pose correctives. The elbow solve brought the sleeve across the trim as the hands stayed at work. Changing that solve helped, but contact remained in every tested frame. The isolated copy redistributes weights on 12,422 shell vertices and seven trim pieces. Nine additional morphs allow the front of the jacket to compress and the upper sleeve to fold around it. The pocket hardware follows the same deformation.

| Near sleeve against eight chest and trim pieces | Frames with crossings out of 57 | Edge hits summed across frames |
|---|---:|---:|
| Approved | 57 | 40,604 |
| New motion on the old jacket | 57 | 14,065 |
| New motion, weights and drape | 0 | 0 |

[Clearance test](seamtest.py) · [Per-frame data](Clearance.json). This is a bidirectional edge test on the selected near upper sleeve before engine compression. It excludes the rest of the garment, subframes and some decorative piping. The deeper shadow at the near shoulder remains visible. The result does not guarantee collision-free cloth in other actions. Leave the nine Act_Sleeve curves at zero outside this take.

**Face and beard.** The Blender armature has 91 bones. The original has 64 expression targets and relies on shapes for the jaw. The beard uses short, head-weighted mesh tufts. Uniform tips and a hard transition in the underlying face color both contributed to the cutout edge. The duplicate preserves inherited expression deltas, varies tuft lengths along the boundary, and adds six controls for cheek and lip release, chin, lower lids and independent brows. The new shapes carry beard tufts with their roots. The original speech track remains the timing reference. The local materials soften the stubble boundary and add subtle orbital, cheek, nose and mouth color variation. This is surface shading. It adds no new facial anatomy or individual hair simulation.

**Remaining issues.** The temple hairline has a small angular notch, and the sideburn and moustache still read as drawn shapes in profile. The near lens and teeth occasionally catch a sharp cyan glint. The orange yoke still kinks near the far shoulder. Those are visible in the crops. No change to exposure, framing, lens tint, haircut or lighting was used to disguise them. For reuse, test the six facial controls on other phonemes and the sleeve fit in a different arm pose before considering a wider rollout.

## Evidence and rebuild

[Blender inventory](Blender.json) · [Original Unreal bindings](UE.json) · [Fitting](Fitting.json) · [Authored timing](Sightlines.json) · [Engine pose results](EngineCheck.json) · [Reopened sequences](Reopened.json) · [Decoded comparison](Validation.json)

The A/B movie has 432 frames at 1920 × 1080. Of the 216 frame pairs, 159 are pixel-identical after decoding. Exactly the 57 frames of the reaction differ. The AAC stream was copied directly from Aside. The stream hash matches, and correlation against the 48 kHz reference found zero sample offset.

The isolated Blender file and FBX are SK_Ryder_Accord. The imported mesh retains Rig_Ryder and has 79 morphs. The original 52 bone tracks and 21 float curves are extended with 15 morph curves on the local take. Only the new actor uses the three local face, fiber and mouth material instances.

Run from this directory on the authoring workstation. Restore LFS locally. The review expects the Aside render cache including head, tail, ryder, WorkshopReaction EXRs and Ryder.json.gz. Regenerate these with the [Aside recipe](../Aside/README.md) if needed. The Python environment uses NumPy, SciPy, Pillow, OpenEXR, trimesh and Embree. The scratch directory is Saved/MovieRenders/Accord. The maps, mesh, animation and review images are versioned independently of scratch.

```bash
export PYTHONPATH=/tmp/condenser-slice
py=/home/jasonr/development/ComfyUI/.venv/bin/python
k=../../NightTransit/Panorama/Authoring/KiKi
bash editor.sh motion_jobs.py
blender -b "$k/SK_Ryder_KiKi.blend" --python-exit-code 1 --python anatomy.py
"$py" act.py
"$py" drape.py
blender -b "$k/SK_Ryder_KiKi.blend" --python-exit-code 1 --python shape.py
bash recheck.sh WorkshopReaction
"$py" seamtest.py
"$py" compare.py
"$py" diagnostics.py
bash editor.sh verify.py
"$py" confirm.py
"$py" check.py
```

## Alley continuity

[Alley preview](../../../../Renders/RefluxCity/OffTheClock/Accord/Alley.mp4) · [Receipt close-up](../../../../Renders/RefluxCity/OffTheClock/Accord/Receipt.png)

The 16-second, 1280 × 720 preview covers movie seconds 49–65. The screen is clearest at 00:04. In the Accord folder, open L_Delivery with LS_Delivery from local frame 288, then L_Supper with LS_Supper from frame 0. The correction applies throughout both complete sequences, including views outside the preview. Use checkpoint `0b5b9b77` for just the Ryder benchmark and Aside for the previous alley.

The courier uses a separate emissive insert for its lettering and separator. [invert.py](invert.py) turns the entire insert 180° around the panel normal through its centre at local Z = −24 mm. The existing casing, screen backing, glass and mounting remain in place. [receipt.py](receipt.py) changes only the Receipt mesh in the two copied levels. The same insert follows the original drone animation continuously. There is no added cut, hold or sound.

The geometry test checks panel bounds and recovers each original vertex with a second half-turn. The Unreal import retained the original triangle count and material assignments. The editor reopened both scenes, checked the assigned mesh and compared track types, section ranges, channel times and values against Aside. The review uses new MRQ frames for Delivery 323–443 and Supper 0–201, with 61 original surrounding frames. A separate 18-frame check covered the impact. The alley preview copies the original wind-inclusive Aside AAC stream. Both comparisons pass bitstream and sync checks.

For a combined rebuild, run these steps after diagnostics.py and before verify.py. Keep the previous Meridian DeliveryReview and SupperReview EXR caches for the adjacent frames. To review the saved maps or videos, the authoring caches are unnecessary.

```bash
blender -b --factory-startup --python-exit-code 1 --python invert.py
bash editor.sh receipt.py
"$py" mrq.py DeliveryBounce DeliverySign SupperSign
"$py" alley.py
```
