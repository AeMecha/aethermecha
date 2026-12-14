"""Detach only the seat pads, keep all fabric and frame geometry."""
from pathlib import Path
exec((Path(__file__).resolve().parent.parent / "Contacts/fabricate.py").read_text().split("for script in [")[0])
sofa=src[src.index('def living():'):src.index('    # Throw follows')]
line=next(q for q in sofa.splitlines() if '0.99, 0.79, 0.24' in q)
exec(sofa.replace(line,'')+'    part("Sprung",0)\nliving()\n',globals())
for s,label in [(-1,'PadA'),(1,'PadB')]:
    x=-1.82
    exec(line.strip())
    part(label,0,(x+s*.50,-2.039,.28))
(root/"Spring.json").write_text(json.dumps(fab.modules,indent=2))
