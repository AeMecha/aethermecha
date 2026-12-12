# AetherMecha studio

Open **AetherMecha — Unreal Studio** from the KDE application menu. The editor starts in **L_RefluxCity_TheRuby** on the MECHA NVMe. Press **Play** to start in Jay’s room. This MECHA project is the working copy. The earlier project in Documents is a snapshot from before studio setup.

## First creative session

1. In the Outliner, expand **01 Jays Room**, **02 Machine Shop** or **03 The Ruby**. Select **Bunk frame** or **Workbench top** and press **F** in the viewport to frame it. Hold the right mouse button and use **WASD** to fly the editor camera.
2. Use **W**, **E** and **R** for the Move, Rotate and Scale tools. **Alt-drag** a translation arrow to duplicate a selected mesh. To add a fresh cube, use the toolbar **Add → Shapes → Cube**. A default cube is 100 cm per side. Keep the central aisle and the two door openings clear.
3. Select **Bunk amber lamp**, **Machinist task light** or **Entry crosslight**. In Details, change **Intensity**, **Light Color** or **Attenuation Radius** and watch the viewport. The **Reflux exposure** volume adjusts exposure across the entire blockout.
4. Press **Play** and click in the viewport. **WASD** moves, the mouse turns, and **Space** jumps. Walk straight from the bed through both doorways to the dance floor. **Esc** returns to editing. Changes made during Play belong to the temporary play session.
5. Use **Ctrl+S** to save the current level or **File → Save All** for new materials and sequences. Try adding a shelf in the bunk room, turn its lamp toward it, then walk back in to judge the silhouette.
6. To reopen the map, use **Ctrl+Space** for the Content Drawer and search for **L_RefluxCity_TheRuby**. The original template map is **/Game/ThirdPerson/Lvl_ThirdPerson**.

The Ruby’s house track starts with Play. **ATT_TheRuby_Hall** holds the music at full volume throughout the hall, including the stage behind the DJ, the bar and the gallery. The mix fades along the entrance passage into the machine shop and Jay’s room.

Open **LS_TheRuby_SoundAndLight** in Sequencer for the soundtrack, five beat-driven fixtures and five red accent fixtures. The four **Ruby crest** markers cue the red wash across the floor, stage, gallery and bar. The **White strobes - song dynamics** track follows the full recording. Four fixtures trade accents on the measured kicks, with sparse flashes in the bridges and stronger pulses in the loud passages. **House image reel - eight beat changes** switches the three large screens. Their five pictures live in **Textures/TheRuby/SignalWall**. The **LED columns** and **LED cell gap** parameters on **M_Ruby_SignalWall** set the wall’s pixel resolution and the space between emitters. The house setting is 160 × 90 cells per screen. The **Neon rope and ruby glass** track drives the color and intensity of the floor trim. **MI_TheRuby_FloorNeon** controls the tube brightness. The light functions confine the show to the hall. **M_TheRuby_RollingFog** controls the density of the drifting floor fog. Two spotlights project the rotating **M_TheRuby_TurbineGobo** pattern. Four moving prism lights on the **Moving fan lights** rig cross over the floor in four-beat phrases. The **Follow spots - chase and projection clock** track drives their visible shafts in time with the pools of light.

In the Outliner, **03 The Ruby → 10 Crowd and projection** contains 66 floor dancers, 14 gallery patrons, 12 bar patrons, the house DJ and four corner holograms. Six of the eight off-shift miners occupy stools at the counter. Two dance on the floor. Two miners are fully bald. Five wear scalp-fitted hair meshes from **AnimeCast/Miners/Grooms**, including a silver horseshoe, a receding copper cut and a swept-back silver style. The eighth keeps his dark forelock. The hair follows each performer’s head bone. The gallery patrons face the floor, and the DJ stands on a steel riser behind the console. The three bareheaded miner models live in **AnimeCast/Miners**, and their seated conversation and listening animations live in **AnimeCast/Miners/Bar**. Their workwear and face texture sources are in the external **Environments/RefluxCity/TheRuby/MinerCrew** folder. **House choreography - soundtrack beat grid** reads the house sequence clock. Its **Beat Times** array follows the recorded kick and its **Cast** entries pair each performer with a dance phrase or seated idle and an individual starting beat. The choreography uses both full-time and half-time accents. Rue dances Vega’s eight-second phrase five beats later.

### The Ruby’s VRoid cast

The 42 women on the floor, in the gallery and at the bar, and the four corner holograms use the five complete VRoid avatars in **Characters/TheRuby/AnimeCast/VRoid**. Rue and Sol use Sample1, Nia uses Sample2, Vega uses Sample3, Inez and Lune use Sample4, and Aster and Sable use HairSample. Each head, neck and body shares its source avatar’s native skeleton. Each source folder contains the mesh, three levels of detail, and its retargeted dance clips in **Dances**. The conductor keeps each performer’s original beat offset.

The five wardrobe silhouettes pair a halter top, keyhole tank or halter romper with dark denim, a tiered skirt or slim disco trousers as appropriate. All five rigs wear fitted biker boots. The face and body share their native armature. The eight palettes in **VRoid/Materials** control the dark fabrics and hardware, and the skin atlases carry the Ruby, drive-ring and chevron tattoos. Editable FBXs and atlases are under `/mnt/MECHA/AetherMecha/Environments/RefluxCity/TheRuby/VRoidCast`. Its **ClubWardrobe/Sources.json** identifies the free clothing, artists and alterations. [Wardrobe credits](Content/Movies/TheRuby_Wardrobe_Credits.txt).

The eight skinned outfits and their editable material instances live in **Characters/TheRuby/Wardrobe**. Each outfit includes fitted straps and hardware, a painted garment texture and a packed roughness, metal and skin mask. The dyed hair and head materials can be assigned independently. **Characters/TheRuby/Choreography** holds the eight retimed animation loops. Their four source performances and four underlying character rigs come from Microsoft Rocketbox. The external **Environments/RefluxCity/TheRuby** source folder contains the wardrobe artwork and the Rocketbox sources with their MIT license. [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox)

The regular cast uses 16 character identities. The men’s head materials are in **AnimeCast/Materials**. The women’s face and hair atlases are in their source folders under **AnimeCast/VRoid**. The four projection outfits and portraits use **VRoid/Materials/M_Ruby_VRoidProjection**. Their **Image density** and **Phosphor gain** parameters control transparency and brightness. Each unit’s **Scan phase** offsets the travelling cyan band across its face and stagewear. **M_Ruby_ProjectionAir** draws the blue lens, light shafts and rising flecks at each plinth. Its **Air brightness** parameter controls their intensity. The 17.5-second effect preview is at `/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/TheRuby_BlueProjections.mp4`. On Unit 04, the costume, face, echo image, and projector rings share a fault clock. The house show drives it during gameplay. The **Unit 04 - service override and relock** track in Jay’s sequence times the signal breaks for the repair shots. Editable portrait atlases and the VRoid Project source credits are in the external **Environments/RefluxCity/TheRuby/CastFaces** folder.

The machine shop’s labeled server racks, oscilloscope benches, cable tray and removable floor grates are grouped under **02 Machine Shop → Commissioned equipment**.

The original playable blockout is **L_RefluxCity_Blockout**.

### Jay at Unit 04

From the machine shop, enter The Ruby and turn toward the bar at the near corner of the dance floor. Press **E** beside Jay’s workstation to play his 18.5-second repair scene. The sequence returns you to your character and can be replayed. Open **LS_TheRuby_JayRepair** in Sequencer to adjust the six shots, focus distances, dialogue and performance. The separate **LS_TheRuby_AfterHours** camera edit opens at the terminal and follows the route to the floor, projections, DJ, bar and gallery. The finished 52-second stereo film is at `/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/TheRuby_AfterHours.mp4`. **LS_TheRuby_NightShift** is the updated 72-second edit. It opens with Jay’s repair and follows the maintenance relay, dance floor, corner projection, raised DJ booth, off-shift miners and image screens. Its stereo film is `/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/TheRuby_NightShift.mp4`. **LS_TheRuby_Phosphor** opens with the full repair, then follows the dancers, DJ and pixel walls entirely from the floor. Its 60-second stereo export is `/mnt/MECHA/AetherMecha/Renders/RefluxCity/TheRuby/TheRuby_Phosphor.mp4`. The 43-second cast review, `TheRuby_OffTheClock.mp4`, is in the same folder. It opens with Jay’s repair, cuts to Rue at 18.5 seconds and reaches the miners at 26 seconds.

**Characters/Jay/Portrait/SK_Jay_Scene01** combines the frontal character study with the cheeks, jaw and ears from Jay’s detailed model. The mesh has separate hair locks and eight speech shapes. **A_Jay_Scene01** combines the repair motion and facial performance. **SW_Jay_Scene01** plays the full 13.21-second take from `Jay_scene_1.ogg` at frame 60. The decoded WAV, transcript and mouth cues are in `/mnt/MECHA/AetherMecha/Audio/Jay`. Face texture sources are in `/mnt/MECHA/AetherMecha/Characters/Jay/Portrait`. The opening camera faces the bent-glass Reflux City sign on the gallery wall. The hall haze and its pinspots are grouped under **03 The Ruby / 12 Atmosphere** in the Outliner.

The Blender handoff is `/home/jasonr/Documents/AetherMecha/Jay/SK_Jay_Scene01.blend`, with packed textures, the armature and eight speech shape keys. The workbench pairs **SM_Unit04_OLEDDock** with **SM_Unit04_OLEDTablet**. The **Unit 04 - transparent OLED keyboard** actor tracks Jay’s fingertips in both the repair loop and the cinematic. The glass, key display and phosphor scope materials are in **Materials/TheRuby/Unit04**. Source texture maps are in `/mnt/MECHA/AetherMecha/Environments/RefluxCity/TheRuby/Unit04Terminal`.

For another recording, export mouth cues as JSON with Rhubarb. In Unreal’s Python console, add the project’s `Scripts` directory to `sys.path`, then call `bake_jay_dialogue.bake_dialogue(cue_file, source, destination, start_seconds)` after importing the module. Use **A_Jay_TerminalRepair** as the source and a new asset path for the destination. In Sequencer, assign the resulting animation and place the replacement audio at the same offset from the animation section start.

## Launch, build and debug

Run these from the project directory.

```bash
cd /mnt/MECHA/UnrealProjects/AetherMecha
./Scripts/launch.sh
./Scripts/build.sh
./Scripts/generate-ide.sh
code AetherMecha.code-workspace
./Scripts/diagnose.sh
./Scripts/clean.sh
```

The engine-only KDE entry is **Unreal Engine 5.8**. Its terminal equivalent is `env SDL_VIDEODRIVER=x11 /mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor`. The studio launcher passes this project's descriptor, uses XWayland and selects its cache and editing settings.

Builds use Epic's installed Linux **Development Editor** target, UBT, the bundled .NET SDK and the v26 Rocky Linux 8 Clang sysroot. Project code is in `Source/AetherMecha`. Add native classes from the editor’s **Tools → New C++ Class**. Close this project's editor before a full rebuild, then relaunch. Blueprints can subclass native types or reference template assets directly.

After adding C++ files or modules, rerun `./Scripts/generate-ide.sh`. Open the generated **.code-workspace** in VS Code. The AetherMecha folder's C/C++ configuration uses Epic's compiler and compile-command database. In **Run and Debug**, choose **AetherMecha Development Editor (LLDB)** and press **F5**. Set a breakpoint in `AAetherMechaCharacter::SetupPlayerInputComponent`, then press Play. Optimized Development builds can initially stop on an inlined engine helper. The caller is shown in the stack. For the distribution's command-line LLDB, start with `DEBUGINFOD_URLS='' lldb -O 'settings set symbols.load-on-demand true' -O 'settings set target.preload-symbols false'` to use local symbols.

`clean.sh` lists the specific module products and the project's `Intermediate/Build` directory. Close project editors and builds, inspect the list, and pass `--confirm` to remove them. Rebuild afterward. `diagnose.sh` prints versions, Vulkan devices, storage and project checks and exits nonzero on a failed check.

## Creative files

| Location | Contents |
|---|---|
| `Content/AetherMecha/Environments/RefluxCity` | The explorable level and space for MaintenanceRoom, MachineShop, TheRuby and UndergroundRailway. SurfaceWorld is a sibling of RefluxCity. |
| `Content/AetherMecha/Cinematics/RefluxCity` | LS_ShopArrival and the two Movie Render Queue presets. |
| `Content/AetherMecha/Materials` | Deck, iron and panel material instances. Edit an instance to adjust its tones across the level. |
| `Content/AetherMecha/Characters` | Jay, Lhaeira and The Ruby’s patrons. Approved identity references go in the external References folders before importing rigs, materials, poses and costumes. |
| `Content/AetherMecha` | Architecture, Props, Textures, Animations, Lighting, Audio, Blueprints, UI, VFX and Experimental. |
| `/mnt/MECHA/AetherMecha` | Reusable source assets in Characters, Environments and Audio, approved References, and Renders. |
| `/mnt/MECHA/UnrealCache/AetherMecha/Zen` | Local Zen derived data, including compiled shaders. The compiler's working files are under the project's Intermediate/Shaders. The C++ build accelerator uses the sibling UBA cache, selected in Saved/UnrealBuildTool/BuildConfiguration.xml. |

Use short, descriptive asset names such as `SM_Shop_Workbench`, `MI_Reflux_Iron`, `T_Workbench_Normal`, `BP_ServerCabinet`, `SK_Lhaeira`, `ABP_Jay`, `LS_ShopArrival` and `L_RefluxCity_Blockout`. Import and move assets inside the Content Browser so Unreal can update references. Reserve `Experimental` for studies and unapproved designs.

## Light and render

Interactive editing uses Vulkan SM6, Nanite support, software Lumen, Virtual Shadow Maps and TSR. The studio launcher starts shadows, reflections, effects, global illumination and textures at **Epic** on this workstation. Epic shadow quality sets the volumetric fog grid to 6-pixel cells and 144 depth slices. Viewport **Settings → Engine Scalability Settings** adjusts quality during a session. Hardware ray tracing is off. Path tracing would require a separate ray-tracing-enabled configuration, shader recompilation and Vulkan support verification.

Double-click **LS_ShopArrival** while the Reflux level is open. Scrub the three-second camera move, expand **Shop camera → Transform** and move its keys to change the shot. For a new shot, add a Cine Camera Actor and a Camera Cuts track in Sequencer. Use **Window → Cinematics → Movie Render Queue**, add the sequence, choose its level and load one of the saved settings presets. Click **Render (Local)**.

| Preset | Output | Sampling and color |
|---|---|---|
| MRQ_Review1080_24 | 1920 × 1080, 24 fps, PNG | 1 spatial × 1 temporal sample, engine tone curve. Use for framing, pacing and lighting reviews. |
| MRQ_Master2160_24 | 3840 × 2160, 24 fps, EXR | 1 spatial × 8 temporal samples, cinematic scalability, tone curve disabled for linear compositing. Apply a matching display transform in post. |

Both presets warm up the renderer and write numbered frames beneath `/mnt/MECHA/AetherMecha/Renders/RefluxCity/{sequence_name}`, with a separate version directory for each render. The sequence and both presets use 24 fps. For a 30 fps deliverable, duplicate the sequence and preset, set the Sequencer display rate and MRQ Output rate to 30, then check cut timing. Adjust **Motion Blur Amount** on the camera or post-process volume for the shot. A value around 0.5 is a starting point for a half-frame exposure. Use a nonzero shutter interval for multiple temporal samples. For a deliberately sharp still, use a single temporal sample or accumulate spatial samples. Review VRAM at 4K before adding large textures or dense foliage.

Sequencer, MRQ, Control Rig, Full Body IK, IK Rig/Retargeter, Animation Blueprints, Enhanced Input, Modeling Mode and PCG are available. Geometry Script and Editor Scripting Utilities also mounted with this engine’s plugins. The built-in Python Editor Script Plugin is enabled for editor work. This distribution includes the Third Person feature pack and template materials. It has no separate Starter Content pack.

## Version control and recovery

The Unreal project and the external production assets share one Git history rooted at `/mnt/MECHA`. Approved cuts are tagged under `checkpoints/`. GitHub stores the history and asset pointers, and the binary checkpoint store is on the OS NVMe. See [Checkpoints](../../CHECKPOINTS.md) for the save and restore commands.

Save the project and finish active renders. Create an archive on another physical disk. The workstation's first backup destination is on its OS NVMe.

```bash
./Scripts/backup.sh "$HOME/Documents/AetherMecha-Backups"
```

Each timestamped archive contains `Project/` and `AetherMecha/` (external assets, references and renders). The separate checkpoint store holds Git history and LFS objects. To restore, extract the archive into an empty directory. Copy **Project** to a fresh project directory and restore **AetherMecha** to the external assets location. Run the build and IDE generation scripts. A backup on removable storage also covers loss of the entire workstation.

## Later character and AI work

Keep approved identity references, source rig, costumes and materials under each character’s name. Use IK Rig and IK Retargeter for compatible animation transfers, Animation Blueprints for motion, and Control Rig or Sequencer for shot-specific posing and close-ups.

When local dialogue is ready, a GameInstanceSubsystem can own an asynchronous HTTP or WebSocket connection. Give each character a stable ID and a small Blueprint-facing component for dialogue and actions. Keep memory in the local service or a versioned save keyed by that ID. Marshal replies to the game thread and route movement or animation requests through the character’s controller. This lets environment and cinematic work run independently of any model process.
