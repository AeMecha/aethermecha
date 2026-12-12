from pathlib import Path
import numpy as np,json,gzip
from scipy.spatial.transform import Rotation
src=Path(__file__).resolve().parents[2]/'Source'
def read(p):
 with gzip.open(p,'rt') as f:return json.load(f)
rows=read(src/'EX47E_Mechanical/Articulation.json.gz')
for pose in rows.values():
 cab=pose['Carriage'];rot=Rotation.from_euler('xyz',[-cab[3],-cab[4],cab[5]],degrees=True)
 lift=rot.apply([0,0,23.5])
 for k in ('Pilot','ControlSticks','SwitchHousing','CloseSwitch'):
  p=pose[k];p[:3]=(np.array(p[:3])+lift).tolist()
with gzip.open(src/'EX47E_Cockpit/Articulation.json.gz','wt') as f:json.dump(rows,f,separators=(',',':'))
