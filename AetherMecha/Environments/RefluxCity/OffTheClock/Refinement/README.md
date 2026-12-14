# Off the Clock / Second performance pass

The three new maps live in `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Refinement`. Pair L_Workshop with LS_Workshop and likewise for Delivery and Supper. Enable Camera Cuts. Frame zero in each is local. The earlier Performance maps and their audio remain recoverable at `checkpoints/off-the-clock-performance`.

## A · Keys and collar

Jay uses GR_Jay_Collar with M_Chestnut attached to his original head joint. The cloud groom, the under-cap groom and the hat on the table remain independent. Switch back to the under-cap groom for a hat-on shot. Run groom.sh from this directory to regenerate the Alembic. Neutral and Groom are four-frame inspection cuts. The guides on his brow retain their original shape. The cap, rear cross-comb and three graduated nape layers follow the head without live physics.

examine.py records the source rig inspection in Skin.json. perform.py solves the arm chains against targets in character space. Index and middle fingers land on four separately modelled key caps. Their fingertip bones follow the stroke plus an allowance for the pad. The terminal switches between the original service views without additional findings. The rotary grip follows the spindle, the test switch follows Ryder's index finger. The other digits have separate clearance poses. This is authored contact animation, with no live collisions.

For this Linux workstation use the ComfyUI environment with PYTHONPATH=/tmp/condenser-slice. Run Blender with model.py to build the separate hard controls, then score.py, bash build.sh Workshop, python3 mrq.py WorkshopReview WorkshopPath, and review.py Workshop. Use editor.sh verify.py to validate the reopened levels. For one reel set TAKES=Workshop on verify. Some null-RHI runs fault in Python finalization after the levels save. Check the fresh reopen and the MRQ output independently.

## B · Delivery

motors.py copies and hashes the two new original MP3s and decodes 48 kHz stereo. The arrival sound carries into frame 54. The electrical cue begins near floor impact at frame 65. Its last 27,280 stereo samples run at the head of Supper. The weakened rotor catches follow the electrical transients. The door latch plays at frame 311 on the index press. The sixteen leaves run along the original curved track between frames 326 and 365 with the motor and coast. The shutter is closed at the collision. The same cargo stays in the carrier as it turns over.

The foot targets are solved in the floor coordinate system during support. Ryder draws the feet under him, leans forward, then extends the knees before walking. measure.py Delivery reports analytical joint errors and stance drift on fully loaded frames. These checks use joint positions, not a cloth or shoe collision simulation.

## C · Supper

Use Blender in background mode with supper_detail.py to regenerate Traveller.blend and the five FBXs. The existing carton, hinges, table, serving location and right-hand slice sector stay in place. The two pieces of displaced cheese are independent meshes. The lower one falls first while the fingertips peel the upper one away. The torn eighth replaces the intact slice at local frame 619. The crust is a rigid prop. Neither the couch nor beard has live contact physics.

Run bash build.sh Supper, then python3 mrq.py SupperReview SupperPath and review.py Supper. Run measure.py Supper to check the loaded foot targets. The cut on the carry at 10 seconds skips the passage around the coffee table. The second shot starts with a separate pair of foot targets. Both hand chains reference the carton through the cut. The carrying grip relaxes after the box reaches the table at frame 272. The opening grip tracks the moving lid lip.

## D · Picture and sound integration

Open Off_the_Clock.mp4 in the Refinement render folder to review the finished join. The three sequences stay independently editable in Unreal. Their standalone review MP4s retain their individual pass look. The full cut includes a selective linear balance for the workbench spill. The scene lights, shots, MRQ presets and material overrides are local to these levels. The print treatment runs outside Unreal.

With the saved levels and audio in place, use the same Python environment as in A. Run the following in this directory. The last line takes the three existing balanced picture reels from Saved when run without arguments. Pass the three names as shown to rebuild all three from the original linear frames. Additional inspection scripts require the ungraded MRQ directories in Saved/MovieRenders/Refinement.

```bash
bash editor.sh verify.py
python3 mrq.py WorkshopReview DeliveryReview SupperReview
python3 mrq.py WorkshopPath DeliveryPath SupperPath
python3 mrq.py WorkshopMotionPath DeliveryMotionPath SupperMotionPath
python score.py
python review.py Workshop Delivery Supper
python check.py
python stills.py
python matched.py
python bench.py
python finish.py Workshop Delivery Supper
```

The comparison print uses the inherited Night Transit display transform once. Use balance.py to adjust the corrections per shot. The finish keeps the original video timestamps to avoid an extra half-frame carried over from AAC priming. One continuous 48 kHz master feeds the AAC encoder. The script checks duration and sample offset for every chapter after decoding. Original performance frame pairs are in the review folder alongside the new contact sheets. Each contact sheet is indexed by its local starting frame.

The camera shows the switch for Workshop frames 504 through 560 inclusive. Pass D also folds the three idle fingers on the hand operating that switch. A full rebuild uses perform.py. To update only this insert on the saved level, run `python perform.py Workshop`, `bash editor.sh panel.py` and `python3 mrq.py WorkshopPanel`. Copy the 57 EXRs from WorkshopPanel over the matching frames in a working copy of WorkshopReview before rebuilding the join. The transition keys on either side fall under cuts to Jay and the terminal. The independent Workshop review linked at checkpoint A records the previous grip.
