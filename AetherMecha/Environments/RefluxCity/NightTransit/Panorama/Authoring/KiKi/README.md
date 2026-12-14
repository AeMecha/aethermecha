# Night Transit · KiKi performance benchmark

[Review and video](../../../../../../Renders/RefluxCity/NightTransit/UpperLine/KiKi/Review.md) · [Jay master](SK_Jay_KiKi.blend) · [Ryder master](SK_Ryder_KiKi.blend)

This isolated take branches from the Cast study at `58434d40`. Only KiKi folders contain work for this pass. Open the matching level and Level Sequence in Unreal 5.8.4 under the following folder.

    /Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/KiKi

| Map | Sequence | Frames at 24 fps | Use |
| --- | --- | --- | --- |
| L_Coach | LS_Coach | 716 through 921 | Play the new performances or inspect 786 and 826. The MP4 contains the original synchronized mix. |
| L_Study | LS_Study | 0 through 5 | Neutral studio. Jay first, then Ryder, each at 0°, 42° and 90°. |

Open the sibling Cast maps to return to the preceding study. This take keeps the previous camera cuts, lighting, carriage and clothing. Neither the master episode nor its characters depend on the KiKi assets.

## What changed

[CGWORLD's account of Orange's facial rigs](https://cgworld.jp/article/202304-triguns1.html) informed the decision to review mouth motion and head silhouette together across angles. The [animation team's discussion of dialogue timing](https://cgworld.jp/article/202304-triguns2.html) informed the use of recorded speech, brows and listener reactions as separate timing cues. In Ryder's case, the glasses and beard leave a small space to read expression. Lifting the inner brow away from the frame and keeping the moustache attached to the moving lip had more impact than giving him a larger smile.

| Existing capability | Local intervention |
| --- | --- |
| The source performances use five vowel curves, mouth lift, a blink, eye smile and two brow shapes. The meshes have a broader library of 54 shapes, including unilateral lid closures. | Retain all 54 shapes. Add 10 corrective shapes on each copy. The new performance writes 21 curves, including an inactive legacy mouth lift to avoid doubling the smile. |
| Vowels combine jaw opening and lip movement. A mouth close exists, but the old take has no dedicated lip compression. | Combine Close with Press at B and M. Jaw controls travel independently, Purse narrows and projects the lips, Labial brings the lower lip back for F. Vowel blends supply spread. |
| A single mouth lift cannot carry a suppressed, uneven smile into the cheek. | Separate corner, cheek and arch controls per side. The six vertices in each beard tuft share a root displacement for the new controls. Older expressions retain their original deltas. |
| Lid articulation, squint, eye rotations and head bones already exist. | Keep those controls. Shape the lids around Ryder's eyes, soften the brow angle and adjust the cheeks, bridge and dental arc. Blinks, gaze shifts, neck rotation and chest movement have separate timing. |
| Both actors sit in the moving coach. | Preserve planted hips and source arm and hand motion. Place the breathing and weight accents in chest and neck rotation. Neoma looks toward the window and Harlan eases his head down, using local copies of their looped animation. |

[Facial sculpt](sculpt.py) · [Surface setup](surfaces.py) · [Speech and acting score](beats.py) · [Animation and binding](take.py)

Both actors share the skin and iris material approach. Subtle cheek warmth and lip color sit over the existing textures. The iris has upper shadow, rim and lower reflected light, with separate catchlight geometry and controlled surface reflection. Ryder's sides, crop and brows shift toward light brown with deeper beard fibers. His glasses keep a reduced amber tint and softer specular response. Jay retains the under-cap groom and grouping with lower strand specularity. The mouth interiors share a darker, warmer treatment.

## Validation

- [Import inventory](Imported.json) records the meshes before local skeleton assignment. [Blender inspection](RestPose.json) found identical rest matrices and parenting for 91 bones per actor. The lip seam was sampled on all 206 poses per face. Marked closures overlap by about 0.33–0.34 mm at the center. This measurement does not certify contact everywhere on the lip.
- [Unreal reload](Validation.json) resolved 88 bindings and matched the reference's 13 camera sections. All 64 morphs are registered on each local skeleton. The ten new names are absent from the original skeletons. The highest difference between the saved keys and the intended values was 0.00000003. The clip retains the source time origin and an extra end key outside the test. Only the selected range is reviewed.
- The hips stayed planted in the sampled poses. Head excursions from the initial angle reached 12.4° for Jay and 10.5° for Ryder. Neither hand moved more than 1.3 mm between successive sampled poses in the skeletal component. The camera shows no obvious collar or shoulder clipping. Most of the hands are out of frame.
- [Playback](Playback.json) checks the mix against RecordedExchange.wav at a carriage offset of 49 frames. Correlation peaked at zero lag for each of the nine windows at 24 kHz. Both full review files carry the same AAC payload as Cast. This verifies timeline alignment. Lip timing was separately authored and reviewed against the sound, including the closures, the rounded W and the release of “life.”
- [Motion scan](Performance.json) found 206 finite linear frames with no identical consecutive thumbnails. The two largest image changes fall on the intended cuts at 798 and 882. The 1,600 × 900 Lumen motion job used 1 × 5 samples. [Still metadata](Print.json) matches the old camera, size and sample settings for all six inspection angles and frame 826. Path Tracer used 2 × 12 samples for portraits, 2 × 32 for the 55 mm reaction and 2 × 40 for the 39 mm two-shot. The standard Warmth print factors remain 0.80 for motion and 0.85 for stills.
- Unreal logged incomplete bind poses followed by valid poses on import. Some unattended authoring sessions faulted during Python shutdown after saving. The final independent reload, curve checks and binding validation exited cleanly. The two-shot process ended during shutdown after Movie Render Queue reported completion. Its EXR passed pixel and camera checks and was inspected visually.

## Reproduce the review

Use the existing assets from this directory. The Python steps require NumPy, OpenCV, OpenEXR, SciPy, Pillow and FFmpeg with DM Mono and Space Grotesk installed. The scripts share the prior Warmth and Undercurrent print modules.

    bash run.sh validate.py
    bash run.sh Lines PairPath ReactionPath FacePath
    python3 motion.py
    python3 deliver.py --movies
    python3 deliver.py
    python3 playback.py
    python3 archive.py

The archive contains the original linear frames in three tar files under Linear/Reel. To develop without rendering again, extract those into an empty UnrealProjects/AetherMecha/Saved/MovieRenders/KiKi folder. Use the Python commands above through playback.py. The stills developer reads the saved Linear files when the scratch EXRs are absent.

To author from scratch on a disposable copy, start with the Cast checkpoint and the KiKi scripts. Run sculpt.py and inspect_mesh.py with Blender 5.3 in background mode, then use run.sh with import_cast.py, surfaces.py and take.py in that order. The latter registers the new controls on local skeleton copies. The original skeletons remain valid for earlier scenes.
