"""Anatomical fitting for The Ruby's Rocketbox-derived projection rigs.

Coordinates are bind-space centimetres (X across, +Y forward, Z up). The shared
field fits the skin and its clothing together. See rebuild_ruby_projection.py
for the Unreal entry point and ProjectionAnatomy/performers.json for controls.
"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def bell(x, center, radius):
    return np.exp(-((x-center)/radius)**2)


def length(v):
    return np.linalg.norm(v, axis=-1)


def neck_surface(p, triangles, slots):
    """Body and welded portrait shell, excluding independent fringe and hair cards."""
    body = triangles[slots==0]
    face = triangles[slots==1]
    ids,inv = np.unique(face,return_inverse=True)
    verts,weld = np.unique(p[ids].round(4),axis=0,return_inverse=True)
    faces = weld[inv.reshape(-1,3)]
    graph = csr_matrix((np.ones(faces.size,bool),
                       (faces.ravel(),np.roll(faces,1,axis=1).ravel())),shape=(len(verts),len(verts)))
    _,groups = connected_components(graph,directed=False)
    close = cKDTree(p[np.unique(body)]).query(verts)[0]<.004
    ring = close & (verts[:,2]>130.) & (verts[:,2]<146.) & (abs(verts[:,0])<10.)
    if not ring.any():
        raise ValueError('Could not locate the joined portrait and torso')
    portrait = face[np.isin(groups[faces[:,0]],np.unique(groups[ring]))]
    return np.vstack((body,portrait))

def fit_neck(points, original, triangles, slots, settings):
    """Shape the neck between the jaw, mastoid and medial ends of the clavicles."""
    x, y, z = points.T
    ax = abs(x)
    jaw = settings['jaw_z'] + settings['chin_cm'] + settings['stature_cm']
    back = 1. - smooth(-9., -2., y)
    # The underside of the jaw rises toward the ear. Fade out ahead of the
    # throat to keep the tip of the chin and the mouth in the facial silhouette.
    jawline = jaw + 2.4*back
    column = bell(z, jawline-1.8, 3.3) * (1.-smooth(jawline-.2, jawline+2., z))
    column *= (1.-smooth(4.7, 7.6, ax)) * (1.-smooth(.0, 2.7, y))
    column *= smooth(-13., -10., y)
    dx = np.sign(x)*1.16*smooth(.5, 2.8, ax)*column
    dy = -.84*back*column
    # The paired tendons meet the wider neck root; the trapezius rises behind
    # them. A shallow hollow separates the inner ends of the collarbones.
    root = 140.1 + settings['stature_cm']
    sweep = bell(z, root+1.4*back, 3.7)
    dz = sweep*(1.10*bell(ax, 6.9, 3.9)*(.72+.28*back)
                -.22*bell(ax, 0., 2.0)*(1.-back))
    dy += .38*bell(ax, 2.05+.23*(z-root), 1.0)*bell(z, root+2.5, 4.)*(1.-back)
    # Lower the cranium as a unit on longer fits. Carry the shift through
    # the neck, tapering to zero over the shoulder girdle.
    skull = smooth(root-2.3, jaw+.15, z)
    skull *= 1.-smooth(6.5, 15., ax)*(1.-smooth(jaw, jaw+4., z))
    dz -= settings['neck_settle_cm']*skull
    shaped = points + np.column_stack((dx,dy,dz))
    # The portrait and body share a cut ring. Fair the joined surface across
    # that ring, keeping all copies of its UV vertices at the same position.
    surface = neck_surface(original,triangles,slots)
    region = (abs(x)<15.) & (z>root-6.) & (z<jaw+4.)
    faces = surface[region[surface].any(axis=1)]
    ids, inverse = np.unique(faces,return_inverse=True)
    _, first, weld = np.unique(original[ids].round(5),axis=0,return_index=True,return_inverse=True)
    faces = weld[inverse.reshape(-1,3)]
    edges = np.unique(np.sort(np.concatenate((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]])),axis=1),axis=0)
    a,b = edges.T
    vertices = shaped[ids[first]]
    weight = 1./np.maximum(length(vertices[a]-vertices[b]),.30)
    adj = csr_matrix((np.r_[weight,weight],(np.r_[a,b],np.r_[b,a])),shape=(len(vertices),len(vertices)))
    row = np.maximum(np.asarray(adj.sum(axis=1)),1.e-9)
    gate = (bell(z,root+3.,4.8)*(1.-smooth(5.,10.5,ax))*
            (1.-smooth(jawline-.3,jawline+1.4,z))*(1.-smooth(.5,3.0,y)))
    gate = gate[ids[first],None]
    relaxed = vertices.copy()
    for rate in (.60,.55,.38):
        relaxed += rate*gate*(adj@relaxed/row-relaxed)
    change = relaxed-vertices
    change *= np.minimum(1.,.55/np.maximum(length(change),1.e-8))[:,None]
    shaped[ids] += change[weld]
    return shaped


def fit_floor_costume(points, foot, toe, cut):
    """Fit the two crowd wardrobe blocks to the stage body's section curves."""
    x,y,z = points.T
    ax = abs(x)
    side = np.clip(x/17., -1.12, 1.12)*(1.-smooth(21.,27.,ax))
    underarm = 1.-smooth(128.,137.,z)*smooth(14.,21.,ax)
    hip, waist = cut['hip_cm'],cut['waist_cm']
    shoulder, seat = cut['shoulder_cm'],cut['seat_cm']
    forefoot = cut['forefoot_fraction']
    dx = side*underarm*(hip*bell(z,89.5,15.) + waist*bell(z,109.,8.)
                       + 1.04*bell(z,123.,8.2))
    # Follow the sleeve into the upper arm, releasing well before the wrist.
    dx -= np.sign(x)*shoulder*smooth(8.,18.,ax)*(1.-smooth(21.,42.,ax))*bell(z,137.,9.)
    front = smooth(-2.,7.,y)*(1.-smooth(14.4,20.,ax))
    dy = front*(.84*bell(z,91.,11.) + 3.46*bell(z,126.2,7.2)*bell(ax,6.6,7.6))
    dy -= (1.-smooth(-13.,-3.,y))*(1.-smooth(15.,21.,ax))*seat*bell(z,85.,15.)
    # The lug boots have a longer last than the heels. Shorten their forefoot
    # along the toe axis and retain the heel, ankle and sole height.
    axis = toe[:2]-foot[:2]
    axis = axis/length(axis)
    along = (ax-foot[0])*axis[0] + (y-foot[1])*axis[1]
    shorten = forefoot*np.maximum(along,0.)*smooth(0.,8.,along)*(1.-smooth(7.,15.,z))
    dx -= np.sign(x)*axis[0]*shorten
    dy -= axis[1]*shorten
    return points + np.column_stack((dx,dy,np.zeros_like(z)))

def smooth_skin(p, triangles, slots):
    """Fair the tessellated skin using welded neighbours, locking open borders.

    A reverse pass limits shrinkage. Small fittings inherit the same local
    correction as the skin beneath them. Loose panels retain their hems.
    """
    skin = triangles[slots == 0]
    ids, inv = np.unique(skin, return_inverse=True)
    vertices, weld = np.unique(np.round(p[ids], 5), axis=0, return_inverse=True)
    faces = weld[inv.reshape(-1, 3)]
    sides = np.concatenate([faces[:, [0,1]], faces[:, [1,2]], faces[:, [2,0]]])
    edges, count = np.unique(np.sort(sides, axis=1), axis=0, return_counts=True)
    a, b = edges.T
    # Short triangulation spokes should not pull a long neighbouring edge sideways.
    weight = 1. / np.maximum(length(vertices[a]-vertices[b]), .16)
    adj = csr_matrix((np.r_[weight,weight], (np.r_[a,b], np.r_[b,a])),
                     shape=(len(vertices),len(vertices)))
    row = np.maximum(np.asarray(adj.sum(axis=1)), 1.e-8)
    gain = np.ones(len(vertices))
    gain[np.unique(edges[count != 2])] = 0.
    gain *= smooth(1.2, 5., vertices[:,2])
    relaxed = vertices.copy()
    for rate in (.64, .55, -.36, .50, .44, -.30):
        relaxed += rate * gain[:,None] * (adj @ relaxed / row - relaxed)
    delta = relaxed-vertices
    delta *= np.minimum(1., .58/np.maximum(length(delta), 1.e-7))[:,None]
    # The original boot soles and folded skirt hem contain very thin return
    # faces. Limit fairing locally before a fold can turn inside out.
    tri = vertices[faces]
    normal = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0])
    denom = (normal*normal).sum(1)
    valid = denom>1.e-9
    gain = np.ones(len(vertices))
    for _ in range(48):
        q = (vertices+gain[:,None]*delta)[faces]
        projected = (np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])*normal).sum(1)
        unsafe = valid & ((projected < .55*denom)|(projected > 1.75*denom))
        if not unsafe.any(): break
        gain[np.unique(faces[unsafe])] *= .66
    if unsafe.any():
        raise ValueError('Unresolved fold during skin fairing')
    delta *= gain[:,None]
    out = p.copy()
    out[ids] += delta[weld]
    trim = np.unique(triangles[np.isin(slots,[3,4,5,6])])
    distance, nearest = cKDTree(vertices).query(p[trim], k=5)
    weights = 1./(.12+distance)**2
    shift = (weights[:,:,None]*delta[nearest]).sum(1)/weights.sum(1)[:,None]
    out[trim] += shift*(1.-smooth(.3, 2.5, distance[:,0]))[:,None]
    return out


def limb(q, start, end, controls, strength):
    """Apply asymmetric fleshy and bony contours around an oblique limb axis."""
    axis = end-start
    t = (q-start)@axis/(axis@axis)
    offset = q-(start+t[:,None]*axis)
    front = np.array([0.,1.,0.])-axis*(axis[1]/(axis@axis))
    front /= length(front)
    out = np.cross(axis/length(axis), front)
    if out[0]<0: out = -out
    forward = offset@front
    lateral = offset@out
    radial = length(offset)
    result = np.zeros_like(q)
    for at, span, radius, outside, anterior, posterior in controls:
        gate = bell(t,at,span)*(1-smooth(radius+1.,radius+4.4,radial))
        lateral_amount = np.clip(lateral/radius,-1.20,1.20)*outside
        sagittal = np.clip(forward/radius,-1.20,1.20)*np.where(forward>0,anterior,posterior)
        result += gate[:,None]*(lateral_amount[:,None]*out+sagittal[:,None]*front)
    return strength*result


def fit_surface(p, triangles, slots, names, reference, settings):
    # Reference landmarks are read per performer, including Rue's fitted clavicles.
    joint = lambda n: reference[list(names).index('bip01-l-'+n),:3,3].copy()
    v = smooth_skin(p,triangles,slots)
    x,y,z = v.T
    ax = abs(x)
    sign = np.sign(x)
    q = np.column_stack((ax,y,z))
    front = smooth(-4.,7.,y)
    rear = 1.-smooth(-13.,-2.,y)
    trunk = 1.-smooth(16.5,25.,ax)
    flank = np.clip(ax/15.,0.,1.25)
    gain = settings['definition']
    fullness = settings['fullness']
    dz = settings['stature_cm']*smooth(7.,139.,z)
    dx = np.zeros_like(x)
    dy = np.zeros_like(y)

    # Pelvic shelf, greater trochanter and taper from the lower ribs to the waist.
    dx += sign*trunk*flank*(settings['hip_cm']*bell(z,88,9)
            + settings['waist_cm']*bell(z,108,8.5)+.42*bell(z,99.,5.5)
            +.37*bell(z,117.,8.)-.16*bell(z,80,5.))
    # Carry the rib arc into the oblique, then let the upper pelvis take over.
    # The profile and the lateral contour peak at different heights.
    dx += sign*trunk*flank*(.88*bell(z,121.,8.8)+.36*bell(z,104.,4.8))
    dy += trunk*(front*(.66*bell(z,104,9.5)+.70*bell(z,98,7.8))
            -rear*(.30*bell(z,88.,7.5)-.28*bell(z,103.,9.)))*fullness
    oblique = bell(ax,6.+.29*(z-101),2.8)*bell(z,106.,8.2)
    dy += gain*front*trunk*(.33*oblique + .21*bell(ax,4.1,2.6)*bell(z,112.,8.)
                             -.16*bell(ax,0,1.8)*bell(z,110,8.))
    # Lift the inner leg fork toward the hip sockets and taper along the inner
    # adductors. The boot, outer skirt hem and knee position stay anchored.
    dz += 2.10*bell(ax,0.,7.4)*bell(y,-1.2,7.7)*bell(z,84.0,9.8)
    # Cover the rib cage smoothly from sternum to lateral breast root and axilla.
    # Distribute projection over the upper and lateral root. Keep the sternum
    # shallow so the fitted top reads as two continuous volumes in three-quarter view.
    dy += front*trunk*fullness*(.88*bell(ax,10.8,4.6)*bell(z,124.,7.0)
                       -.88*bell(ax,6.9,4.4)*bell(z,125.4,3.9)
                       +.55*bell(ax,5.0,4.5)*bell(z,120.,4.9)
                       +1.0*bell(ax,7.0,4.7)*bell(z,131.4,4.8))
    # A shallow standing S-curve with a thoracic countercurve and two scapular planes.
    dy += trunk*(.49*bell(z,106.,10.)-.64*bell(z,128.,12.)+.33*bell(z,146.,7.))
    blade = bell(ax,8.2+.22*(z-131.),4.1)*bell(z,131.4,7.0)
    dy -= rear*trunk*gain*(.68*blade-.25*bell(ax,0.,2.5)*bell(z,125.,13.))
    # Lateral slope of the clavicle, rounding of the deltoid cap and trapezius.
    shoulder = joint('upperarm')
    cap = bell(ax,shoulder[0]+1.9,8.0)*bell(z,137.5,9.4)
    dx += sign*settings['shoulder_cm']*cap
    # Translate the shoulder and arm chain together when adjusting clavicle length.
    arm_chain = smooth(6.7,18.,ax)*np.maximum(smooth(119.,136.,z),
        smooth(15.4,26.,ax)*np.maximum(smooth(113.,122.,z),smooth(21.,28.,ax)))
    arm_chain *= (1.-smooth(20.,27.,ax)*(1.-smooth(83.,94.,z)))
    skin_slots = np.zeros(len(p))
    skin_slots[np.unique(triangles[np.isin(slots,[0,3,4])])] = 1.
    dx += sign*settings['clavicle_cm']*arm_chain*skin_slots
    dz -= (1.14+.35*gain)*cap*smooth(130.,141.,z)
    dz -= 1.70*bell(ax,shoulder[0]-.9,7.0)*smooth(134.,142.4,z)
    dz += .42*bell(ax,6.2,3.5)*bell(z,140.,5.)*(.65+.35*rear)
    dy += gain*(.48*front*bell(z,138.8-.16*ax,1.8)*bell(ax,8.9,6.5)
                -.34*rear*bell(z,139.-.22*ax,3.5)*bell(ax,8.8,5.))
    # The neck and the lower face share this field across the welded collar ring.
    neck = bell(z,144.4,5.4)*(1.-smooth(5.5,8.4,ax))
    dy += gain*.32*neck*bell(ax,2.5+.23*(z-143.),1.1)*smooth(-6.,.5,y)
    dx -= sign*.26*neck*smooth(2.2,5.4,ax)
    # The crown measurement excludes the hair. Scale the styled hair with the skull.
    jaw = settings['jaw_z']
    head = smooth(jaw-5.0,jaw+.2,z)*(1.-smooth(4.5,9.5,ax)*(1.-smooth(143.4,150.,z)))
    dx += head*x*(settings['head_width']-1.)
    dy += head*(y+5.2)*(settings['head_scale']-1.)
    dz += head*((z-jaw)*(settings['head_scale']-1.)
                 +settings['chin_cm']-settings['crown_cm']*smooth(jaw+13.5,jaw+26.,z))
    dx += sign*head*settings['cheek_cm']*bell(z,jaw+9.,4.8)*bell(ax,6.,2.6)*front

    upper = limb(q,shoulder,joint('forearm'),[
        (.12,.22,6.0,.39,.28,.50),(.54,.24,4.5,.15,.62,.29),
        (.84,.18,3.9,-.16,-.30,.19),(1.,.10,3.4,.08,-.15,.40)],gain)
    lower = limb(q,joint('forearm'),joint('hand'),[
        (.02,.12,4.,.18,-.11,.22),(.30,.24,4.3,.46,.33,.16),
        (.68,.23,3.4,-.18,-.20,-.12),(.90,.12,2.7,-.14,-.08,.10)],gain)
    thigh = limb(q,joint('thigh'),joint('calf'),[
        (.22,.26,9.,.53,.55,.76),(.47,.25,7.4,.48,.80,.34),
        (.73,.19,6.,-.39,.25,.14),(.94,.10,4.8,-.14,.36,-.17)],fullness)
    calf = limb(q,joint('calf'),joint('foot'),[
        (.01,.13,4.5,-.06,.38,-.16),(.32,.21,5.5,.43,.00,.71),
        (.59,.22,4.6,-.08,.14,.28),(.85,.13,3.6,-.18,.03,-.17)],gain)
    limbs = upper+lower+(thigh+calf)*smooth(.4,5.,ax)[:,None]
    limbs[:,0] *= sign
    result = v + np.column_stack((dx,dy,dz))+limbs
    if 'wardrobe_fit' in settings:
        result = fit_floor_costume(result,joint('foot'),joint('toe0'),settings['wardrobe_fit'])
    result = fit_neck(result,p,triangles,slots,settings)
    result = fit_hardware(p,result,triangles[slots==4])
    return preserve_folded_edges(p,result,triangles[np.isin(slots,[0,1])])


def preserve_folded_edges(source, fitted, faces):
    """Enforce a positive area on thin hems with minimum tangential displacement."""
    vertices, weld = np.unique(source.round(5),axis=0,return_inverse=True)
    tri = source[faces]
    normal = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    area = length(normal)
    unit = normal/np.maximum(area[:,None],1.e-9)
    for _ in range(48):
        xyz = fitted[faces]
        u,v = xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]
        signed = (np.cross(u,v)*unit).sum(1)
        bad = (area>1.e-4)&(signed<.32*area)
        if not np.any(bad): break
        gb = np.cross(v[bad],unit[bad])
        gc = np.cross(unit[bad],u[bad])
        grad = np.stack((-gb-gc,gb,gc),axis=1)
        step = (.36*area[bad]-signed[bad])/np.maximum((grad*grad).sum((1,2)),1.e-12)
        corrections = np.zeros_like(vertices)
        ids = weld[faces[bad]].ravel()
        np.add.at(corrections,ids,(step[:,None,None]*grad).reshape(-1,3))
        hits = np.maximum(np.bincount(ids,minlength=len(vertices)),1)
        fitted += (corrections/hits[:,None])[weld]
    return fitted


def fit_hardware(p, target, faces):
    """Move closed studs rigidly, keeping the five pieces of the chest clasp together."""
    ids, inv = np.unique(faces,return_inverse=True)
    _, weld = np.unique(p[ids].round(4),axis=0,return_inverse=True)
    f = weld[inv.reshape(-1,3)]
    graph = csr_matrix((np.ones(f.size,bool),(f.ravel(),np.roll(f,1,axis=1).ravel())),
                       shape=(weld.max()+1,weld.max()+1))
    _, groups = connected_components(graph,directed=False)
    groups = groups[weld]
    buckle = []
    for group in np.unique(groups):
        idx = ids[groups==group]
        x,y,z = p[idx].mean(0)
        if len(idx)==8 and 5.<x<13. and y>10. and 121.<z<130.: buckle.append(group)
    if buckle: groups[np.isin(groups,buckle)] = buckle[0]
    for group in np.unique(groups):
        idx = ids[groups==group]
        start = p[idx]-p[idx].mean(0)
        end = target[idx]-target[idx].mean(0)
        a,_,b = np.linalg.svd(start.T@end)
        if np.linalg.det(a@b)<0: a[:,-1]*=-1
        target[idx] = start@(a@b)+target[idx].mean(0)
    return target


def joint_weights(p, triangles, slots, weights, names, reference, settings):
    """Spread abrupt influence changes around flexing joints over nearby skin.

    Interpolate in centimetres, using each costume piece's native starting
    weights. Face, fingers, feet and vertices outside joint envelopes retain
    their authored influences.
    """
    body = np.unique(triangles[slots==0])
    xyz, pick = np.unique(p[body].round(4),axis=0,return_index=True)
    body_weights = weights[body[pick]]
    tree = cKDTree(xyz)
    affected = np.unique(triangles[slots!=1])
    result = weights.copy()
    for side in ('l','r'):
        for bone, radius, spread, blend in [
                ('upperarm',12.3,3.45,.89), ('forearm',9.,2.5,.86),
                ('thigh',15.,3.5,.70), ('calf',10.,2.7,.79)]:
            center = reference[list(names).index('bip01-'+side+'-'+bone),:3,3]
            distance = length(p[affected]-center)
            ix = affected[distance<radius]
            mix = (1.-smooth(.42*radius,radius,distance[distance<radius]))*blend
            if bone=='upperarm':
                mix *= smooth(6.5,10.,abs(p[ix,0]))
            # Retain categorical left/right separation where upper thighs nearly touch.
            dist,near = tree.query(p[ix],k=100)
            field = np.exp(-.5*(dist/spread)**2)
            if bone in ('thigh','calf'):
                field *= .04+.96*((xyz[near,0]*p[ix,0,None])>=0)
            avg = np.einsum('nk,nkb->nb',field,body_weights[near])/field.sum(1)[:,None]
            result[ix] += mix[:,None]*(avg-result[ix])
    # Set a continuous flexion band around the shoulder, elbow and knee. The
    # elbow band is wide because these clips fold the forearm close to the arm.
    # Keep total influence from the neighbouring segments and leave fingers alone.
    for side in ('l','r'):
        index = lambda n: list(names).index('bip01-'+side+'-'+n)
        for before, joint, after, width, radius, mix in [
                ('clavicle','upperarm','forearm',settings['shoulder_band_cm'],14.,.90),
                ('upperarm','forearm','hand',settings['elbow_band_cm'],14.,.98),
                ('thigh','calf','foot',11.,13.,.95)]:
            a,b,c = map(index,(before,joint,after))
            j0,j1,j2 = reference[[a,b,c],:3,3]
            u,v = j1-j0,j2-j1
            direction = v/length(v) if joint=='upperarm' else u/length(u)+v/length(v)
            direction = direction/length(direction)
            points = p[affected]-j1
            ix = affected[length(points)<radius]
            q = p[ix]-j1
            strength = mix*(1.-smooth((.54 if joint=='upperarm' else .65)*radius,radius,length(q)))
            shift = q@direction
            if joint=='upperarm':
                strength *= smooth(6.5,10.,abs(p[ix,0]))
                shift += settings['shoulder_bias_cm']
                spine = list(names).index('bip01-spine2')
                trunk = result[ix,a]+result[ix,spine]
                clavicle = np.divide(result[ix,a],trunk,out=np.full_like(trunk,.8),where=trunk>1.e-8)
                delta = strength*(smooth(-width,width,shift)*(trunk+result[ix,b])-result[ix,b])
                result[ix,a] -= clavicle*delta
                result[ix,spine] -= (1.-clavicle)*delta
            else:
                pair = result[ix,a]+result[ix,b]
                delta = strength*(smooth(-width,width,shift)*pair-result[ix,b])
                result[ix,a] -= delta
            result[ix,b] += delta
    # The bifurcation at the top of the inner thighs was skinned abruptly
    # left/right. Support the central seam on the pelvis in wide dance stances.
    x,y,z = p[affected].T
    bridge = (1.-smooth(1.1,8.4,abs(x)))*smooth(77.,84.,z)*(1.-smooth(91.,100.,z))
    bridge *= (1.-smooth(6.,12.,abs(y+1.5)))
    left,right,pelvis = [list(names).index(n) for n in ('bip01-l-thigh','bip01-r-thigh','bip01-pelvis')]
    l,r = result[affected,left].copy(),result[affected,right].copy()
    supported = .81*bridge*(l+r)
    paired = bridge*(1.-smooth(.5,4.2,abs(x)))
    result[affected,left] = ((1.-paired)*l+paired*.5*(l+r))*(1.-.81*bridge)
    result[affected,right] = ((1.-paired)*r+paired*.5*(l+r))*(1.-.81*bridge)
    result[affected,pelvis] += supported
    # Support the lower neck on the thorax, the middle on the cervical joint and
    # the upper band at the jaw. Both sides of the portrait cut use this field.
    ids = np.unique(neck_surface(p,triangles,slots))
    x,y,z = p[ids].T
    rear = 1.-smooth(-9.,-2.,y)
    root = settings['jaw_z']-6.6 + 1.55*rear
    t = (z-root)/(6.6+.45*rear)
    rise = smooth(.00,.80,t)
    skull = rise*smooth(.26,1.,t)
    cervical = np.column_stack((1.-rise,rise-skull,skull))
    affected_bones = [list(names).index('bip01-'+n) for n in ('spine2','neck','head')]
    blend = ((1.-smooth(3.8,6.05,abs(x))) * smooth(-14.,-10.8,y)
             * (1.-smooth(1.,3.,y)) * smooth(-.8,-.15,t) * (1.-smooth(1.1,1.55,t)))
    old = result[np.ix_(ids,affected_bones)]
    result[np.ix_(ids,affected_bones)] += blend[:,None]*(old.sum(1)[:,None]*cervical-old)
    # UE skin weights are normalized and quantized; prune insignificant influences.
    changed = np.abs(result-weights).max(1)>1.e-6
    out = result[changed]
    out[out<.00065] = 0.
    out /= np.maximum(out.sum(1,keepdims=True),1.e-9)
    result[changed] = out
    return result
