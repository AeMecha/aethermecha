"""Retain the two illuminated track targets as the cab moves on its isolation mounts."""
from pathlib import Path
import numpy as np,gzip,json
from scipy.spatial.transform import Rotation
src=Path(__file__).resolve().parents[2]/'Source'
with gzip.open(src/'EX47E_Refined/Articulation.json.gz','rt') as fp:motion=json.load(fp)
def r(row):return Rotation.from_euler('xyz',[-row[3],-row[4],row[5]],degrees=True)
def axis(name,deg):return Rotation.from_euler(name,deg,degrees=True)
def angles(rot):
    x,y,z=rot.as_euler('xyz',degrees=True);return [-x,-y,z]
for f,rig in motion.items():
    car=rig['Carriage'];cab=r(car)
    for s,side in [(-1,'Port'),(1,'Starboard')]:
        source=rig['Spot'+side];unit=r(source).apply([1,0,0]);point=np.array(source[:3])
        target=point+unit*((-2900.2-point[2])/unit[2])
        hub=np.array(car[:3])+cab.apply([s*93.2,-38.,175.])
        local=cab.inv().apply(target-hub);pan=np.degrees(np.arctan2(local[0],-local[1]))
        tilt=np.degrees(np.arctan2(-local[2],np.linalg.norm(local[:2])))
        yoke=cab*axis('z',pan);lamp=yoke*axis('x',tilt);glass=hub+lamp.apply([0,-13.9,0])
        for key,pt,q in [('Gimbal',hub,yoke),('Lamp',hub,lamp),('Spot',glass,lamp*axis('z',-90)),('Beam',glass,lamp*axis('x',90))]:
            rig[key+side][:6]=[*pt,*angles(q)]
    # Clear the advancing knee with a brief outward roll of the starboard wrist.
    weight=max(0.,1-abs(int(f)-887)/12.)
    if weight:
        hand=rig['HandStarboard'];hand[3:6]=angles(r(hand)*axis('y',-15*weight**2*(3-2*weight)))
with gzip.open(src/'EX47E_Mechanical/Articulation.json.gz','wt') as fp:json.dump(motion,fp,separators=(',',':'))
