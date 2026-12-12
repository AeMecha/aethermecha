"""Bake lag in the dancer's head space from the same eight-second take used by Sequencer."""
import gzip
import json
import sys
import tempfile
import subprocess
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation

source = Path(__file__).resolve().parents[1] / 'Source'
clip = json.load(gzip.open(source / 'A_FireDance.json.gz', 'rt'))
bones = json.loads((source / 'partner_rigs.json').read_text())['Lhaeira']['bones']
head = 'J_Bip_C_Head'
n = clip['N'] - 1  # The final sample closes the loop.
frames = np.arange(n)
position, rotation = {}, {}
for name, (parent, rest, _) in bones.items():
    take = np.broadcast_to(clip['tracks'].get(name, [rest]), (n + 1, 10))[:n]
    q = Rotation.from_quat(take[:, 3:7])
    if parent in rotation:
        rotation[name] = rotation[parent] * q
        position[name] = position[parent] + rotation[parent].apply(take[:, :3] * bones[parent][2][7:10])
    else:
        rotation[name], position[name] = q, take[:, :3]
reference = np.array(bones[head][2])
motion = rotation[head] * Rotation.from_quat(reference[3:7]).inv()
center = position[head]
# Average in current head space. Rotation logs avoid quaternion sign changes
# at the loop seam and preserve the direction of a genuine turn.
response = []
for lag in (2.5, 5.3, 8.2):
    kernel = np.exp(-.5*((np.arange(19)-lag)/max(1.3,lag*.45))**2)
    kernel /= kernel.sum()
    angle = np.zeros((n,3)); offset = np.zeros_like(angle)
    for k,weight in enumerate(kernel):
        idx=(frames-k)%n
        angle+=weight*(motion.inv()*motion[idx]).as_rotvec()
        offset+=weight*motion.inv().apply(center[idx]-center)
    angle=gaussian_filter1d(angle,.85,axis=0,mode='wrap')
    offset=gaussian_filter1d(offset,1.,axis=0,mode='wrap')
    def limit(a, bound):
        size=np.linalg.norm(a,axis=1,keepdims=True)
        return a*bound*np.tanh(size/bound)/np.maximum(size,1e-10)
    angle=limit(angle,.48);offset=limit(offset,8.)
    response.append(np.column_stack((angle,offset)))
data=np.stack(response,axis=1)
def write_motion(path):
    with path.open('w') as f:
        print(n,*reference[:3],file=f)
        # The fire exhales across the clearing. Express that current and gravity
        # in animated head space so tipping her head cannot tip the whole breeze.
        phase = frames * (2 * np.pi / n)
        wind = np.column_stack((.25 + .54*np.sin(phase+.6) + .25*np.sin(2*phase-.8),
                                .48 + .19*np.sin(phase-.4), .13*np.cos(2*phase)))
        down = motion.inv().apply(np.broadcast_to([0.,0.,-1.], (n,3)))
        np.savetxt(f, np.column_stack((data.reshape(n,18),motion.inv().apply(wind),down)),fmt='%.7f')
def write_dancer_pose(path):
    chest = 'J_Bip_C_Chest'
    def delta(name):
        return (rotation[name] * Rotation.from_quat(bones[name][2][3:7]).inv()).as_quat()
    with path.open('w') as out:
        print(n, *reference[:3], *bones[chest][2][:3], file=out)
        np.savetxt(out, np.column_stack((center, delta(head), position[chest], delta(chest))), fmt='%.8f')

if len(sys.argv)>1:
    if sys.argv[1]=='--dance-pose':
        write_dancer_pose(Path(sys.argv[2]))
    else:
        write_motion(Path(sys.argv[1]))
else:
    author=Path(__file__).resolve().parent
    dream=source.parents[2]/'OpeningDream'
    grooms=dream/'Source/Grooms'
    dest=source/'HandoffCast'
    compiler=dream/'Authoring/Grooms/build_writer.sh'
    with tempfile.TemporaryDirectory() as directory:
        temp=Path(directory)
        binary=temp/'bake'
        subprocess.run(['bash',compiler,author/'handoff_hair.cpp',binary],check=True)
        subprocess.run([binary,'jay',grooms/'GR_Jay_CloudLayers.abc',dest/'GR_Jay_CapTuck.abc',
                        dest/'Jay_CapTuckMotion.abc','12'],check=True)
        pose=temp/'dance.txt'
        write_dancer_pose(pose)
        subprocess.run(['bash',compiler,author/'ruby_dance_drape.cpp',binary],check=True)
        for neutral,groups,shape,cache in [
            ('GR_Lhaeira_ForestWind','Lhaeira_BreezeGroups','GR_Lhaeira_RubyMantle','Lhaeira_RubyMantleFlow'),
            ('GR_Lhaeira_Fringes','Lhaeira_SilkDetailGroups','GR_Lhaeira_RubyWisps','Lhaeira_RubyWispFlow')]:
            subprocess.run([binary,grooms/(neutral+'.abc'),grooms/(groups+'.bin'),pose,
                            dest/(shape+'.abc'),dest/(cache+'.abc')],check=True)
