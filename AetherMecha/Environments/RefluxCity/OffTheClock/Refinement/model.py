from pathlib import Path

common = Path(__file__).resolve().parents[1] / "Contacts"
exec((common / "fabricate.py").read_text().split("for script in [")[0])
code = (common / "devices.py").read_text()
exec(code[code.index("tx = (\n") : code.index("exec(tx, globals())")])
tx = tx.replace(
    "if i == 4 and", "if i==2 and j in (5,6,9,10): continue\n        if i == 4 and"
)
exec(tx, globals())
exec(
    code[code.index("b((0.119, -0.977") : code.index("exec(key, globals())")]
    .replace(
        "        flat(ch",
        "        if i==2 and j+1 in (5,6,9,10): continue\n        flat(ch",
    )
    .replace('part("Deck"', 'part("Writing"')
)
for j, ch in zip((5, 6, 9, 10), "GHLI"):
    x = -0.134 + j * 0.0296
    b((x, -0.963, 0.776), (0.026, 0.025, 0.014), "Spare")
    flat(ch, (x, -0.963, 0.7833), 0.007, 0.005, "Frame")
    part("Key" + ch, 0.0006, (x, -0.963, 0.776))
# Flush aperture in the retrofitted entrance release
c((-1.998, 2.797, 1.15), (-1.998, 2.779, 1.15), 0.021, "Ochre", 40)
part("Release", 0.001, (-1.998, 2.797, 1.15))
(root / "Parts.json").write_text(json.dumps(fab.modules, indent=2))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Controls.blend"), compress=True)
