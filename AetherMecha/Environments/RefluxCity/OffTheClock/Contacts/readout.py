"""Print second screen states with the same artwork and provisional log rows."""

from pathlib import Path

src = Path(__file__).resolve().parents[1] / "Authoring/diagnostics.py"
code = src.read_text().split('card("Console")')[0]
exec(
    code.replace(
        "    im.save",
        "    if rig: im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)\n    im.save",
    )
    .replace("if i == 4:", "if i == (2 if rig else 3):")
    .replace("BUS  01   -   IDLE", "BUS  01   -   TEST")
    .replace("SESSION   00:00:18", "BROWSE   /   EVENT")
)
card("Focus")
card("Spin", True)
