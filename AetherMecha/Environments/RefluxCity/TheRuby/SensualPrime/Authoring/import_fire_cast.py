from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from import_duets import import_performance
d=Path(__file__).resolve().parents[1]/'Source/HouseMotion'
for entry in json.loads((d/'cast_fire_dance.json').read_text()).values():import_performance(d/(entry['clip']+'.json.gz'))
print('FIRE_CAST_IMPORTED')
