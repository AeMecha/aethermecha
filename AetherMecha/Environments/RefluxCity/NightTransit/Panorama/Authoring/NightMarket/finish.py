"""Re-use the exact checked-in Undercurrent linear pipeline, redirected to local files."""

import importlib.util
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "undercurrent", HERE.parent / "Undercurrent/finish.py"
)
comp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(comp)
comp.RAW = comp.RAW.parent / "NightMarket"
comp.OUT = comp.OUT.parent / "NightMarket"
comp.SRC = comp.OUT / "Linear"
OUT = comp.OUT
if __name__ == "__main__":
    for key in sys.argv[1:]:
        assert key in {"WideProof", "Wide"}
        im = Image.fromarray(comp.finish(*comp.read(key)))
        im.save((OUT if key == "Wide" else comp.RAW) / (key + ".png"), compress_level=4)
