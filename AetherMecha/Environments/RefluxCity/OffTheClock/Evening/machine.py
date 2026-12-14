"""Service ratchet and indexed test flange. Axial sections in metres."""

from pathlib import Path

exec(
    (Path(__file__).resolve().parent.parent / "Contacts/fabricate.py")
    .read_text()
    .split("for script in [")[0]
)
tray = V((3.059, 0.263, 0.910))
park = V((3.068, 0.392, 0.898))
annulus(
    tray,
    [(0, 0.009), (0, 0.029), (0.002, 0.029), (0.003, 0.026), (0.003, 0.009)],
    "BrushedMetal",
)
for i in range(6):
    a = i * pi / 3
    o = tray + 0.024 * (X * cos(a) + Y * sin(a))
    c(o + 0.003 * Z, o + 0.004 * Z, 0.002, "Frame", 8)
# Two supports, clear of the hand and the switch
for dx in (0, 0.063):
    p = park - X * dx
    c(p - 0.058 * Z, p - 0.002 * Z, 0.010, "Steel")
    c(p - 0.058 * Z, p - 0.052 * Z, 0.015, "Cast")
    c(p - 0.002 * Z, p, 0.016, "Rubber")
    if dx:
        c(p, p + 0.042 * Z, 0.0085, "Steel")
        b(p + 0.043 * Z, (0.019, 0.027, 0.006), "Rubber")
part("ServiceRail", 0.00032)
p = tray + Z * 0.003
spindle(p, Z, [(0, 0.011), (0.002, 0.013), (0.012, 0.013), (0.014, 0.011)], "Steel", 6)
c(p + 0.014 * Z, p + 0.016 * Z, 0.007, "Zinc")
b(p + Z * 0.0162, (0.012, 0.002, 0.0004), "Ochre")
part("Adjuster", 0.00023, tuple(p))
# The socket cavity clears the cap and terminates above its witness mark
p = park
annulus(
    p,
    [
        (0, 0.0138),
        (0, 0.016),
        (0.001, 0.017),
        (0.019, 0.017),
        (0.024, 0.013),
        (0.031, 0.013),
        (0.031, 0.006),
        (0.019, 0.006),
        (0.019, 0.0138),
    ],
    "BrushedMetal",
    48,
)
annulus(
    p, [(0.001, 0.0136), (0.001, 0.015), (0.018, 0.015), (0.018, 0.0136)], "Zinc", 6
)
for h in (0.004, 0.006, 0.027, 0.0285):
    hoop(p + Z * h, X, Y, 0.0169 if h < 0.01 else 0.0129, 0.00042, "Steel")
c(p + 0.021 * Z, p + 0.055 * Z, 0.008, "Steel", 4)
b(p + Z * 0.015 - Y * 0.017, (0.002, 0.0006, 0.007), "Ochre")
part("Socket", 0.00015, tuple(p))
p = park
annulus(
    p,
    [
        (0.033, 0.008),
        (0.033, 0.018),
        (0.035, 0.021),
        (0.050, 0.021),
        (0.052, 0.019),
        (0.052, 0.008),
    ],
    "Zinc",
)
annulus(p, [(0.052, 0.008), (0.052, 0.017), (0.054, 0.017), (0.054, 0.008)], "Steel")
c(p + 0.054 * Z, p + 0.057 * Z, 0.0075, "Ochre", 32)
for i in range(8):
    a = i * tau / 8
    q = p + 0.013 * (X * cos(a) + Y * sin(a))
    c(q + Z * 0.054, q + Z * 0.055, 0.00135, "Frame", 6)
q = p + Z * 0.043
plaque(q - X * 0.030, X, Y, 0.047, 0.022, 0.006, 0.014, "Zinc")
b(q - X * 0.025 + Z * 0.009, (0.012, 0.014, 0.005), "Cast")
b(q - X * 0.026 + Z * 0.012 + Y * 0.004, (0.010, 0.015, 0.003), "Teal")
spindle(
    q,
    -X,
    [(0.043, 0.009), (0.069, 0.007), (0.091, 0.009), (0.105, 0.010)],
    "BrushedMetal",
)
spindle(
    q,
    -X,
    [
        (0.092, 0.011),
        (0.096, 0.013),
        (0.101, 0.012),
        (0.148, 0.0125),
        (0.181, 0.0118),
        (0.193, 0.0135),
        (0.198, 0.010),
    ],
    "Rubber",
)
for i in range(19):
    a = i * tau / 19
    n = Y * cos(a) + Z * sin(a)
    c(q - X * 0.103 + n * 0.012, q - X * 0.182 + n * 0.0117, 0.00075, "Frame", 8)
for h in (0.093, 0.098, 0.19, 0.193):
    c(
        q - X * h,
        q - X * (h + 0.0017),
        0.0136,
        "Ochre" if h in (0.098, 0.19) else "Zinc",
    )
c(q - X * 0.198, q - X * 0.200, 0.009, "Steel")
part("Ratchet", 0.00024, tuple(park))
(root / "Machine.json").write_text(json.dumps(fab.modules, indent=2))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Ratchet.blend"), compress=True)
