"""Clear the red skirt with the existing wrist and elbow paths in Wren's three takes."""
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from relief_refuge_vrm import Model, xyz
from relief_refuge_gestures import chest
from relief_survivor_motion import fk, gate, ik, weighted


def skirt_samples(sk, tr):
    model = Model('Sample2')
    node = next(n for n in model.g['nodes'] if 'mesh' in n and
                any(p['material'] == 10 for p in model.g['meshes'][n['mesh']]['primitives']))
    prim = next(p for p in model.g['meshes'][node['mesh']]['primitives'] if p['material'] == 10)
    attr = prim['attributes']
    rest = xyz(model.acc(attr['POSITION'])) * [100., -100., 100.]
    ids = np.unique(model.acc(prim['indices']))
    ids = ids[rest[ids, 2] < 98.]
    rest = rest[ids]
    joints = model.acc(attr['JOINTS_0'])[ids]
    weights = model.acc(attr['WEIGHTS_0'])[ids]
    names = [model.g['nodes'][j]['name'] for j in model.g['skins'][node['skin']]['joints']]
    used = np.unique(joints[weights > 0.])
    pos, rot = fk(sk, tr, [names[i] for i in used])
    influences = []
    for i in used:
        name = names[i]
        rows, cols = np.where((joints == i) & (weights > 0.))
        rest_rot = Rotation.from_quat(sk[name][2][3:7])
        mat = (rot[name] * rest_rot.inv()).as_matrix()
        influences.append((rows, weights[rows, cols, None], rest[rows] - sk[name][2][:3], mat, pos[name]))
    def sample(f):
        v = np.zeros_like(rest)
        for rows, weights_, offset, rot_, loc in influences:
            v[rows] += weights_ * (offset @ rot_[f].T + loc[f])
        return v
    return sample


def fit(sk, tr, part):
    center, basis = chest(sk, tr)
    pose_skirt = skirt_samples(sk, tr)
    frame = np.arange(len(center))
    clouds = []
    for f in frame:
        # Measure the fabric in the chest's moving side/forward/up coordinates.
        cloth = (pose_skirt(f) - center[f]) @ basis[f]
        clouds.append((cloth, cKDTree(cloth[:, 1:])))
    for side, sign in [('L', 1), ('R', -1)]:
        k = 'J_Bip_' + side + '_'
        hand, elbow, arm = [k+s for s in ('Hand','LowerArm','UpperArm')]
        fingers = [k+s+str(j) for s in ('Thumb','Index','Middle','Ring','Little') for j in (1,3)]
        p,q = fk(sk, tr, fingers)
        # Wrist, finger pads and two stations along the knitted forearm.
        points = [p[hand], .33*p[elbow]+.67*p[hand], .66*p[elbow]+.34*p[hand]]+[p[n] for n in fingers]
        radii = np.array([2.8,3.4,3.7]+[1.55 if j%2 == 0 else 1.25 for j in range(len(fingers))])
        probes = np.stack(points,axis=1)-center[:,None]
        local = np.einsum('npk,nkj->npj', probes,basis)
        envelope = np.zeros(len(frame))
        for f,(cloth,tree) in enumerate(clouds):
            for xyz_,near,pad in zip(local[f], tree.query_ball_point(local[f,:,1:], r=3.4), radii):
                if near:
                    edge = max(sign*cloth[np.asarray(near),0])
                    envelope[f]=max(envelope[f],edge+pad+.95-sign*xyz_[0])
        reach=1.-gate(frame,126,149) if part=='Exit' and side=='L' else np.ones(len(frame))
        shift=np.maximum(envelope,gaussian_filter1d(maximum_filter1d(envelope,9),3))
        shift=(np.clip(shift,0,20.5)+1.15*gate(envelope,8.,15.))*reach
        if not np.any(shift):continue
        keep=q[hand]
        goal=p[hand]+sign*shift[:,None]*basis[:,:,0]
        pole=p[elbow]-p[arm]+sign*(shift*.46)[:,None]*basis[:,:,0]
        # Keep the photographed arm bend at rest and preserve world wrist roll and digit curls.
        engaged=gate(shift,0.,.60)
        ik(sk,tr,side,goal,pole,engaged)
        weighted(sk,tr,hand,keep,engaged)
        print(part,side,'outer seam clearance correction cm',float(shift.max()),'frames',np.count_nonzero(shift>.15))

