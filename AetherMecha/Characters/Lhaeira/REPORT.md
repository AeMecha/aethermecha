# Lhaeira

Open `Lhaeira.blend` to edit the character. In the AetherMecha Unreal project, open `/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira` in the Skeletal Mesh Editor. The facial controls are available in Morph Target Preview. The VRM and FBX interchange files are in `Exports/`.

## Previews

[Lhaeira portrait](Renders/Lhaeira_Portrait.png) · [Unreal GPU capture](Renders/Unreal_Portrait.png) · [Character sheet](Renders/Lhaeira_Character_Sheet.jpg) · [Likeness study](Renders/LikenessStudy.jpg) · [Reopened VRM pose tests](Renders/Lhaeira_Deformation.jpg)

[Front](Renders/Front.png) · [Profile](Renders/Profile.png) · [Back](Renders/Back.png) · [Face](Renders/Face.png) · [Hand](Renders/Hand.png) · [Pendant](Renders/Pendant.png)

## Source and artistic decisions

The handoff supplied the canonical forest portrait and modeling sheet. With approval to choose a project VRM, I used the VRoid Project’s `HairSample_Female` from The Ruby cast archive. Its embedded source metadata identifies the base as CC0. The original is preserved in `Base/`. The handoff contained no editable VRoid Studio project. Blender is the editable master for this character. The derivative VRM identifies AetherMecha as the author and uses the explicitly licensed user setting.

The portrait guided the tapered jaw, narrowed red eyes, exposed pointed ears, silver lobe studs, black-burgundy hair, bare neck, crescent pendant and layered oxblood costume. The original facial mesh, expression keys and rig remain editable. The two silver canines use the original upper dentition. Each of the ten nail plates is separately fitted and skinned. The antique-bronze chain, opposing crescents, bead, pink diamond setting and pointed drop are separate geometry.

The back closure, overlapping skirt tails and strapped dark boots are provisional interpretations. The long hair uses individually weighted locks. The cloth uses woven geometric embroidery in place of the portrait’s fine lace. Those choices make the silhouette and ornament simpler than the illustration, especially in a profile close-up.

## Runtime and material checks

| Measure | Result |
| --- | --- |
| VRM version | 0.0, matching the project base |
| VRM geometry | 145,746 triangles, two skinned meshes, 22 material primitives |
| Rig | 143 bones, 54 mapped VRM humanoid bones |
| VRM face | 56 shape keys, 15 expression groups |
| Unreal face | 55 imported morph targets. The source neutral-eye key is redundant with the rest face. |
| Unreal material layout | 22 sections and 22 material instances, using three master materials |
| Textures | 16 PNG maps including separate 2048-pixel face and body color and vein atlases |
| Secondary motion | Five custom VRM hair spring chains and two overskirt spring chains |

The VRM embeds the texture maps and uses standard glTF metallic/roughness shading. The Blender materials and Unreal instances use the same authored maps. `MI_LH_Face` and `MI_LH_Body` each expose `VeinIntensity`, initially 0.13. The fangs have a local reflection fill so that polished metal reads inside the mouth. The in-engine portrait was captured from the saved project asset on Vulkan after its materials and textures compiled.

The VRM was reopened in an empty Blender scene. The checks exercised bilateral and individual blinks, gaze, A/I/U/E/O, joy, anger and sorrow. Inspection poses covered relaxed standing, head turns in both directions, an arm lift, a forward stride, extended fingers and a grasp. Both closed-mouth canine tips sat about 4.1 mm behind the outer lip surface. Both were visible to a front ray in the open A vowel. The five sung vowel shapes use the original lip movement around the polished canines. On the dressed mesh, the covered feet end inside the gaiters so flexing the toes cannot expose skin. Each silver nail projects 1.45 mm past its measured fingertip. The largest measured nail drift during the grasp was under 0.001 mm.

Both skin atlases were baked from the same branching field. Across 38 matching face/body edges, active mask samples differed by an average of 0.016 on a 0–1 scale. Local texel differences remain, especially along hand UV islands. The emission is deliberately faint. Unreal separately reloaded every material assignment and verified metallic, roughness, texture and vein parameters. A skeletal mesh component exercised the blink and all five visemes. [VRM measurements](Renders/VRM_checks.json) · [Unreal measurements](Renders/Unreal_checks.json) · [UV seam measurements](Renders/Vein_seams.json)

## Production limits

This is a single-LOD close-up asset. Hair and garment motion in Unreal currently follow the skeleton. FBX does not carry VRM spring simulation, and this delivery includes no Unreal cloth or hair physics setup. The hanging panels and temple locks can overlap in poses beyond the tested range, especially a deep crouch or large head turn. Inspect them against each final shot’s animation. The project asset can be placed in Sequencer and animated using its own skeleton and morph targets.

## Rebuilding

Run `Scripts/rebuild.sh` on the authoring workstation to regenerate the master, exports, skin maps, inspection renders and Unreal packages. It looks for Blender 5.3, the Blender VRM extension 4.10.5, Python with NumPy, SciPy, Pillow and OpenCV, and the Unreal 5.8.4 editor with Python scripting. The script accepts `BLENDER_BIN`, `TEXTURE_PYTHON`, `UE_EDITOR_CMD`, `AETHERMECHA_PROJECT` and `LHAEIRA_WORK` environment overrides. The GPU proof uses Unreal’s bundled AutomationUtils plugin for the commandlet session. [Blender VRM extension release](https://github.com/saturday06/VRM-Addon-for-Blender/releases/tag/v4.10.5)
