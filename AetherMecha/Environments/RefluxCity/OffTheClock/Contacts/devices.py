# Reuse the approved surrounding meshes verbatim. Move the repair drawing,
# pen and bearings onto the free portion of the shelf directly below the table.
def table(x, y, z):
    if -2.181 < x < -1.67 and -1.16 < y < -0.87:
        return x + 0.222, y + 0.204, z + 0.0175 - 0.275
    return x, y + 0.204, z + 0.0175


s = src[src.index("    plaque((-1.85, -1.03") : src.index('    part("Supper"')]
a, t = s.split("    plaque((-1.84,")
d, h = t.split("    for i in range(2):")
exec("if True:\n" + a, globals())
remap(0, lambda x, y, z: (x, y + 0.204, z + 0.0175))
split_at = len(fab.verts)
exec("if True:\n    plaque((-1.84," + d, globals())
remap(split_at, lambda x, y, z: (x + 0.222, y + 0.204, z + 0.0175 - 0.275))
split_at = len(fab.verts)
exec("if True:\n    for i in range(2):" + h, globals())
remap(split_at, lambda x, y, z: (x, y + 0.204, z + 0.0175))
part("ServiceTable", 0.001)
tx = (base / "fixtures.py").read_text()
exec(tx[tx.index("# Bearings") : tx.index("for x in (-0.97")], globals())
remap(0, table)
exec(tx[tx.index("# keyed") :].split("for i in [0, 1]:")[0], globals())
part("ServiceSketch", 0.00045)
tx = (
    (prior / "keepsakes.py")
    .read_text()
    .split("# Slim cantilevered")[1]
    .split("\n", 1)[1]
)
key = next(l for l in tx.splitlines() if l.startswith("b((0.059, -0.901"))
tx = tx.replace(key, "").replace('part("DeskLife"', 'part("Deck"')
tx = tx.replace("0.761))", "0.748))").replace(
    '0.03, 0.028, "Cast"', '0.03, 0.006, "Cast"'
)
tx = tx[: tx.index("spindle(")] + tx[tx.index("for x in (0.42") :]
tx = tx.split('part("DeskLife"')[0].split('part("Deck"')[0]
# Split the keyboard bed round the travel of the space bar.
tx = tx.replace(
    "0.758), X, Y, 0.558, 0.175, 0.016, 0.023",
    "0.755), X, Y, 0.558, 0.175, 0.016, 0.017",
)
exec(tx, globals())
b((0.119, -0.977, 0.766), (0.522, 0.128, 0.005), "Black")
b((0.059, -0.901, 0.7649), (0.094, 0.012, 0.002), "Rubber")
for i, row in enumerate(["1234567890-+", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]):
    for j, ch in enumerate(row):
        x = -0.134 + (j + 1) * 0.0296
        flat(ch, (x, -1.025 + i * 0.031, 0.7833), 0.007, 0.005, "Frame")
annulus(
    (0.499, -0.954, 0.775),
    [(-0.024, 0.037), (-0.024, 0.046), (0.005, 0.041), (0.005, 0.037)],
    "Rubber",
)
part("Deck", 0.0006)
exec(key, globals())
part("Space", 0.0008, (0.059, -0.901, 0.776))
spindle(
    (0.499, -0.954, 0.779),
    Z,
    [(0.036 * sin(j * pi / 32), 0.036 * cos(j * pi / 32)) for j in range(-6, 16)],
    "Red",
    40,
)
c((0.499, -0.954, 0.814), (0.499, -0.954, 0.8154), 0.004, "Spare")
part("Trackball", 0, (0.499, -0.954, 0.779))
# Add a collar with indexing holes, and a sprung diagnostic button.
tx = (prior / "shop.py").read_text().split('part("SwingTray"')[0]
tx = tx.replace("    x = 2.937", "    if j==2: continue\n    x = 2.937")
exec(tx, globals())
o = V((2.937, 0.295, 0.841))
annulus(o, [(0, 0.0195), (0, 0.025), (0.01, 0.025), (0.01, 0.0195)], "Frame", 32)
hoop(o + Z * 0.01, X, Y, 0.022, 0.002, "Zinc")
o = V((3.059, 0.152, 0.91))
c(o, o + Z * 0.017, 0.016, "Cast", 28)
c(o + Z * 0.017, o + Z * 0.022, 0.014, "Zinc", 8)
for j in range(12):
    a = j * pi / 6
    p = o + pt(a, 0.042, 0.001)
    c(p, p + Z * 0.009, 0.0032, "Steel", 8)
part("TestStand", 0.0008)
o = V((2.937, 0.295, 0.841))
c(o + Z * 0.010, o + Z * 0.022, 0.018, "Ochre", 24)
part("TestButton", 0.00055, tuple(o))
o = V((3.059, 0.152, 0.91))
for z, r, m in [
    (0.001, 0.037, "Steel"),
    (0.009, 0.033, "Teal"),
    (0.015, 0.038, "BrushedMetal"),
]:
    annulus(o, [(z, 0.019), (z, r), (z + 0.006, r), (z + 0.006, 0.019)], m, 48)
for j in range(16):
    a = j * tau / 16
    p = o + pt(a, 0.033, 0.005)
    c(p, p + 0.011 * Z, 0.003, "Ochre" if not j else "Cast", 8)
part("IndexRing", 0, tuple(o))
