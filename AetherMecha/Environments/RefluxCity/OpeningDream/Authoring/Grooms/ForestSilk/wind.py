"""Bake a rolling breeze into Lhaeira's five head-mounted lock chains.

The same absolute bend field is exported for her groom. Joint transforms are
differenced down the chain to avoid accumulating the same gust four times.
"""
from pathlib import Path
import json, gzip
import numpy as np
from scipy.spatial.transform import Rotation

source = Path(__file__).resolve().parents[3] / 'Source'
rig = json.loads((source.parents[2] / 'Nightwood/Source/cast_motion.json').read_text())['target']
with gzip.open(source/'Lhaeira_surface_glimpse.json.gz','rt') as f:
    performance = json.load(f)
yaw = np.loadtxt(source/'Grooms/Lhaeira_GlanceYaw.txt')
names = ['Back','Left','Right','FrontL','FrontR','Loose','Fringe']
times = np.arange(-32,109)/24
sample_times = np.arange(len(yaw))/24

def bend(t, depth, group):
    # A shoulder feels each soft gust before the ends do. The two sides differ
    # slightly in exposure and delay, while sharing one air direction.
    advance = t - (.09 + .55*depth) - [0,.09,-.13,.17,-.08,.085,-.14][group]
    wave = .76*np.sin(2.04*advance+.47) + .24*np.sin(3.38*advance-.69)
    swell = .52 + .58*wave
    glance = np.interp(t,sample_times,yaw)
    tail_yaw = np.interp(t-(.16+.32*depth),sample_times,yaw) - glance
    heading = -.95 - .6*glance
    # Air moves back off the ear in profile and continues across the silhouette
    # through the turn. The face locks sweep outward clear of the eyes.
    if group in (3,4,6):
        side = 1 if group == 3 else -1
        dx = side*(.66 if group != 6 else -.60)
        dy = -.55
    else:
        dx = np.cos(heading+.88*glance)
        dy = np.sin(heading+.88*glance)
    exposure = [1,.91,1.06,.54,.59,.98,.43][group]
    reach = (.28+depth*.76)*exposure
    # A second, crosswise component arrives as the camera loses sight of the
    # low ends. It is still passing the temples at the cut (t = 4), and
    # continues through the extra animation frames.
    cross = np.clip((t-1.60)/.95,0,1)
    cross = cross*cross*(3-2*cross)
    roll = np.sin(1.58*(advance-3.16)+.52)
    primary = (6.8 + 28*swell) * reach
    carry = cross * (7.8+11.5*roll) * (.56+.49*depth)*exposure
    ripple = reach*(3.3*np.sin(2.8*advance-4.0*depth+.9) + 1.35*np.sin(3.7*advance-3.4*depth))
    # Positive rotation about Y tips downward-growing hair towards negative X.
    return np.array([dy*primary+.55*ripple+.38*carry, -dx*primary+ripple-carry,
                     np.degrees(tail_yaw)*(.18+.52*depth)*exposure]).T

def rotation_at(t,d,g):
    return Rotation.from_euler('xyz',bend(t,d,g), degrees=True)

# Per-lock tangent rotations at 25 arc stations; a full 32-frame run-in.
field=np.stack([[rotation_at(times,j/24,g).as_quat() for j in range(25)] for g in range(len(names))],axis=0)
field=field.transpose(2,0,1,3).astype('<f4')
field.tofile(source/'Grooms/Lhaeira_SilkRotations.f32')
hair={}
for g,group in enumerate(names[:5]):
    prev = Rotation.identity(len(times))
    for joint,depth in enumerate([.16,.42,.68,1.],1):
        name = f'LH_Lock_{group}_{joint}'
        rows=np.array(performance[name])
        base=Rotation.from_quat(rows[:,3:]).mean()
        rest=Rotation.from_quat(rig[name][2][3:])
        absolute=rotation_at(times,depth,g)
        q=(base*rest.inv()*prev.inv()*absolute*rest).as_quat()
        for i in range(1,len(q)):
            if np.dot(q[i],q[i-1])<0:q[i]*=-1
        take=slice(8,8+len(rows)+24)
        positions=np.vstack((np.repeat(rows[:1,:3],24,axis=0),rows[:,:3]))
        hair[name]=np.column_stack((positions,q[take])).round(9).tolist()
        prev=absolute
with gzip.open(source/'Grooms/Lhaeira_SilkLocks.json.gz','wt') as f:
    json.dump(hair,f,separators=(',',':'))
print('Breeze',len(hair),'chains/joints;',field.shape,'field')
