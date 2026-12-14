"""Author the three discrete performances. Positions in centimetres at 24 Hz.
The approved Contacts trajectories drive both the rigid props and the hand targets.
"""

from score import *
import gzip
from scipy.spatial.transform import Rotation as Rot
from scipy.interpolate import PchipInterpolator
import states as mech
import work, deck, mechanics
from stride_fit import Transfer, transfer_chair
from proportions import digit_length
from hands import articulate, digits, poses

# Import just the existing rig math without executing the previous film's bake.
shared = (city / "TheRuby/AlOffice/Authoring/arrival_motion.py").read_text()
shared=shared.replace("pr.apply(pos*100)","pr.apply(pos*100*digit_length(b))")
exec(shared[shared.index("def unit(v):") : shared.index("def ease_distance(")])
exec(shared[shared.index("def bind(b):") : shared.index("breath=np.sin(idle_clock")])
exec(shared[shared.index("def blend(") : shared.index("def source_rotation(")])


def foot_plant(side):
    # Interrupt the alternating gait only on a double support frame. Two walks
    # meet at the receiver. The couch cut has its own seated foot targets.
    sign = 1 if side == "L" else -1
    strikes = np.arange(-4 if sign == 1 else -3, int(steps[-1]) + 6, 2, dtype=float)
    un, ind = np.unique(steps, return_index=True)
    anchors = []
    for h in strikes:
        mid = float(np.interp(h + 0.54, un, t[ind]))
        for j in stops:
            if steps[j] - 1.01 < h < steps[j] + 0.01:
                mid = t[j]
        x, y, angle = (np.interp(mid, t, v) for v in (xy[:, 0], xy[:, 1], yaw))
        r = np.deg2rad(angle)
        if h == steps[stops[-1]] - 1:
            # Shorten the penultimate step so the loaded boot stays within reach.
            x += 14 * np.sin(r)
            y -= 14 * np.cos(r)
        if part == "Delivery" and h in (-1, 0):
            x, y, angle = (264, 13, -23) if sign == 1 else (262, 9, -24)
            r = np.deg2rad(angle)
        anchors.append([x + sign * 11 * np.cos(r), y + sign * 11 * np.sin(r), angle])
    anchors = np.asarray(anchors)
    j = np.clip(np.searchsorted(strikes, steps, side="right") - 1, 0, len(anchors) - 2)
    swing = np.clip((steps - strikes[j] - 1.03) / 0.97, 0, 1)
    progress,height,roll,lateral=donor.boot(side,swing)
    w=blend(anchors[j],anchors[j+1],.90*progress+.10*smooth(swing))
    d = w[:, :2] - xy
    r = np.deg2rad(yaw)
    dx = d[:, 0] * np.cos(r) + d[:, 1] * np.sin(r)
    dy = -d[:, 0] * np.sin(r) + d[:, 1] * np.cos(r)
    return np.c_[dx+sign*lateral,dy],np.clip(w[:,2]-yaw,-30,30),swing*(1-swing)*4


def key(*pairs):
    a, b = np.asarray(pairs).T
    return PchipInterpolator(a, b)(np.clip(t, a[0], a[-1]))


def step(a, b):
    return smooth((t - a) / (b - a))


def wave(*a):
    return pulse(t, *a)


def beat(c, w=0.19):
    return bell(t, c, w)


def xyz(x, y, z):
    return np.column_stack([a + 0 * t for a in (x, y, z)])


def orient(b, x=0, y=0, z=0):
    rot_bone(b, xyz(x, y, z))


def rot(axis, angle):
    return Rot.from_euler(axis, (angle + t * 0)[:, None], degrees=True)


def world(p):
    return base + heading.apply(p)


def rel(p):
    return heading.inv().apply(p - base)


def pose(v):
    return np.column_stack([a + 0 * t for a in v])


def xform(name, p, r=0, b=0, y=0):
    obj[name] = np.c_[p, xyz(r, b, y)]


def route(points):
    return np.array([key(*[(row[0], row[i]) for row in points]) for i in [1, 2, 3]]).T


# Only the current take uses this collision. Keep the reference library intact.
from types import FunctionType
def carrier(k):
    age=(k-12)/24
    if age<0: return mech.path(k)
    # 1.084 m of travel at Earth gravity with a small upward rebound.
    end=13/24
    f=min(age,end)
    lift=(4.905*end*end-1.084)/end
    h=1.244+lift*f-4.905*f*f
    u=f/end
    # Acquire bank on bumper compression, coast, then arrest at the pads.
    # Keep the small lateral drift during the first skid along the floor.
    s=u*u*(2.58-1.58*u)
    # A single, continuous shutter rebound, then friction once the pads land.
    slip=min(age/.82,1.)
    return (0,4.117+.6825*(2*slip-slip**2),h,-164*(1-s))

prop_sample=FunctionType(mech.props.__code__,dict(mech.props.__globals__,path=carrier))
def approach():
    global obj, vis, space, roll, ring, test, strokes
    delivery = part == "Delivery"
    # At most 1/8 frame per sample during the roll, including all four fan rotations.
    stamps = sorted(
        set(range(N)) | ({33 + i / 8 for i in range(393)} if delivery else set())
    )
    rows = []
    for f in stamps:
        k = max(0, f - 42) if delivery else 0 if part == "Workshop" else 110 + f
        row = prop_sample(mech.N + k)
        if delivery and f < 42:
            # Follow the same trajectory through the previous cut and into the bumper hit.
            for n, z in row.items():
                if n not in (
                    "Space",
                    "Trackball",
                    "TestButton",
                    "IndexRing",
                    "Wisp",
                ) and not n.startswith("Shutter"):
                    row[n] = (
                        z[0],
                        z[1] + min(12, 42 - f) * 4.25 / 24,
                        z[2] + min(12, 42 - f) * 0.34 / 24,
                        *z[3:],
                    )

        for j in range(mech.count):
            x, y, z, r = mech.shutter(
                j,
                mech.ease((f - 326) / 39) if delivery else float(part == "Supper"),
            )
            row["Shutter %02d" % j] = (x, y, z, np.rad2deg(r), 0, 0)
        if delivery and 54 < f < 99:
            # The top rails hit first. The bent mount flexes under load.
            # Rotate the whole cargo frame about its longitudinal axis, including
            # the parcel and rotor hubs. Lift its centre to keep the rim above the floor.
            age = (f - 67) / 24
            bank = 0 if age <= 0 else 2.18 * np.sin(23 * age) * np.exp(-5.1 * age)
            rise = (
                4.905*max(0,age*(.137-age), (age-.137)*(.192-age)) if age>0 else 0
            )
            bounce = Rot.from_euler("y", np.deg2rad(bank))
            pivot = np.array(row["Bruised"][:3])
            if age > 0:
                for n in (
                    "Fleet",
                    "Bruised",
                    "Receipt",
                    "Dispatch",
                    "LeftCatch",
                    "RightCatch",
                    "Carton",
                    "Seven",
                    "Crease",
                    "Slice",
                    "Spill",
                    "Fan 0",
                    "Fan 1",
                    "Fan 2",
                    "Fan 3",
                ):
                    point = np.array(row[n][:3])
                    point = pivot + bounce.apply(point - pivot)
                    point[2] += rise + 0.425 * abs(np.sin(np.radians(bank)))
                    angles = list(row[n][3:])
                    if n.startswith("Fan"):
                        angles = (
                            bounce
                            * Rot.from_euler(
                                "xyz", np.array(angles) * [-1, -1, 1], degrees=True
                            )
                        ).as_euler("xyz", degrees=True) * [-1, -1, 1]
                    else:
                        angles[1] -= bank
                    row[n] = (*point, *angles)
        if f>=68 and delivery or part=="Supper":
            # Lock the exposed winding to the broken rotor, including the landing bounce.
            hot=row["Fan 0"]
            clock=f if delivery else 444+f
            h=.91*min(1.,.046+.48*(clock-68)/24)
            row["Wisp"]=(hot[0]-.008,hot[1],hot[2]+.042+h/2,0,0,0,.79,.74,h)
        if delivery:
            # Supper lifts a box rolled 180 about X. Carry the same orientation
            # through the roll about carrier Y, including its elastic rebound.
            for item in ("Carton","Crease","Seven","Slice","Spill"):
                x,y,z,_,pitch,_=row[item]
                if item=="Crease": y-=.328
                row[item]=(x,y,z,180,pitch-180,0)
            for item in ("Stretch","Fold","Frill"):row[item]=row["Spill"]
        rows.append(row)
    obj = {k: np.array([row[k] for row in rows]) for k in rows[0]}
    for k, v in obj.items():
        v[:, :3] *= 100
        if k.startswith("Fan "):
            v[:, 3:] = np.rad2deg(np.unwrap(np.deg2rad(v[:, 3:]), axis=0))
            if k == "Fan 0" and part != "Workshop":
                # One broken spindle. Preserve spin-down but replace canned kicks past contact.
                clock = np.array(stamps) + (0 if delivery else 444)
                # Freeze the spindle in mount space, not in world yaw. The
                # housing rocks on impact and each failed start hits a stop.
                d=np.zeros_like(clock,dtype=float)
                for tick,amount in [(76,22),(82,8),(99,19),(141,9),(182,8),(314,17),(340,10),(372,18),(399,25),(404,8),(446,20),(451,12)]:
                    d+=amount*(smooth((clock-tick+1)/3)-.96*smooth((clock-tick-2)/5))
                age=np.maximum(0,(clock-67)/24)
                bank=np.where(clock<99,2.18*np.sin(23*age)*np.exp(-5.1*age),0)
                held = np.array(mech.props(mech.N + 26)["Fan 0"][3:])
                rest=clock>=68
                # Unreal pitch and roll have opposite sign to the solver.
                rotation=Rot.from_euler("y",bank[:,None],degrees=True)*Rot.from_euler("xyz",held*[-1,-1,1],degrees=True)*Rot.from_euler("z",d[:,None],degrees=True)
                applied=rotation.as_euler("xyz",degrees=True)*[-1,-1,1]
                v[rest,3:]=applied[rest]+360*np.round((v[rest,3:]-applied[rest])/360)
    stroke = wave(12.86, 12.96, 13.04, 13.19) if delivery else t * 0
    xform("Release", xyz(-199.8, 280.2 + stroke * 0.31, 115))
    vis = {
        "Fleet": [(0, True), (55, False)],
        "Bruised": [(0, False), (55, True)],
        "Receipt": [(0, False), (75, True)],
        "Wisp": [(0, False), (69, True)],
    }
    if not delivery:
        vis = {k: [(0, v[int(part == "Supper")][1])] for k, v in vis.items()}
    for k,on in [("Locked",True),("Passing",False)]:
        xform(k,xyz(-199.8,281.8,115))
        vis[k]=[(0,on),(311,not on)] if delivery else [(0,on if part=="Workshop" else not on)]
    space = roll = ring = test = 0 * t
    # Two home positions; two independent fingers per hand. Stops for reading and speech.
    strokes = {ch: t * 0 for ch in "GHLI"}
    if part == "Workshop":
        for at, phrase in [
            (0.54, "LIHG"),
            (2.19, "LH"),
            (5.38, "IL"),
            (6.14,"HG"),
            (7.8, "GHIL"),
            (19.86, "ILGHI"),
            (22.87, "ILGH"),
            (27.67, "LH"),
            (30.1, "GIL"),
            (31.55, "HGLI"),
            (35.98, "LH"),
        ]:
            for i, ch in enumerate(phrase):
                x = round((at + [0, 0.17, 0.35, 0.57, 0.80][i]+0.038*np.sin(i*at)*min(i,1)) * 24)
                strokes[ch] += wave(
                    (x - 2.8) / 24, x / 24, (x + 0.73) / 24, (x + 3.55) / 24
                )
        roll=key((24.68,0),(25.51,-19),(25.98,-19),(26.31,-35),(26.55,-33),(27,-19))
        work.ratchet(xyz,step,key,xform)
        ring = key(
            (0, 1),
            (1.45, 21),
            (4, 21),
            (5.88, -8),
            (9.18,-8), (9.53,16), (9.69,17), (9.93,29), (10.09,28), (10.47,21),
            (11, 21),
            (14, 17),
            (18, 17),
            (21, 29),
            (22.73, 29),
            (23.6, 8),
            (32, 8),
            (33, 0),
        )
        for x in [1.8, 4.21, 8.1, 20.18, 22.03, 24.14, 27.75, 33.51]:
            test += wave(x - 0.18, x, x + 0.16, x + 0.31)
        obj["Space"][:, 2] -= 0.30 * space
        obj["Trackball"][:, 3] = roll
        obj["IndexRing"][:, 5] = ring
        obj["TestButton"][:, 2] -= 0.50 * test
        for scr, marks in [
            ("Console", [28, 151, 201, 499, 564, 670, 771, 869]),
            ("Bench", [44, 102, 195, 239, 484, 529, 581, 666, 804]),
        ]:
            for suffix, flag in [("", False), ("Idle", True)]:
                # Visibility-only tracks leave the existing mounted transforms intact.
                vis[scr + suffix] = [(0, flag)] + [
                    (j, flag if i % 2 else not flag) for i, j in enumerate(marks)
                ]
        for screen in deck.screens:
            vis[screen]=[(f,name==screen) for f,name in deck.states.items()]
    if delivery:
        # Continue the spin-down through the initial housing flex, then settle
        # exactly on the same damaged spindle clock as the next reel.
        fan = obj["Fan 0"]
        clock = np.array(stamps)
        age = (clock - 67) / 24
        k = (age >= 1 / 24) & (age < 32/24)
        fan[k, 4] -= 2.65 * np.sin(26 * age[k]) * np.exp(-5.1 * age[k])

    for j, ch in zip((5, 6, 9, 10), "GHLI"):
        xform(
            "Key" + ch,
            xyz(
                -13.4 + 2.96 * j,
                -96.3,
                77.60 - 0.29 * smooth((strokes[ch] - 0.64) / 0.36),
            ),
        )
    return stamps


def dinner_props():
    global box, prep, lift, lid, peel, carry, bite, handLid
    prep = wave(2.57, 3.62, 4.7, 6.04)
    lift = step(3.99, 4.79)

    for i, k in enumerate(["LeftCatch", "RightCatch"]):
        obj[k][:, 0] += (i * 2 - 1) * 7.4 * step(3.22,3.64)
    seated = step(10.12, 11.32)
    # Rail bench. Let both pads give at the seam, with slightly different rebound.
    for n,x,h,delay in [('PadA',-232,1.94,0),('PadB',-132,1.50,.061)]:
        settle = h*step(10.91+delay,11.36+delay)+.46*beat(11.37+delay,.14)-.19*beat(11.65+delay,.2)
        obj[n]=np.c_[xyz(x,-203.9,28),xyz(0,0,0),xyz(1,1,1-settle/24)]

    # Matched ellipses as the box is turned upright, and at the return to the couch.
    flip = step(5.04, 5.95)
    carry = wave(3.08, 3.70, 11.38, 11.89)
    box = blend(
        xyz(0, 479.95, 26.65 + 14.7 * lift),
        world(
            xyz(
                0.38 * drive * donor.pelvis[:, 0],
                38.9 + 0.27 * drive * donor.sway - 1.15*beat(6.61,.32),
                101.8 + 0.4 * np.interp(t - 0.091, t, bob) - 2.4*wave(6,6.9,9.45,10.23),
            )
        ),
        step(4.35, 5.92),
    )
    box = blend(box, xyz(-186, -95, 41.25), seated)
    box[:, 2] += 6.3 * seated * (1 - seated) - 0.38 * beat(11.28, 0.115) * (
        1 - step(11.21, 11.31)
    )
    box[:, 1] += 12 * seated * (1 - seated)
    lid = 104 * step(11.89, 12.82) + 2.8 * beat(12.80, 0.09) - 0.72 * beat(12.97, 0.08)
    peel = step(22.52, 23.17)
    bite = wave(24.46, 25.55, 25.97, 26.96)
    yawBox = yaw
    pitch = 180 * (1 - flip)
    # Roll about the line between the palms. The lid remains locked until the table.
    boxrot = heading * rot("x", -pitch)
    box += heading.apply(xyz(0,-2.7*np.sin(np.deg2rad(pitch)),0))
    box[:,1] -= 5.8*wave(4.58,5.12,5.4,6.12)
    hinge = box + boxrot.apply(xyz(0, 16.4, 5.1))
    swing = boxrot * rot("x", -lid)
    handLid = hinge + swing.apply(xyz(10.5, -32.8, 0))
    spill1 = hinge + swing.apply(xyz(0, -16.4, 2.535 - 5.1))
    # Four sections pull free on different frames. At separation the free edge folds
    # forward first, then the mass accelerates down over the tray.
    for label, at, sign in [("Stretch", 22.19, 1), ("Fold", 22.34, 1), ("Frill", 22.49, -1), ("Spill", 22.62, -1)]:
        fall = np.clip((t - at) / (0.58 if sign == 1 else 0.51), 0, 1)
        # Adhesion first, then loss of purchase, fall and a soft settle.
        a = smooth(fall**1.32)
        pull = wave(at - 0.16, at + 0.10, at + 0.17, at + 0.39)
        settle = beat(at + (0.578 if sign == 1 else 0.506), 0.042)
        corner = sign * (3.6 * pull - 1.65 * settle)
        offset,twist = {
            'Stretch': ((1.73,.38,.43),-9),
            'Fold': ((-1.45,1.41,.38),11),
            'Frill': ((-1.09,-1.53,.31),-14),
            'Spill': ((.38,-.79,.51),4)
        }[label]
        slide = blend(
            spill1, box + heading.apply(xyz(*offset)), a
        )
        slide[:, 2] += (1.1 if sign == 1 else 2.8) * 4 * a * (1 - a)
        slide[:, 1] -= 1.74 * pull
        slide[:, 0] += sign * 0.78 * pull
        slide[:, 2] += 0.14 * settle - 1.2 * pull
        slide[:, 1] -= (1.2 if sign == 1 else 2.9) * 4 * a * (1 - a)
        xform(
            label,
            slide,
            pitch + lid * (1 - a) + sign * 2.0 * np.sin(np.pi * a),
            corner,
            yawBox + corner * 0.73 + twist * a,
        )

        # Uneven tension, shear and bunching on landing. Origin at the tear.
        obj[label]=np.c_[obj[label],1-.091*pull+.036*settle+.006*twist*a,1+(.137 if sign>0 else .174)*pull-.053*settle,1-.146*pull+.10*settle]
    for name in ["Carton", "Seven", "Slice"]:
        xform(name, box, pitch, 0, yawBox)
    xform("Crease", hinge, lid+pitch, 0, yawBox)


def blocking(jay):
    global donor, drive
    global \
        yaw, \
        base, \
        heading, \
        steps, \
        stops, \
        entry, \
        xy, \
        gait, \
        bob, \
        hipheight, \
        lean, \
        look, \
        nod, \
        tilt, \
        smile, \
        brow, \
        blinks, \
        stand, \
        reach
    # Hold still between listening beats. Head and rib motion follow the takes.
    accents = {
        ("Workshop", True): [
            (3.62, 0.51),
            (10.82, 0.47),
            (18.61, 0.7),
            (23.54, 0.64),
            (31.36, 0.42),
        ],
        ("Workshop", False): [
            (0.97, 0.6),
            (6.21, 0.58),
            (9.61, 0.32),
            (15.57, 0.22),
            (21.04, 0.54),
            (28.74, 0.27),
            (33.49, 0.64),
        ],
        ("Delivery", True): [(2.34, 0.18), (3.48, 0.26), (6.42, 0.6)],
        ("Delivery", False): [(2.45, 0.23), (4.89, 0.39), (7.22, 0.47), (17.97, 0.36)],
        ("Supper", True): [
            (16.92, 0.25),
            (20.89, 0.43),
            (28.83, 0.35),
            (29.27, 0.22),
            (32.34, 0.39),
            (38.14, 0.48),
        ],
        ("Supper", False): [
            (1.21, 0.55),
            (3.71, 0.41),
            (5.31, 0.58),
            (12.94, 0.47),
            (16.08, 0.46),
            (18.99, 0.54),
            (24.01, 0.24),
            (27.63, 0.33),
            (31.02, 0.56),
            (35.75, 0.47),
            (37.84, 0.37),
        ],
    }[part, jay]
    slow = sum(beat(x, w) - 0.66 * beat(x + w * 1.26, w * 1.1) for x, w in accents)
    headrest = -1.36 * slow
    reach = 0 * t
    if jay:
        pos = xyz(20, -47, -180)
        stand = t * 0
        lean = 7 + slow * 0.7
        if part == "Workshop":
            look = key(
                (0, -2),
                (2, 3),
                (4, -5),
                (6.29, 1),
                (8.77, -6),
                (10.93, 6),
                (11.6, 63),
                (12.2, 66),
                (14.63, 53),
                (15.8, 59),
                (17.31, 63),
                (19.88, 60),
                (21.4, 2),
                (23, 0),
                (26.54, -4),
                (29, 4),
                (29.84, -5),
                (33.8, 0),
                (35.65, 9),
                (37, 2),
            )
            smile = (
                0.08
                + 0.54 * wave(9.6, 11.4, 14, 16)
                + 0.55 * wave(18.35, 18.94, 20.86, 22)
                + 0.49 * wave(34.85, 35.7, 36.35, 37.9)
            )
            brow = (
                0.08
                + 0.39 * wave(10.8, 11.59, 13.6, 14.85)
                + 0.28 * beat(19.61)
                + 0.28 * wave(29.2, 29.97, 31.08, 31.93)
            )
            blinks = [2.74, 5.07, 10.98, 14.83, 18.67, 20.95, 24.25, 29.01, 31.46, 35.3]
            lean -= 4 * wave(10.39, 11.92, 20.04, 21.4)
            nod = (
                1
                + 3 * smile
                - 4 * beat(3.99)
                - 2 * beat(13.52)
                - 4 * beat(19.9)
                - 3 * beat(25.1)
                - 4 * beat(30.5)
            )
        elif part == "Delivery":
            look = key(
                (0, 2),
                (2.44, 1),
                (2.89, 46),
                (3.16, 58),
                (3.57, 61),
                (4.63, 73),
                (6.2, 68),
                (10.46, 52),
                (16, 58),
            )
            smile = 0.43 * (1 - step(2.15, 2.44))
            brow = 0.14 + 0.63 * wave(2.29, 2.7, 4.32, 6.3)
            blinks = [0.89, 2.37, 3.88, 5.54, 9.44, 12.17, 16.45]
            lean += 5 * beat(2.43, 0.12) - 6 * wave(2.5, 2.89, 4.52, 6.15)
            nod = (
                -6 * beat(2.4, 0.13)
                + 8 * wave(2.51, 2.82, 4.8, 6.13)
                + 4 * step(5.11, 5.57)
            )
        else:
            look = key(
                (0, 54),
                (3, 38),
                (5.8, 6),
                (10, -5),
                (15, 1),
                (15.94, -6),
                (16.78, -67),
                (19.03, -61),
                (21.03, -68),
                (23.27, -53),
                (24.8, -6),
                (26.87, 1),
                (28.55, -63),
                (30, -66),
                (32, -56),
                (33.76, -8),
                (35.41, -2),
                (38.8, -18),
                (39.92, -2),
            )
            smile = (
                0.05
                + 0.48 * wave(18.88, 20.25, 22.86, 24.15)
                + 0.71 * wave(27.95, 28.79, 31.94, 34.34)
                + 0.44 * wave(36.8, 37.5, 38.44, 40.65)
            )
            brow = (
                0.1
                + 0.56 * beat(16.81, 0.39)
                + 0.31 * beat(21.21, 0.71)
                + 0.21 * beat(32.55, 0.73)
            )
            blinks = [
                2,
                6,
                10.9,
                15,
                16.37,
                20,
                23.83,
                27.63,
                28.86,
                31.46,
                33.16,
                36.23,
                39.13,
            ]
            nod = (
                4 * smile
                + 4 * beat(16.87, 0.29)
                - 3 * beat(22.5)
                - 4 * beat(28.74, 0.12)
                - 3 * beat(29.02)
                - 4 * beat(33.68)
            )
        tilt = -0.057 * look
    elif part == "Workshop":
        # Pivot on the stool to face the service ports before reaching off the tray.
        shift=wave(10.2,11.77,18.76,20.19)
        pos=xyz(257+7.6*shift+2.25*beat(14.29,.55),-6-1.4*shift,-44-57*shift)
        stand = 0 * t
        look = key(
            (0, -2),
            (0.91, 1),
            (1.61, 47),
            (2.78, 76),
            (4.1, 59),
            (5.21, 0),
            (6.8, 4),
            (8.18, 22),
            (9.12, 72),
            (10.76, 67),
            (12, 61),
            (13.41, 17),
            (15.45, 77),
            (16.13, 63),
            (17.18, 51),
            (18.9, 10),
            (20, 5),
            (21.44, 44),
            (22.21, 59),
            (23.69, 0),
            (26, 7),
            (28.29, 0),
            (29.25, 65),
            (31.8, 73),
            (33.21, 52),
            (35.05, 67),
            (37, 6),
        )
        nod = key(
            (0, -12),
            (1, -8),
            (2.27, 0),
            (3.74, -1),
            (5, -15),
            (7, -11),
            (8.64, 0),
            (9.86, 4),
            (10.8, 0),
            (13.03, -4),
            (14.78, -10),
            (15.85, 6),
            (16.3, -1),
            (18, 0),
            (20, -13),
            (21.91, -2),
            (23.8, -13),
            (26, -9),
            (28, -15),
            (29.29, 4),
            (31, 0),
            (33, 1),
            (34.52, -4),
            (35.35, 2),
            (36.9, -12),
        )
        smile = (
            0.09
            + 0.4 * wave(7.95, 9.88, 11, 12.37)
            + 0.44 * wave(15.47, 16.65, 18.83, 20.21)
            + 0.26 * wave(32.98, 34.26, 36.07, 37)
        )
        brow = (
            0.15
            + 0.32 * beat(1.86, 0.53)
            + 0.3 * beat(9.99, 0.53)
            + 0.51 * beat(15.96, 0.33)
            + 0.34 * beat(29.56, 0.31)
        )
        blinks = [1.31, 4.56, 8.65, 11.66, 14.84, 18, 21.68, 25.86, 28.94, 32.56, 36.44]
        lean = 10 - 0.053 * look + 2.2 * beat(21.99, 0.56)
        tilt = -0.055 * look
    elif part == "Delivery":
        pos = route(
            [
                (0, 257, -6, -44),
                (6.22, 257, -6, -44),
                (6.8, 264, 5, -36),
                (7.2, 264, 16, -15),
                (7.65, 250, 47, 26),
                (8.14, 237, 85, 46),
                (9.52, 107, 132, 63),
                (11, -46, 193, 71),
                (12.14, -158, 225, 47),
                (12.69, -188, 235, 0),
                (13.27, -188, 235, 0),
                (13.94, -149, 231, -68),
                (15.07, -40, 237, -53),
                (15.83, 0, 284, -7),
                (17.5, 0, 424, 0),
                (18.5, 0, 424, 0),
            ]
        )
        stand, pitch = transfer_chair(t,"rise")
        reach = wave(12.16, 12.85, 13.19, 13.93)
        look = key(
            (0, 7),
            (2.28, 0),
            (2.66, 47),
            (3.56, 68),
            (4.33, 62),
            (6.88, 47),
            (8.46, 6),
            (11.81, 4),
            (12.81, 15),
            (13.46, -28),
            (14.16, 1),
            (16.82, -6),
            (18, 4),
        )
        nod = (
            -11
            + 13 * wave(2.38, 2.83, 5.66, 6.87)
            - 9 * beat(6.41, 0.35)
            + 11 * wave(7.04, 7.51, 11.49, 12.95)
            - 11 * reach
            - 20 * step(15.09, 17.7)
        )
        look += 13 * beat(7.43, 0.39) - 18 * beat(11.91, 0.33) - 15 * beat(13.28, 0.27)
        lean = 10 - 6 * stand + 23 * beat(6.48, 0.48) + 6 * step(17, 18)
        smile = 0.1 - 0.06 * step(2.3, 2.91)
        brow = 0.14 + 0.48 * wave(2.26, 2.74, 4.71, 6.3) + 0.21 * beat(7.8)
        blinks = [1.19, 2.39, 5.49, 6.69, 9.26, 12.29, 13.66, 16.8]
        tilt = 3 * slow
    else:
        pos = route(
            [
                (0, 0, 424, 0),
                (2.52, 0, 424, 0),
                (3.54, 0, 427, 0),
                (5.82, 0, 424, 0),
                (6.43, -6, 421, 78),
                (7.13, -6, 385, 176),
                (8.06, 0, 258, 180),
                (8.98, -36, 156, 149),
                (9.92, -115, 73, 143),
                # Off-screen passage round the coffee table. Cut on the box,
                # both hands stay registered across the change in coverage.
                (239 / 24, -118, 70, 143),
                (240 / 24, -186, -148, 0),
                (10.39, -186, -148, 0),
                (11.56, -186, -173, 0),
                (41, -186, -173, 0),
            ]
        )
        stand,pitch = transfer_chair(t,"sit")
        # The couch insert starts at the cut. Keep weight on the walking foot up to it.
        stand[:240]=1.0
        pitch[:240]=pitch[0]
        look = key(
            (0, 3),
            (2.8, -6),
            (4, -3),
            (6, 2),
            (7, -4),
            (10, 4),
            (11, -2),
            (13.4, 1),
            (16.9, 4),
            (17.96, -53),
            (19.8, -48),
            (21.54, 2),
            (23, 0),
            (25.65, -9),
            (26.94, -26),
            (29.95, -54),
            (31.45, -61),
            (33.73, -49),
            (36.72, -56),
            (38.48, -38),
            (39.91, 0),
        )
        nod = key(
            (0, -27),
            (1.46, -20),
            (2, -17),
            (3.25, -36),
            (4, -38),
            (5.52, -17),
            (6.18, -21),
            (7.75, -6),
            (9, -5),
            (10.8, -8),
            (11, -34),
            (13.68, -33),
            (16.67, -38),
            (18, -4),
            (20, -3),
            (21.57, -32),
            (24.85, -31),
            (25.66, 2),
            (26.8, 3),
            (28.6, 1),
            (31.23, 4),
            (33, -1),
            (36, 2),
            (37.7, -4),
            (39.96, -13),
        )
        lean = key(
            (0, 9),
            (2.45, 13),
            (3.78, 57),
            (4.6, 49),
            (5.8, 5),
            (10.11, 6),
            (11.15, 56),
            (12.73, 53),
            (13.47, 28),
            (16.22, 22),
            (17.95, 9),
            (20, 11),
            (21.6, 30),
            (22.51, 55),
            (23.8, 47),
            (24.45, 44),
            (25.68, 6),
            (27, 0),
            (32, 8),
            (35, 1),
            (39, 4),
            (41, 12),
        )
        smile = (
            0.05
            + 0.28 * wave(0.87, 1.67, 2.53, 3.43)
            + 0.44 * wave(3.95, 5.34, 12.39, 13.22)
            + 0.38 * wave(23.56, 24.62, 26.56, 29.3)
            + 0.37 * wave(25.89, 26.58, 27.52, 29.34)
            + 0.56 * wave(30.1, 31.32, 37.12, 39.5)
        )
        brow = (
            0.15
            + 0.29 * beat(1.76, 0.42)
            + 0.58 * wave(12.95, 13.6, 15.24, 16.96)
            + 0.21 * beat(20.2)
            + 0.25 * beat(31.13)
        )
        blinks = [
            1,
            3.26,
            5.12,
            6.41,
            9,
            11.61,
            14.15,
            16.1,
            17.43,
            21,
            24.58,
            26.26,
            29,
            32.86,
            35.42,
            37.6,
            40.06,
        ]
        tilt = 3 * slow + 5 * beat(15.86, 0.74)
    # Smooth through waypoints, never across the editorial cut at frame 240.
    if not jay and part!="Workshop":
        end=240 if part=="Supper" else N
        for axis, blur in enumerate((2.25,2.25,3.5)):
            pos[:end,axis]=gaussian_filter1d(pos[:end,axis],blur,mode='nearest')
        if part=="Delivery":
            # Offset the hips over the back foot as he assesses the bent rotor.
            lean+=5.8*wave(17.06,17.74,18.07,18.51)
            look+=15*beat(17.73,.39)-6*beat(18.22,.19)
            nod-=6.1*beat(17.69,.26)
            brow+=.19*beat(17.91,.34)
            tilt-=4.35*beat(17.82,.42)
    xy = pos[:, :2]
    yaw = pos[:, 2]
    base = np.c_[xy, 1.2 + 0 * t]
    heading = rot("z", yaw)
    speed = np.linalg.norm(np.gradient(xy, axis=0), axis=1) * 24
    speed = np.where(speed > 300, 0, speed)
    if part == "Supper" and not jay:
        speed[239:] = 0
    gait = smooth(speed / 89) * stand
    entry = 0 * t + 1
    if part == "Delivery":
        speed = speed * step(6.74, 7.02)
    steps = (
        np.cumsum(
            speed / (48 if part == "Delivery" else 53)
            + np.minimum(4, abs(np.gradient(yaw)) * 24 / 47) * (1 - gait) * stand
        )
        / 24
    )
    if not jay and part != "Workshop":
        stops = [0, 312, N - 1] if part == "Delivery" else [0, 239]
        pace = np.zeros_like(steps)
        for a, b in zip(stops, stops[1:]):
            span = steps[b] - steps[a]
            pace[a : b + 1] = (
                pace[a] + (steps[a : b + 1] - steps[a]) * np.rint(span) / span
            )
        pace[stops[-1] :] = pace[stops[-1]]
        steps = pace
        if part == "Delivery":
            steps *= step(6.58,7.02)
    donor = Transfer(steps)
    drive = gaussian_filter1d(gait, 1.8) * (0.77 if part == "Supper" else 1.0)
    if part == "Supper":
        drive[240:] = 0
    bob = drive * (-2.44 + 0.72 * donor.pelvis[:, 2])
    if part == "Delivery" and not jay:
        lean += (
            3.4 * beat(6.32, 0.3) - 2.05 * beat(7.32, 0.28) + 1.56 * beat(12.37, 0.35)
        )
        tilt += -2.1 * beat(6.83, 0.6) - 1.4 * beat(13.9, 0.51)
    if part == "Workshop":
        if jay:
            smile += 0.13 * beat(11.36, 0.57) + 0.112 * beat(20.18, 0.43)
            lean += 1.02 * wave(21.11, 22.96, 26.4, 30.18)
        else:
            tilt -= 2.1 * beat(15.57, 0.86)
            lean += 1.23 * beat(20.98, 0.72)
    if part == "Supper" and jay:
        smile += 0.12 * beat(20.75, 0.61) + 0.085 * beat(28.3, 0.66)
        lean += 0.88 * beat(30.1, 0.65) - 1.1 * beat(21.37, 0.55)
    hipheight = 58.83 + 38.6 * stand + bob
    if part == "Delivery" and not jay:
        hipheight -= 2.05 * stand + 1.32 * beat(16.86, 0.17) + 2.6 * beat(6.45, 0.2) + 1.92*beat(12.18,.153)
    if part == "Supper" and not jay:
        hipheight += (
            2.35 * (1 - stand) - 1.67*step(10.91,11.39)
            - 2.4 * stand
            - 1.87 * beat(11.37, 0.161)
            + 0.39 * beat(11.69, 0.19)
            - 54 * wave(2.57, 3.66, 4.12, 5.79)
        )
        dinner_props()
        nod += (
            -4.1 * beat(25.66, 0.225)
            + 2.35 * beat(26.03, 0.21)
            - 1.3 * beat(26.36, 0.19)
            + 1.65 * beat(27.26, 0.51)
        )
        tilt += 2.11 * beat(25.69, 0.53) - 1.47 * beat(27.29, 0.61)
        smile += 0.1 * beat(26.51, 0.29) + 0.16 * beat(28.04, 0.48)
        brow += 0.11 * beat(24.39, 0.54) - 0.09 * beat(25.87, 0.43)
        lean += (
            1.87 * beat(25.48, 0.31) - 2.0 * beat(27.18, 0.57) + 1.6 * beat(13.08, 0.34)
        )
    if part == "Workshop" and jay:
        lean += 4.3 * wave(18.97, 19.78, 20.5, 21.58)
    # Breath, checking the other speaker, then returning to the work.
    if part=="Workshop":
        if jay:
            tilt += 2.8*wave(9.3,10.63,11.32,13.81)-1.9*beat(19.48,.43)
            brow += .16*beat(18.95,.38)+.11*beat(34.85,.46)
        else:
            nod+=2.55*beat(14.8,.38)-2.3*beat(21.71,.36)
            smile+=.18*beat(14.85,.43)
            lean+=1.8*wave(8.51,9.39,9.95,10.71)-1.2*beat(21.10,.33)
    if part=="Delivery" and not jay:
        nod+=-2.75*beat(4.97,.34)+1.55*beat(5.74,.40)
        tilt+=1.85*wave(4.00,4.48,5.29,6.10)
        brow+=.18*beat(6.29,.24)
    if part=="Supper":
        if jay:
            smile+=.13*beat(19.69,.36)-.12*beat(30.21,.49)
            tilt-=2.5*beat(20.69,.59)
            lean-=1.05*beat(28.99,.16)+.75*beat(29.20,.12)
        else:
            smile-=.15*wave(6.2,7.9,11.6,12.89)+.17*beat(32.93,.86)
            tilt+=2.1*beat(2.29,.47)-2.7*beat(19.1,.52)
            brow+=.16*beat(16.74,.34)+.14*beat(33.63,.46)
            lean+=1.19*beat(38.08,.12)+.83*beat(38.34,.15)
    if not jay and part=="Delivery":
        weight=wave(5.98,6.33,7.16,7.57)
        lean+=weight*(pitch*.74-lean)
        nod-=7.1*beat(6.63,.31)
        look-=17*beat(6.83,.47)
        tilt+=drive*donor.sway*.55
        lean+=4.85*drive+2.4*beat(7.33,.48)+1.42*beat(13.94,.45)-.98*beat(12.6,.45)
        nod-=2.1*drive
        # Change heading through the shoulders before the loaded boot pivots.
        look += 0.36*(np.interp(t+.18,t,yaw)-yaw)
    elif not jay and part=="Supper":
        weight=wave(10,10.3,10.48,11.12)
        lean+=weight*(.92*pitch-lean)
        lean+=3.35*drive+2.31*beat(6.75,.43)-1.45*beat(9.64,.24)
        lean+=2.02*beat(11.38,.19)-1.6*beat(11.83,.21)
        tilt+=drive*donor.sway*.33
        look+=26*beat(6.36,.34) -6.3*beat(7.18,.4)+2*beat(11.43,.19)
        nod-=2.7*beat(11.51,.22)+6*beat(32.7,.53)+7.4*beat(36.87,.51)
        look+=17*beat(32.79,.61)+11*beat(36.9,.46)
        # Let the box leave the line of sight. Close toward the food.
        nod-=14.8*wave(25.04,25.52,25.86,26.91)
        lean+=13.6*wave(25.03,25.59,25.93,26.94)-4.1*wave(27.12,28.1,30.5,31.41)
        look+=8*beat(25.71,.32)
        tilt+=2.25*beat(26.23,.4)
        smile+=.12*beat(26.67,.35)
    elif part=='Workshop':
        if jay:
            lean+=3.1+1.15*beat(5.7,.8)-1.7*beat(11.32,.61)
            look+=7*wave(7.68,8.11,8.39,8.94)-5*beat(26.61,.48)
            nod-=3.9*beat(5.42,.42)+2.4*beat(31.26,.7)
            smile+=.12*beat(8.87,.57)
        else:
            look-=8*beat(9.94,.45)+5*beat(22.41,.43)
            tilt+=2.8*beat(9.52,.53)-2.8*beat(20,.49)
            nod+=2.2*beat(13.27,.37)-2.1*beat(13.69,.31)
            smile+=.12*beat(12.71,.61)
    if part=="Workshop":
        if not jay:
            job=wave(8.56,9.22,18.95,20.33)
            load=beat(13.97,.47)+.82*beat(16.78,.35)
            look+=job*(7-10*shift+38*beat(15.7,.49)-look)
            nod+=job*(-21+12*beat(15.69,.43)+1.68*load-nod)
            tilt+=job*(-4+4.3*load-tilt)
            lean+=job*(17.1+6.74*beat(11.54,.61)+7.5*beat(18.82,.57)-3.0*load-lean)
        else:
            lean+=6*wave(23.97,24.73,27.02,27.48)
            nod-=3.2*beat(6.28,.28)
    nod += headrest
    lean += 0.57 * slow


def bake(jay):
    global ref, tracks, cache, lean, look, nod
    name = "Jay" if jay else "Ryder"
    if jay:
        ref = json.loads((city / "DreamsTunnel/Source/joints.json").read_text())["ref"]
    else:
        ref = {
            k: [p, l[:7], w[:7]]
            for k, (p, l, w) in json.loads(
                (city / "NightTransit/Source/Ryder_Transit_bind.json").read_text()
            ).items()
        }
    tracks = {}
    cache = {}
    blocking(jay)
    phase = steps * np.pi
    xform(name, base, 0, 0, yaw)
    hips = "J_Bip_C_Hips"
    p, q = local(hips)
    fold = 0 * t
    if not jay and part=="Delivery":
        fold=lean*.64*wave(5.9,6.4,7.05,7.57)
    if not jay and part == "Supper":
        fold = lean * 0.80
        lean += 12 * wave(11, 11.84, 12.68, 13.59) + 16 * wave(
            21.34, 22.21, 24.67, 25.36
        )
        fold = lean * 0.88
        orient(hips, -fold, 0, 0)
        p, q = local(hips)
    orient(hips, -fold, drive * donor.roll * .55, drive * donor.hip * .77)
    p, q = local(hips)
    h = xyz(
        drive * donor.pelvis[:, 0], drive*donor.pelvis[:,1]-2 * stand + 0.077 * fold, hipheight - 100.83
    )
    if not jay and part=="Delivery":
        h[:,1]+=4.7*beat(6.59,.34)-1.1*beat(7.43,.24)
        h[:,0]+=2.3*beat(6.94,.28)-1.65*beat(12.79,.29)
    if not jay and part=="Supper":
        h[:,0]+=1.06*beat(6.05,.18)-1.22*beat(6.44,.21)
        h[:,1]-=1.88*wave(6.23,6.85,9.61,9.94)
        h[:,1]-=2.1*wave(10.84,11.25,11.53,12.0)+4.2*wave(26.68,28.21,30.77,31.64)+3*wave(33.06,34.2,37,38.61)
        h[:,0]-=1.1*beat(11.27,.31)+1.66*beat(34.45,1.56)
    tracks[hips] = np.c_[p + fk("Root")[1].inv().apply(h) * 0.01, q.as_quat()]
    cache.clear()
    back = drive * (0.8 * donor.shoulder - 0.77 * donor.hip)
    if part=="Delivery" and not jay:
        back+=drive*(.18*donor.shoulder-.06*donor.hip)
    if part=="Workshop" and not jay:
        back+=-7*wave(10.45,11.23,11.85,12.49)+5*wave(12.64,13.32,13.39,14.32)-4.2*wave(13.42,14.2,14.44,15.48)-3.3*beat(17,.36)
    load = beat(13.73,.46)+.78*beat(16.64,.42)
    recover = beat(14.74,.48)+.44*beat(17.33,.21)
    begin = beat(13.13,.19)+.73*beat(15.85,.22)
    settle = beat(12.57,.26)+.76*beat(17.28,.34)
    release = beat(13.19,.24)
    if not jay and part=="Workshop":
        lean += 2.85*begin-3.48*load+1.95*recover+1.05*beat(21.81,.36)
        back += 3.8*begin-6.2*load+3.8*recover
    if not jay and part=="Delivery":
        lean += 2.8*settle-1.4*release
        back += 3*drive*np.interp(t-.085,t,np.sin(phase))+2.2*settle
        look += 7*beat(7.11,.29)-6.1*beat(13.22,.22)+4.6*beat(12.07,.31)
        nod -= 4.1*beat(16.87,.59)
    if not jay and part=="Supper":
        lean += 3.4*beat(25.64,.38)
        nod -= 3.0*beat(25.7,.32)
    for seg, f in [("Spine", 0.48), ("Chest", 0.32), ("UpperChest", 0.20)]:
        orient(
            "J_Bip_C_" + seg,
            -(lean - fold) * f,
            f * (0.48 * brow + drive * (0.78 * donor.sway - 0.55 * donor.roll)),
            f * ((0.21 if jay else 0.36) * look + back),
        )
    for seg, f in [("Neck", 0.45), ("Head", 0.55)]:
        orient("J_Bip_C_" + seg, (nod + lean) * f, tilt * f, (0.79 if jay else 0.64) * look * f)
    for sg, side in [(1, "L"), (-1, "R")]:
        n = "J_Bip_" + side + "_"
        # Small clavicle shifts precede the head on listening/reply beats.
        anticip = np.interp(t + 0.115, t, look)
        rise= -.035*anticip+.62*smile
        slide=.022*anticip
        if jay:
            lead=gaussian_filter1d(strokes["G" if side=="L" else "I"]+strokes["H" if side=="L" else "L"],3)
            slide += sg*(1.6+1.45*np.interp(t+.073,t,lead))
            rise += .86*lead
        elif part=="Workshop":
            brace=wave(10.26,11.33,18.8,19.76)
            slide+=sg*(2.2+brace*(4.6 if sg>0 else 6.3)+ (1.7 if sg>0 else 5.4)*(begin-load+.47*recover))
            rise+=1.7*brace+(.65 if sg>0 else 2.25)*(load-recover)+2.3*beat(21.84,.34)*(sg<0)
        elif part=="Delivery":
            rise+=2.1*beat(6.42,.43)+.83*drive*np.sin(phase+.36)*sg-1.78*settle
            slide+=sg*(4.9*beat(6.31,.48)+(6.4*reach if sg<0 else -1.5*reach))+3.8*drive*np.cos(phase-.18)
        elif sg<0:
            slide-=4.6*bite
            rise-=3.9*bite
        orient(n+"Shoulder",0,sg*rise,slide)
        orient(
            "J_Adj_" + side + "_FaceEye",
            0.16 * nod,
            0,
            np.clip(0.51 * (anticip - look) + 0.13 * look, -12, 12),
        )
        foot = xyz(15 * sg, 34 + 4 * sg, 12.2)
        rollboot = 0 * t
        turnboot = -sg * 5 + 0 * t
        if max(stand) > 0.1:
            anchor, angle, free = foot_plant(side)
            sidecode = side.lower()
            start=0 if side=="L" else 1
            cycle=np.clip(((steps-start)%2-1.03)/.97,0,1)
            _,liftcm,bootroll,_=donor.boot(side,cycle)
            foot = blend(foot, xyz(*anchor.T, 12.25 + liftcm), stand)
            if part == "Delivery":
                # Move each boot back under the stool before lifting. The first stance
                # anchors stay in the floor coordinate system as the pelvis rises.
                draw = step(5.79 + 0.175 * sg, 6.34 + 0.175 * sg)
                plant = world(xyz(*anchor.T, 12.25 + liftcm))
                first = np.searchsorted(t, 6.79)
                plant[:first] = plant[first]
                forefoot = blend(foot, rel(plant), draw)
                forefoot[:, 2] += 2.3 * 4 * draw * (1 - draw)
                foot = forefoot
                turnboot += (-13 - yaw) * draw * (1 - step(6.7, 7.22))

            turnboot += angle * stand
            rollboot = np.clip(bootroll,-22,13)*stand
            if part == "Supper":
                squat = wave(2.54, 3.65, 4.47, 5.73)
                foot = blend(foot, xyz(19 * sg, 1 + 3 * sg, 12.25), squat)
                sit = rel(xyz(-186 + sg * 14, -135 + sg * 2, 13.45))
                foot[240:] = sit[240:]
                # Ease the loaded pivot without filtering across the cut to the couch.
                turnboot[:240] = gaussian_filter1d(turnboot[:240]+yaw[:240],1.05)-yaw[:240]
                rollboot[:240] = gaussian_filter1d(rollboot[:240],.71)
                turnboot[240:] = -sg * 6
                rollboot[240:] = 0
        knee=blend(xyz(sg*.27,1,.08),unit(donor.knee[side.lower()]),drive)
        if part=="Supper":
            knee=blend(knee,xyz(sg*1.36,.85,.08),wave(2.50,3.33,4.69,5.73))
        ik(n + "UpperLeg", n + "LowerLeg", n + "Foot", foot, knee)
        replace(n + "Foot", rot("z", turnboot) * rot("x", rollboot) * bind(n + "Foot"))
        l = side == "L"
        shoulder = fk(n + "UpperArm")[0]
        # Preserve a relaxed elbow bend, lead a gesture from the shoulder, and leave
        # the finger pad planted on the independently animated control.
        z = 0 * t
        curl = 0 * t
        palm = -14 + z
        twist = 0 * t
        spread = 0 * t
        angle = sg * (78 + z)
        if jay:
            tap = space if l else roll / 22
            goal = xyz(5.9, -90.1, 78.27 - 0.3 * space) if l else xyz(49.9, -95.4, 81.6)
            if not l:
                goal[:, 0] += 0.64 * np.sin(0.1 * roll)
            waveoff = (
                wave(10.14, 11.78, 14.17, 15.3)
                if part == "Workshop"
                else wave(2.3, 2.57, 3.98, 5.86)
                if part == "Delivery"
                else wave(20.2, 21.12, 22.53, 24.02)
            )
            if l:
                goal = blend(goal, xyz(-4.6, -85, 82 + 4 * waveoff), waveoff)
                curl += waveoff * 0.33
            else:
                curl += 0.13
                angle = sg * 69 + z
            palm = -11 + 2 * tap
        else:
            goal = xyz(305.9, 15.2, 93.1) if l else xyz(293.7, 29.5, 86.34 - 0.5 * test)
            if l:
                goal[:, 1] += 1.52 * np.sin(np.deg2rad(ring))
                goal[:, 0] -= 1.52 * np.cos(np.deg2rad(ring))
            palm = -7 + z
            angle = sg * 84 + z
            if part == "Workshop":
                waveoff = (
                    wave(8.49, 9.11, 10.1, 11.22)
                    + wave(15.55, 16.16, 17.25, 18.91)
                    + wave(28.8, 29.19, 29.95, 30.64)
                )
                if not l:
                    goal = blend(goal, world(xyz(-22, 39, 96 + 1.26 * brow)), waveoff)
                    twist -= waveoff * 34
                    curl += waveoff * 0.26
                    palm += waveoff * 17
            if part == "Delivery":
                free = wave(5.36 + .075*sg, 6.66 + .075*sg, 25, 26)
                arm_lag = np.interp(t-.085,t,gaussian_filter1d(donor.arms[sidecode][:,1],1.24)-6)
                pos = xyz(
                    sg * (24+1.5*beat(6.42,.35)) + drive * (donor.arms[sidecode][:, 0] - sg * 26) * 0.74,
                    6.2 + 18.2*beat(6.54,.40) + drive * (3.6+arm_lag * .94) + 2.3*settle - 1.05*release,
                    hipheight
                    + 1.1 + drive*(.82+.0019*arm_lag**2)
                    + drive * (donor.arms[sidecode][:, 2] - 2) * 0.78
                    + 3 * beat(6.48, 0.49),
                )
                goal = blend(goal, world(pos), free)
                palm -= free * (67 - 0.46 * drive * (donor.arms[sidecode][:, 1] - 6))
                twist += sg * free * 68
                curl += free * 0.85
                if not l:
                    goal = blend(
                        goal,
                        xyz(
                            -199.8,
                            279.63 + 0.31 * wave(12.86, 12.96, 13.04, 13.19),
                            115,
                        ),
                        reach,
                    )
                    palm += reach * (75+2.8*beat(12.985,.13))
                    twist += reach * (129-4*beat(13.01,.16))
                    curl -= reach * 0.79
            if part == "Supper":
                near = carry
                turn = step(5.04,5.95)
                package_bank = np.pi*(1-turn)
                # Follow the lower edge of the parcel with the low hand.
                edge=5.12*(1-turn)-2.56*(1-np.cos(package_bank))
                relief=wave(4.88,5.11,5.86,6.13)
                lateral=.30*relief+.73*np.sin(package_bank)
                held = box + heading.apply(
                    xyz(
                        sg
                        * (18.12 + .63*wave(10.43,10.91,11.26,11.63) + lateral + 0.83 * beat(11.45, 0.12) + 1.84 * beat(3.42, 0.135)),
                        -1+2.7*np.sin(package_bank),
                        4.13 + edge
                        + 2.38 * step(10.53, 11.27)
                        - 5.12 * (1 - step(5.04, 5.95)),
                    )
                )
                goal = blend(world(xyz(sg * 22, 8, hipheight - 14)), held, near)
                palm = -72 + near * (23 + 53 * step(4.71, 5.8))
                twist = sg * (63 + 21 * near)
                curl = 0.64 - 0.2 * near
                brace = wave(10.5,11.3,13.2,14.1)+wave(20.38,21.37,24.8,25.55)
                rest = xyz(
                    sg * (17.7 + 0.71 * smile + 5*brace),
                    36 + 1.85 * smile + 33.5*brace,
                    68.3 - 16*brace + 2.3 * smile + 0.61 * brow,
                )
                goal = blend(goal, world(rest), (1 - stand) * (1 - near))
                palm += 58 * (1 - stand) * (1 - near)
                twist -= sg * 48 * (1 - stand) * (1 - near)
                if l:
                    # Hand follows the outer edge as the lid arcs away.
                    touch = wave(11.46, 11.86, 12.76, 13.63)
                    # Trace around the near corner and let the load off the side
                    # before curling the tips up over the lip.
                    goal = blend(
                        goal,
                        handLid + xyz(0, -0.65 + 0.94 * step(11.93, 12.57), 1.21),
                        touch,
                    )
                    goal[:, 2] += 4 * beat(11.68, 0.111) + 3.91 * beat(13.16, 0.18)
                    goal[:, 0] += 3.2 * beat(11.59, 0.11)
                    goal[:, 1] -= 7.1 * beat(11.66, 0.145)
                    twist += touch * 22
                    palm += touch * (12 + 9 * step(12.04, 12.59))
                    curl -= touch * 0.53
                else:
                    # Free the toppings, pick up the loose eighth and follow the jaw.
                    scrape = wave(21.24, 22.35, 23.02, 23.74)
                    # Follow the free upper rim. The lower lobe slips away first.
                    # Ride the outside of the upper lobe as it hinges down.
                    flap = obj["Spill"]
                    wipe = step(22.19, 23.13)
                    follow = rot("x", -flap[:, 3]).apply(
                        xyz(5.4, -8.15 + 2.0 * wipe, 2.2)
                    )
                    topping = rel(flap[:, :3] + follow) + xyz(
                        -2.6 + 2.6 * wipe,
                        -2.95 + 1.5 * wipe,
                        3.02 + 2.03 * beat(22.86, 0.12),
                    )
                    topping[:, 2] += 2.51 * step(22.99, 23.19) + 3.6 * beat(23.42, 0.14)
                    goal = blend(goal, world(topping), scrape)
                    palm += scrape * (9 - 5 * wipe)
                    curl -= scrape * 0.39
                    head = "J_Bip_C_Head"
                    hp, hq = fk(head)
                    mouth = hp + (hq * bind(head).inv()).apply(xyz(0, 10, 0.9))
                    up = step(24.37, 25.61)
                    pinch = wave(25.42, 25.72, 25.83, 26.18)
                    # The crust dips, then turns a little to separate the mouthful.
                    pitchSlice = (
                        -5.7 * wave(24.57, 25.22, 25.71, 26.16)
                        + 6.6 * beat(25.99, 0.148)-2.6*beat(26.26,.18)+2*beat(31.25,.42)
                        + 2 * step(26.09, 26.56) -6*beat(28,.83)+5*beat(35.7,.69)
                    )
                    turnSlice = (
                        -108 * up - 3.4 * beat(25.95, 0.121) + 2.2 * beat(27.24, 0.41)
                    )
                    lap=step(26.68,28.64)-.66*wave(30.11,31.25,31.77,32.85)-.38*wave(36.81,37.43,37.88,39.1)
                    turnSlice-=9.8*wave(24.96,25.58,25.94,26.81)
                    turnSlice+=7.8*lap+4.6*beat(31.19,.63)
                    snack = blend(
                        mouth
                        + xyz(
                            -1.10 + 3.25 * pinch,
                            1.22 - 3.71 * pinch,
                            -0.94 + 0.26 * pinch,
                        ),
                        xyz(
                            -17 -3.6*lap + 2.61 * smile + 5.2*beat(31.39,.79) - 2.8*beat(34.63,.65),
                            29 -4.6*lap + 2.61 * smile + 7*beat(31.21,.71) + 2.9*beat(37.6,.87),
                            80 -11.2*lap + 2.36 * smile + 11*wave(25.9,26.7,27.6,29.71)+8.2*beat(31.04,.78)+4.6*beat(38.1,.81),
                        ),
                        step(25.85, 26.98),
                    )
                    pick = blend(rel(box), snack, up)
                    pick[:, 2] += 9 * wave(24.39, 24.64, 24.77, 25.25)
                    # Arc the crust up to the lips, a small roll reveals the
                    # toppings. Ease the held edge back as his jaw closes.
                    plate_tilt=8.7*wave(24.61,25.17,25.62,26.38)+3.2*beat(26.71,.28)-3.8*lap
                    xform(
                        "Slice",
                        world(pick),
                        pitchSlice+180 * (1 - step(5.04, 5.95)),
                        plate_tilt,
                        yaw + turnSlice,
                    )
                    # A soft compression as the lips close, slight recoil on release.
                    shape=1-.255*beat(25.777,.105)+.049*beat(26.024,.132)
                    obj["Slice"]=np.c_[obj["Slice"],1+z,1-.032*beat(25.814,.1),shape]
                    obj["Bitten"] = obj["Slice"].copy()
                    vis["Bitten"] = [(0, False), (619, True)]
                    vis["Slice"] = [(0, True), (619, False)]
                    # Roll the palm under the crust after the wedge clears the tray.
                    cradle = step(24.53, 25.29)
                    # Keep the pads registered in the slice coordinate system.
                    foodrot = rot("z", turnSlice) * rot("y",-plate_tilt) * rot("x", -pitchSlice)
                    grip = pick + foodrot.apply(
                        blend(
                            xyz(-5.6, -13.36, 4.61), xyz(-5.03, -11.19, -0.39), cradle
                        )
                    )
                    grip[:, 2] += 0.45 * beat(24.48, 0.12) + 1.6 * beat(23.87, 0.16)
                    taking = step(23.48, 24.31)
                    goal = blend(goal, world(grip), taking)
                    palm += taking * (-9 + 20 * cradle + 33*wave(25,25.59,25.97,26.62))
                    angle += taking * (-9 - 42 * cradle + turnSlice + 113 * up + 26*wave(25,25.58,25.98,26.73))
                    curl += taking * 0.41
                    twist += taking * (-11 + 148 * cradle - .6*plate_tilt)
        if not jay and part=="Workshop" and l:
            torque=wave(9.06,9.50,9.83,10.39)
            twist-=14*torque+3.6*beat(9.91,.14)
            palm+=6*torque-3*beat(9.25,.19)
        if not jay and part == "Workshop" and not l:
            # Approach the spring from above. Keep the index tip as the
            # anchor and let the other fingers fold away from the faceplate.
            hover = wave(20.54, 21.29, 22.74, 23.83)
            palm -= (3.2 + 4.3 * test-1.4*beat(21.75,.18)) * hover
            angle -= (13.6+2.2*test)*hover
            twist -= (10+4.2*test-4.9*beat(21.46,.22)) * hover
        if part == "Supper" and not jay:
            palm = palm * (1 - near) + near * (
                -24 + 15 * step(4.04, 5.7) - 23 * step(10, 10.92)
            )
            twist = twist * (1 - near) + (90+10*np.sin(2*package_bank)) * near
            angle = angle * (1 - near) + sg * 91 * near
            curl = curl * (1 - near) + 0.13 * near
        if part == "Supper" and not jay and l:
            palm -= 17 * wave(11.39, 11.84, 11.97, 12.6)
        rr = rot("z", angle) * rot("y", -sg * palm) * rot("x", twist) * bind(n + "Hand")
        if not jay and part == "Delivery":
            loose = free * (1 - reach if not l else 1)
            # Back of hand faces out, thumb leading, wrist trails forearm.
            pendulum = 1.04 * drive * np.interp(t-.095,t,arm_lag)
            fall = (
                rot("x", pendulum + 9 + 10 * beat(6.59, 0.49))
                * rot("z", -sg * 7)
                * rot("y", sg * 93)
                * bind(n + "Hand")
            )
            rr = Rot.from_rotvec((fall * rr.inv()).as_rotvec() * loose[:, None]) * rr
        replace(n + "Hand", rr)
        if jay:
            articulated = [("type", 1)]
            force = 0
        elif part == "Supper":
            articulated = [
                ("side", near),
                ("support", near * wave(3.96, 4.74, 10.13, 10.94)),
            ]
            if l:
                articulated.append(("lip", touch))
            else:
                articulated.extend([("lip", scrape), ("food", taking)])
            force = 0.35 * smile + 0.38 * near
        else:
            active = 1 - free if part == "Delivery" else 1 + z
            articulated = [
                (
                    "dial" if l else "switch",
                    active * (1 - waveoff if part == "Workshop" and not l else 1),
                )
            ]
            if not l:
                articulated.append(("release", reach))
            force = 0.28 * curl + (0.51*test if not l else 0.55*gaussian_filter1d(np.minimum(1,np.abs(np.gradient(ring))*0.6),1.4)) + (0.42*reach if not l else 0)
        if not jay and part=="Delivery":
            force+=loose*(.24*drive+.13*drive*np.tanh(arm_lag/11)+.31*beat(6.9,.45))
        tool=part=="Workshop" and not jay and not l
        if tool:
            working,fist=work.grasp(t,wave)
            articulated.extend([("ready",working),("wrench",fist)])
            force=force*(1-working)+.24*fist*(beat(13.84,.48)+beat(16.9,.36))
        articulate(orient, n, sg, t, articulated, force)
        if part == "Supper" and not jay and not l:
            # Oppose the thumb to the finger pads over the top of the crust.
            for phalanx, angle_down in [("Thumb2", 32), ("Thumb3", 24)]:
                joint = n + phalanx
                replace(
                    joint,
                    rot("z", cradle * 34 * (phalanx == "Thumb2"))
                    * rot("y", angle_down * cradle)
                    * fk(joint)[1],
                )
        if jay:
            a, d = ("H", "G") if l else ("L", "I")
            waveoff = waveoff * (1.0 if l else 0.27)
            # Moving metacarpals. Relax the MCPs to ride the upper key surface
            # while DIP/PIP timing gives each fingertip its own arc.
            grip = strokes[a] + strokes[d]
            rocking = gaussian_filter1d(grip, 1.7)
            rr = (
                rot("z", sg * (81.5 - 0.83 * rocking))
                * rot("y", sg * (1.78 + 1.75 * rocking - 8 * waveoff))
                * rot("x", sg * (7 * waveoff + 2.1 * np.interp(t-.05,t,rocking) + .95*strokes[d] - .9 * strokes[a]))
                * bind(n + "Hand")
            )
            replace(n + "Hand", rr)
            wrist = rel(
                xyz(
                    (3.45 if l else 14.21) - sg * (3.4 * waveoff + 0.21 * rocking),
                    -85.23 + 5 * waveoff - 0.17 * rocking + .38*(1-gaussian_filter1d(np.minimum(grip*3,1),4.6)*2)*beat(8.8,1.1),
                    82.90 + 4.1 * waveoff - 0.38 * rocking + 0.13 * smile,
                )
            )
            # Rest the thumbs at different heights. Opposition increases briefly
            # with a stroke from the index and releases as the wrist returns.
            restthumb=np.interp(t-.051,t,rocking)
            orient(n+"Thumb1",26-3*restthumb+(2 if l else -1),sg*(18+3*restthumb),sg*(-32+1.2*restthumb))
            orient(n+"Thumb2",0,sg*(32+3.7*restthumb))
            for i, fi in enumerate(digits[:4]):
                hit = strokes[a if i == 0 else d] if i < 2 else z
                anticip = np.interp(t + 0.127, t, hit)
                other = strokes[d if i == 0 else a]
                # Anatomical coupling is strongest between ring and middle.
                # Their release lags the attack and the little finger stays curled.
                follow=np.interp(t-[0,.016,.057,.097][i],t,strokes[d]+.46*strokes[a])
                stretch=wave(5.19+.056*i,5.53+.056*i,6.24+.041*i,6.74+.042*i)
                joint = n + fi + "1"
                # Let the terminal phalanx trail the middle joint. Let the cap
                # travel only after the fingertip makes contact.
                flex = 7.8 * anticip - 4.8 * hit + 1.52 * rocking + (1.7+i*.65)*waveoff + 1.3*np.interp(t-.026*i,t,other)+[0,0,5.5,7.3][i]*(follow-.56*stretch)
                orient(n + fi + "2", 0, sg * (poses["type"][i][1] + flex))
                orient(
                    n + fi + "3",
                    0,
                    sg * (poses["type"][i][2] + 0.48 * np.interp(t - 0.036, t, flex)),
                )
                tip = fk(n + fi + "3_end")[0] - fk(joint)[0]
                origin = wrist + fk(joint)[0] - fk(n + "Hand")[0]
                xgoal = (
                    [4.36, 1.4, -0.94, -3.17] if l else [13.24, 16.2, 18.52, 20.74]
                )[i]
                dx = 20 - xgoal - origin[:, 0] + sg * (3.4 * waveoff + [0,0,-.16,-.44][i]*(stretch-follow) )
                dist = (
                    78.30
                    - base[:, 2]
                    + (1 - smooth(hit / 0.64))
                    * ([0.63, 0.84, 1.0, 1.20][i] + [0.37,.27,.06,.03][i]*other + .83*anticip + [0,0,.57,-.25][i]*follow + [0,0,-.19,.28][i]*stretch)
                    - 0.29 * smooth((hit - 0.64) / 0.36)
                    + waveoff * (4.74 + i * 0.27)
                    - origin[:, 2]
                )
                v = xyz(
                    dx,
                    np.sqrt(np.maximum(0.01, (tip**2).sum(1) - dx**2 - dist**2)),
                    dist,
                )
                a0, b0 = unit(tip), unit(v)
                replace(
                    joint,
                    Rot.from_quat(unit(np.c_[np.cross(a0, b0), 1 + (a0 * b0).sum(1)]))
                    * fk(joint)[1],
                )
            goal = world(wrist + fk(n + "Index3_end")[0] - fk(n + "Hand")[0])
        elif part != "Supper":
            if l:
                rr = rot("z", ring * active) * rr
                replace(n + "Hand", rr)
                # Work in the dial frame. Two opposing pads on the lip, a
                # trailing middle finger on the next knurl. Relax on release.
                hub = xyz(305.9, 15.2, 92.52)
                if part=="Workshop":
                    brace=wave(10.37,11.64,18.55,19.75)
                    hub=blend(hub,xyz(313.86,-37.75,101.31),brace)
                    hub[:,2]+=15.6*4*brace*(1-brace)
                    fixed=heading.inv()*rot("z",-28)*rot("y",4)*bind(n+"Hand")
                    rr=Rot.from_rotvec((fixed*rr.inv()).as_rotvec()*brace[:,None])*rr
                    replace(n+"Hand",rr)
                a = fk(n + "Index3_end")[0]
                d = fk(n + "Thumb3_end")[0]
                axis = a - d
                axis[:, 2] = 0
                axis = unit(axis)
                center = (a + d) * 0.5
                for fi, across, sideways, down in [
                    ("Index", 4.21, 0, -0.08),
                    ("Thumb", -4.21, 0, 0.14),
                    ("Middle", 3.68, 2.72, 0.06),
                ]:
                    joint = n + fi + "1"
                    vec = fk(n + fi + "3_end")[0] - fk(joint)[0]
                    aim0 = (
                        center
                        + axis * across
                        + np.cross(axis, [0, 0, 1]) * sideways
                        + xyz(0, 0, down)
                        - fk(joint)[0]
                    )
                    x0, y0 = unit(vec), unit(aim0)
                    delta = Rot.from_quat(
                        unit(np.c_[np.cross(x0, y0), 1 + (x0 * y0).sum(1)])
                    )
                    replace(
                        joint,
                        Rot.from_rotvec(delta.as_rotvec() * active[:, None])
                        * fk(joint)[1],
                    )
                target = rel(hub) - center + fk(n + "Hand")[0]
                wrist = blend(rel(goal), target, active)
                goal = world(wrist + fk(n + "Index3_end")[0] - fk(n + "Hand")[0])
            else:
                if part == "Workshop":
                    pre = z.copy()
                    for start in [
                        1.8,
                        4.21,
                        8.1,
                        20.18,
                        22.03,
                        24.14,
                        27.75,
                        33.51,
                    ]:
                        pre += wave(
                            start - 0.64, start - 0.19, start + 0.32, start + 0.72
                        )
                    goal = blend(
                        xyz(
                            293.7 - 2.18 * (1 - pre),
                            29.5 + 0.43 * (1 - pre),
                            86.87 - 0.50 * test + 2.39 * (1 - pre),
                        ),
                        goal,
                        waveoff,
                    )
                    for j, val in enumerate([14, 28, 14], 1):
                        orient(
                            n + "Index" + str(j),
                            0,
                            sg * (working*poses["ready"][0][j-1]+working*fist*(poses["wrench"][0][j-1]-poses["ready"][0][j-1])+(1-working)*(val + [7,-7,-4][j-1]*test + 4*waveoff + [3,6,2][j-1]*(1-pre))),
                            sg * (2+3*pre)*(1-working) * (j == 1),
                        )
                else:
                    goal = blend(goal, xyz(291.52, 29.93, 89.26), active)
                wrist = rel(goal) - (fk(n + "Index3_end")[0] - fk(n + "Hand")[0])
        else:
            wrist = rel(goal) - (fk(n + "Index3")[0] - fk(n + "Hand")[0])

        if not jay and part == "Supper":
            # Hold the carton with the palm vertical, edge rolled onto two
            # lower pads. As the base seats, uncurl them before moving away.
            # Cup the lower edge with the last two digits; oppose the thumb on the lid.
            # Solve in carton coordinates about the first knuckle, preserving phalanx lengths.
            for fi, sidewall, goalz in [
                ("Thumb", 12.35, 6.26),
                ("Middle", 17.27, 1.73),
                ("Ring", 16.86, -0.58),
                ("Little", 14.67, -0.95),
            ]:
                joint = n + fi + "1"
                a = fk(joint)[0]
                v = fk(n + fi + "3_end")[0] - a
                anchor = fk(n + "Index3")[0]
                want = (
                    rel(box)
                    + xyz(sg * (sidewall + lateral), 0, goalz + edge - 5.12 * (1 - step(5.04, 5.95)))
                    - rel(goal)
                    + anchor
                    - a
                )
                length = np.linalg.norm(v, axis=1)
                want[:, 1] = np.sqrt(
                    np.maximum(0.1, length**2 - want[:, 0] ** 2 - want[:, 2] ** 2)
                )
                x, y = unit(v), unit(want)
                swing = Rot.from_quat(unit(np.c_[np.cross(x, y), 1 + (x * y).sum(1)]))
                bend = near
                if fi != "Thumb":
                    bend = near * wave(3.94, 4.38, 10.57, 11.23)
                bend = bend * (1-.92*relief)
                if fi=="Thumb":
                    # Lift the saddle of the thumb over the rolled cardboard rim.
                    j2=n+"Thumb2"
                    support=wave(3.19,3.68,11.37,11.81)*(1-relief)

                replace(
                    joint,
                    Rot.from_rotvec(swing.as_rotvec() * bend[:, None]) * fk(joint)[1],
                )
                if fi=="Thumb":
                    replace(joint,rot("y",sg*13*support)*fk(joint)[1])
                    replace(j2,rot("y",-sg*20*support)*fk(j2)[1])
            wrist = rel(goal) - (fk(n + "Index3")[0] - fk(n + "Hand")[0])
            if not l:
                # Work relative to the bread. Angle the thumb down just over
                # the crust, tuck the middle finger beneath and relax the rest.
                for fi, pad in [
                    ("Thumb", (-3.26, -12.84, 2.71)),
                    ("Middle", (-6.38, -8.28, -0.71)),
                    ("Ring", (-5.43, -8.52, -2.36)),
                    ("Little", (-4.28, -8.32, -3.88)),
                ]:
                    joint = n + fi + "1"
                    start = fk(joint)[0]
                    vec = fk(n + fi + "3_end")[0] - start
                    to = (
                        pick
                        + foodrot.apply(xyz(*pad))
                        - wrist
                        - (start - fk(n + "Hand")[0])
                    )
                    one, two = unit(vec), unit(to)
                    delta = Rot.from_quat(
                        unit(np.c_[np.cross(one, two), 1 + (one * two).sum(1)])
                    )
                    replace(
                        joint,
                        Rot.from_rotvec(delta.as_rotvec() * cradle[:, None])
                        * fk(joint)[1],
                    )
        if not jay and part == "Delivery":
            wrist = blend(wrist, rel(goal), free * (1 - reach))
        if tool:
            rat=obj["Ratchet"]
            turn=rot("z",rat[:,5])
            # Swivel the entire grip around the round handle. Extend the wrist in line with the upward lift, then relax into torque.
            roll_grip=turn*rot("x",work.swivel(t,wave))
            rack=heading.inv()*roll_grip*rot("z",-99)*rot("y",-6)*bind(n+"Hand")
            rr=Rot.from_rotvec((rack*rr.inv()).as_rotvec()*working[:,None])*rr
            replace(n+"Hand",rr)
            grip=rat[:,:3]+turn.apply(xyz(-14.9,0,4.3))
            # Thumb wraps against the underside, across the index pad.
            thumb=n+"Thumb1"
            v=fk(n+"Thumb3_end")[0]-fk(thumb)[0]
            lead=heading.inv().apply(roll_grip.apply(xyz(2.74,5.86,-4.86)))
            x0,y0=unit(v),unit(lead)
            oppose=Rot.from_quat(unit(np.c_[np.cross(x0,y0),1+(x0*y0).sum(1)]))
            replace(thumb,Rot.from_rotvec(oppose.as_rotvec()*fist[:,None])*fk(thumb)[1])
            mount=grip+roll_grip.apply(xyz(-1.08,-5.95,3.99))
            wrist=blend(wrist,rel(mount),working)
            wrist[:,2]+=6.4*working*(1-fist)+51*working*(1-working)
            goal=world(wrist+fk(n+"Index3_end")[0]-fk(n+"Hand")[0])
        if jay and not l and part=="Workshop":
            ball=wave(24,24.77,26.97,27.48)
            for i,fi in enumerate(digits):
                for j,flex in enumerate(poses["scroll"][i][:3],1):
                    joint=n+fi+str(j)
                    old=fk(joint)[1]
                    orient(joint,poses["scroll"][i][4] if j==1 else 0,sg*(flex+(.19*roll if i<2 else 0)),sg*poses["scroll"][i][3] if j==1 else 0)
                    replace(joint,Rot.from_rotvec((fk(joint)[1]*old.inv()).as_rotvec()*ball[:,None])*old)
            r=rot("z",-51)*rot("y",4)*bind(n+"Hand")
            rr=Rot.from_rotvec((r*rr.inv()).as_rotvec()*ball[:,None])*rr
            replace(n+"Hand",rr)
            v=xyz(49.2,-95.3+.036*roll,82.02+.007*roll)
            wrist=blend(wrist,rel(v)+fk(n+"Hand")[0]-fk(n+"Index3_end")[0],ball)
            wrist[:,2]+=10*ball*(1-ball)
            goal=world(wrist+fk(n+"Index3_end")[0]-fk(n+"Hand")[0])
        pole = xyz(sg * 0.54, -0.58, -0.87)
        if tool: pole=blend(pole,xyz(-.71,-.6,-.96),working)
        if not jay:
            # Avoid a singular elbow plane when the wrist returns close to
            # the chest or moves straight below the shoulder. Make space at
            # the ribs, and keep the supporting elbow soft on the turn.
            if part=="Supper":
                foldback=(1-near)*(1-touch if l else (1-scrape)*(1-taking))
                pole=blend(xyz(sg*.73,-.54,-.89),xyz(sg*1.06,-.76,-.32),foldback)
                pole=blend(pole,unit(donor.elbow[side.lower()]),drive*.24*near)
                if not l:
                    pole=blend(pole,xyz(.93*sg,-.19,-1),step(24.38,25.15))
            if part=="Delivery":
                pole=blend(pole,xyz(sg*.38,-1,-.3),loose)
                pole=blend(pole,unit(donor.elbow[sidecode]),drive*loose)
                pole=blend(pole,xyz(sg*.54,-.88,-.49),reach)
                pole=blend(pole,xyz(sg*1.17,-.76,-.25),wave(5.13,5.9,6.34,7.12))
        steer=.29*brace if not jay and part=="Workshop" and l else 0*t
        if not jay and part=="Delivery":
            steer=.38*loose+.36*reach
        if tool:
            steer=.49*working+.45*hover
            pole[:,0] += -.22*load+.15*recover
        if not jay and part=="Supper" and not l:
            steer=.78*wave(24.8,25.48,26.1,26.9)
        pole=mechanics.elbow_plane(pole,shoulder,wrist,fk(n+"Middle1")[0]-fk(n+"Hand")[0],steer)
        ik(n + "UpperArm", n + "LowerArm", n + "Hand", wrist, pole)
        mechanics.pronate(fk,bind,replace,n,rr)
        err = np.linalg.norm(
            world(
                fk(n + ("Index3" if not jay and part == "Supper" else "Index3_end"))[0]
            )
            - goal,
            axis=1,
        )
        if part == "Supper" and not jay:
            for x in [3.9, 4.53, 5.9, 11.87, 12.5] if l else [22.6, 24.46, 25.6]:
                j = round(x * 24)
                print(
                    x,
                    "shoulder",
                    shoulder[j].round(),
                    "goal",
                    rel(goal)[j].round(),
                    "wrist",
                    wrist[j].round(),
                    "hip",
                    fk(hips)[0][j].round(),
                )
            print(
                name,
                side,
                "hand residual (cm)",
                [
                    (x, round(float(err[round(x * 24)]), 1))
                    for x in [3.9, 4.53, 5.9, 8, 11.87, 12.5, 22.6, 24.46, 25.6]
                ],
            )
        else:
            print(name, side, "residual", np.percentile(err, [0, 50, 98]).round(1))
    return dict(
        bones={k: v.round(8).tolist() for k, v in tracks.items()},
        curves=face(part, jay, t, smile, brow, blinks),
    )


def make(name):
    scratch.mkdir(exist_ok=True, parents=True)
    global t, N, part
    part = name
    N = parts[name] + 1
    t = np.arange(N) / 24
    stamps = approach()
    cast = {"Jay": bake(True), "Ryder": bake(False)}
    out = dict(
        characters=cast,
        visibility=vis,
        times=stamps,
        objects={k: v.round(5).tolist() for k, v in obj.items()},
    )
    with gzip.open(scratch / (part + ".json.gz"), "wt") as f:
        json.dump(out, f, allow_nan=False, separators=(",", ":"))


if __name__ == "__main__":
    for name in sys.argv[1:] or parts:
        make(name)
