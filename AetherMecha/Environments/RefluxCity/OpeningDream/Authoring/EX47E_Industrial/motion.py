"""Widen the fixed shoulder and hip pickups while retaining the recorded joint motion."""
from pathlib import Path
import gzip,json,numpy as np
from scipy.spatial.transform import Rotation
src=Path(__file__).resolve().parents[2]/'Source'
with gzip.open(src/'EX47E_Cockpit/Articulation.json.gz','rt') as f:motion=json.load(f)
for pose in motion.values():
    cab=pose['Carriage']
    rotation=Rotation.from_euler('xyz',[-cab[3],-cab[4],cab[5]],degrees=True)
    for name,values in pose.items():
        if name.startswith(('UpperArm','Gauntlet','Hand','Hose')):shift=10.6
        elif name.startswith(('Lamp','Gimbal','Spot','Beam')):shift=7.5
        elif name.startswith(('Thigh','ShinPort','ShinStarboard','Foot','Ram')):shift=4.4
        else:continue
        side=-1 if 'Port' in name else 1
        # The planted soles stay at floor level while the hip yaws and rolls.
        offset=rotation.apply([side*shift,0,0]);offset[2]=0
        values[:3]=(np.asarray(values[:3])+offset).tolist()
with gzip.open(src/'EX47E_Industrial/Articulation.json.gz','wt') as f:json.dump(motion,f,separators=(',',':'))
