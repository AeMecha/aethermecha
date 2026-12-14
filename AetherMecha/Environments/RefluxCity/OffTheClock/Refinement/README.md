# Off the Clock / Second performance pass

The three new maps live in `/Game/AetherMecha/Cinematics/RefluxCity/OffTheClock/Refinement`. Pair L_Workshop with LS_Workshop and likewise for Delivery and Supper. Enable Camera Cuts. Frame zero in each is local. The earlier Performance maps and their audio remain recoverable at `checkpoints/off-the-clock-performance`.

## A · Keys and collar

Jay uses GR_Jay_Collar with M_Chestnut attached to his original head joint. The cloud groom, the under-cap groom and the hat on the table remain independent. Switch back to the under-cap groom for a hat-on shot. Run groom.sh from this directory to regenerate the Alembic. Neutral and Groom are four-frame inspection cuts. The guides on his brow retain their original shape. The cap, rear cross-comb and three graduated nape layers follow the head without live physics.

examine.py records the source rig inspection in Skin.json. perform.py solves the arm chains against targets in character space. Index and middle fingers land on four separately modelled key caps. Their fingertip bones follow the stroke plus an allowance for the pad. The terminal switches between the original service views without additional findings. The rotary grip follows the spindle, the test switch follows Ryder's index finger. The other digits have separate clearance poses. This is authored contact animation, with no live collisions.

For this Linux workstation use the ComfyUI environment with PYTHONPATH=/tmp/condenser-slice. Run Blender with model.py to build the separate hard controls, then score.py, bash build.sh Workshop, python3 mrq.py WorkshopReview WorkshopPath, and review.py Workshop. Use editor.sh verify.py to validate the reopened levels. For one reel set TAKES=Workshop on verify. Some null-RHI runs fault in Python finalization after the levels save. Check the fresh reopen and the MRQ output independently.
