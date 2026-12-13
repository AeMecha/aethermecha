"""Pressure House fabrication primitives, sharing the established metric unwrap."""

from pathlib import Path
from types import ModuleType

here = Path(__file__).resolve().parent
lib = next(
    d / "Research/PressureHouse/fabricate.py"
    for d in here.parents
    if (d / "Research/PressureHouse/fabricate.py").exists()
)
prefix = lib.read_text().split("# A brick turbine hall")[0]
assert "def emit(" in prefix and "export_scene.fbx" in prefix
# Only the upstream function library, isolated from this shot and its exports.
fab = ModuleType("pressure_house_tools")
fab.__file__ = str(lib)
exec(compile(prefix, str(lib), "exec"), fab.__dict__)  # noqa: S102
fab.D = here
(here / "Source").mkdir(exist_ok=True)
V, X, Y, Z = fab.V, fab.X, fab.Y, fab.Z
block, beam, pipe, bolt, flange, cylinder, emit = (
    fab.block,
    fab.beam,
    fab.pipe,
    fab.bolt,
    fab.flange,
    fab.cylinder,
    fab.emit,
)
