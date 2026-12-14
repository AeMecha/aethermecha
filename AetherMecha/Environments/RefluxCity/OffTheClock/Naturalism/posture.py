"""Uncropped FK rehearsal and conservative prop-space registration checks."""

from measure import mark, np, p, rehearsal
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from contextlib import redirect_stdout
import json, io

folder = (
    Path(__file__).resolve().parents[4] / "Renders/RefluxCity/OffTheClock/Naturalism"
)
report = {}
chart = Image.new("RGB", (1440, 920), "#0a1019")
pen = ImageDraw.Draw(chart)
font = ImageFont.truetype("DejaVuSans.ttf", 14)
for row, (name, frames) in enumerate(
    [
        ("Delivery", [138, 146, 153, 162, 172, 185, 206, 236, 279, 311]),
        ("Supper", [96, 116, 134, 144, 156, 178, 198, 219, 260, 273]),
    ]
):
    with redirect_stdout(io.StringIO()):
        rehearsal(name)
    start = 455 * row
    pen.text(
        (12, 8 + start),
        name.upper()
        + "     /     RYDER     •     BODY SPACE    /    FRONT + SIDE     •     CYAN LEFT    /    AMBER RIGHT     •     LOCAL FRAME NUMBERS",
        font=font,
        fill="#8fb3cd",
    )
    stats = report[name] = {}
    for n in [
        "L_Hand",
        "R_Hand",
        "L_LowerArm",
        "R_LowerArm",
        "L_UpperArm",
        "R_UpperArm",
        "R_Foot",
        "L_Foot",
        "C_Head",
    ]:
        q = p.heading * p.fk("J_Bip_" + n)[1]
        angles = (q[1:] * q[:-1].inv()).magnitude() * 180 / np.pi
        if name == "Supper":
            angles[239] = 0
        stats[n] = [int(angles.argmax()), round(float(angles.max()), 3)]
    if name == "Supper":
        r = (p.heading * p.rot("y", -p.obj["Carton"][:, 4])).inv()
        margins = []
        for b in "RL":
            for k in ["Thumb", "Index", "Middle", "Ring", "Little"]:
                for j in ["1", "2", "3", "3_end"]:
                    loc = r.apply(mark(b + "_" + k + j) - p.box)
                    dist = np.max(np.abs(loc - [0, 0, 2.7]) - [16.4, 16.4, 2.7], axis=1)
                    margins.append(float(dist[90:275].min()))
        stats["min_carton_landmark_gap_cm"] = round(min(margins), 3)
        assert min(margins) > 0
    for i, f in enumerate(frames):
        cx = 72 + i * 144
        pen.text((cx - 14, start + 34), str(f), font=font, fill="#dce3f0")
        for view in range(2):
            floor = start + 237 + 208 * view
            pen.line((cx - 65, floor, cx + 65, floor), fill="#425970")

            def point(n):
                v = p.fk("J_Bip_" + n)[0][f]
                return (
                    cx + v[view] * (-1 if not view else 1) - 14 * view,
                    floor - v[2],
                )

            def chain(points, color):
                coords = [point(n) for n in points]
                pen.line(coords, fill=color, width=3)
                for x, y in coords:
                    pen.ellipse((x - 2, y - 2, x + 2, y + 2), fill=color)

            chain(
                ["C_Hips", "C_Spine", "C_Chest", "C_UpperChest", "C_Neck", "C_Head"],
                "#9aacc0",
            )
            for side, color in [("L_", "#6ce0ea"), ("R_", "#ffad75")]:
                chain(
                    ["C_UpperChest"]
                    + [
                        side + n for n in ["UpperArm", "LowerArm", "Hand", "Index3_end"]
                    ],
                    color,
                )
                chain(
                    ["C_Hips"] + [side + n for n in ["UpperLeg", "LowerLeg", "Foot"]],
                    color,
                )
            x, y = point("C_Head")
            pen.ellipse((x - 8, y - 16, x + 8, y + 3), outline="#aebbd4", width=2)
chart.save(folder / "Posture.png")
chart.resize((960, 614)).save(p.scratch / "posture.jpg", quality=94)
(folder / "Posture.json").write_text(json.dumps(report, indent=2) + "\n")
print(report)
