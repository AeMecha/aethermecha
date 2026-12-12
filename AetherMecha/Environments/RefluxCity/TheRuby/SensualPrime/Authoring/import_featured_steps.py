from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from import_duets import import_performance
folder=Path(__file__).resolve().parents[1]/'Source/HouseMotion'
names={take['clip'] for take in json.loads((folder/'featured.json').read_text()).values()}
names.update(json.loads((folder/'nightclub.json').read_text()))
for name in sorted(names):import_performance(folder/(name+'.json.gz'))
print('FEATURED_PARTNERS_READY')
