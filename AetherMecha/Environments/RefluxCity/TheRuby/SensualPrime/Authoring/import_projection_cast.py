"""Create native floor performances for the hologram mix."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from import_duets import import_performance
d=Path(__file__).resolve().parents[1]/'Source/HouseMotion'
takes=json.loads((d/'projection_cast.json').read_text())
kick=json.loads((d/'upright_kick.json').read_text())['rigs']
for bank in (takes['01'],takes['02'],takes['04'],kick):
    for spec in bank.values():import_performance(d/(spec['clip']+'.json.gz'))
print('HOLOGRAM_CAST_IMPORTED')

