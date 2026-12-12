"""Fit the knitted sleeves to sections of each performer's skinned VRM arm."""
import math
import numpy as np


def tailor(verts, uvs, skin, faces, mats, adult, body):
    start = .1773 if adult else .1483
    cuff = .443 if adult else .363
    height = 1.335 if adult else 1.083
    positions, triangles, body_weights = body
    segments = 40

    def interpolate(a, b, t):
        weights = {}
        for row, factor in ((a, 1-t), (b, t)):
            for bone, value in row:
                weights[bone] = weights.get(bone, 0.) + factor*value
        strongest = sorted(weights.items(), key=lambda pair: -pair[1])[:4]
        total = sum(v for _, v in strongest)
        return [(bone, v/total) for bone, v in strongest if v > 0.]

    def add(p, uv, weights):
        idx = len(verts)
        verts.append(np.asarray(p)); uvs.append(np.asarray(uv)); skin.append(weights)
        return idx

    for side in (-1, 1):
        local = triangles[(side*positions[triangles, 0].max(1) > 0) &
                          (abs(positions[triangles, 2].mean(1)-height) < .10)]
        section_cache = {}

        def section(x):
            # Intersect actual skin edges at this station and interpolate the same
            # arm weights there. A wide slice of neighbouring vertices swells the elbow.
            if x not in section_cache:
                yz = []; weights = []
                for j in range(3):
                    a, b = local[:, j], local[:, (j+1)%3]
                    xa, xb = side*positions[a, 0], side*positions[b, 0]
                    hit = (xa <= x) != (xb <= x)
                    for ia, ib, t in zip(a[hit], b[hit], (x-xa[hit])/(xb[hit]-xa[hit])):
                        yz.append((1-t)*positions[ia, 1:] + t*positions[ib, 1:])
                        weights.append(interpolate(body_weights[ia], body_weights[ib], t))
                yz = np.array(yz)
                ctr = (yz.max(0)+yz.min(0))*.5
                delta = yz-ctr
                angles = np.arctan2(delta[:, 1], delta[:, 0]) % math.tau
                _, ids = np.unique(np.round(angles, 6), return_index=True)
                ids = ids[np.argsort(angles[ids])]
                section_cache[x] = ctr, angles[ids], np.linalg.norm(delta[ids], axis=1), [weights[j] for j in ids]
            return section_cache[x]

        def fitted(x, angle, ease):
            ctr, angles, radii, weights = section(x)
            angle %= math.tau
            hi = int(np.searchsorted(angles, angle, side='right')) % len(angles)
            lo = (hi-1) % len(angles)
            t = ((angle-angles[lo]) % math.tau) / ((angles[hi]-angles[lo]) % math.tau)
            radius = (1-t)*radii[lo]+t*radii[hi]+ease
            direction = np.array((math.cos(angle), math.sin(angle)))
            return np.r_[side*x, ctr+direction*radius], interpolate(weights[lo], weights[hi], t)

        ring = {}; cut_vertices = {}; retained = []; materials = []
        ctr, _, _, _ = section(start)

        def angle_of(p):
            return math.atan2(p[2]-ctr[1], p[1]-ctr[0]) % math.tau

        for fc, mat in zip(faces, mats):
            xs = [side*verts[v][0] for v in fc]
            if mat != 10 or max(abs(verts[v][2]-height) for v in fc) > .15 or max(xs) < start:
                retained.append(fc); materials.append(mat); continue
            clipped = []
            for i, j in zip(fc, fc[1:]+fc[:1]):
                a, b = side*verts[i][0]-start, side*verts[j][0]-start
                if a < 0: clipped.append(i)
                if (a < 0) == (b < 0): continue
                edge = tuple(sorted((i, j)))
                if edge not in cut_vertices:
                    t = a/(a-b); p = (1-t)*np.array(verts[i])+t*np.array(verts[j])
                    key = tuple(np.round(p, 6))
                    if key not in ring:
                        ring[key] = add(p, (1-t)*np.array(uvs[i])+t*np.array(uvs[j]), interpolate(skin[i], skin[j], t))
                    cut_vertices[edge] = ring[key]
                clipped.append(cut_vertices[edge])
            for j in range(1, len(clipped)-1):
                retained.append((clipped[0], clipped[j], clipped[j+1])); materials.append(mat)
        faces[:] = retained; mats[:] = materials
        first = sorted(ring.values(), key=lambda i: angle_of(verts[i]))
        assert len(first) >= 7, (adult, side, len(first))
        first_angles = np.array([angle_of(verts[i]) for i in first])
        # Blend the shoulder directly into the sleeve so the upper arm, elbow
        # and forearm share one silhouette even when the elbow is flexed.
        transition = .117 if adult else .104
        upper = {i for fc, mat in zip(faces, mats) if mat == 10 for i in fc}
        allowance = .0033 if adult else .0028
        for i in upper:
            p = np.asarray(verts[i]); x = side*p[0]
            if x < transition or x > start+1.e-6 or abs(p[2]-height) > .081: continue
            center = section(min(start,x))[0]
            angle = math.atan2(p[2]-center[1], p[1]-center[0])
            target, weights = fitted(min(start,x), angle, allowance)
            t = np.clip((x-transition)/(start-transition), 0, 1); t *= t*(3-2*t)
            verts[i] = p*(1-t)+target*t
            skin[i] = interpolate(skin[i], weights, t)

        def face(a,b,c,mat):
            faces.append((a,c,b) if side<0 else (a,b,c)); mats.append(mat)

        directions = np.arange(segments)*math.tau/segments
        rows = [(x, allowance, 23) for x in np.linspace(start,cuff-.005,31)[1:]]
        # Roll just the edge of the fabric back inside, keeping the cuff thin.
        rows += [(cuff-.003,allowance+.0004,24),(cuff-.001,allowance+.00055,24),
                 (cuff,allowance,24),(cuff+.0003,allowance-.0008,24),
                 (cuff-.0006,allowance-.0015,24),(cuff-.002,allowance-.0016,24)]
        previous = None
        for x, room, mat in rows:
            row = []
            for j, angle in enumerate(directions):
                p, weights = fitted(x, angle, room)
                row.append(add(p, (j/segments,(x-start)/(cuff-start)), weights))
            if previous is None:
                j0 = int(np.argmin((directions-first_angles[0])%math.tau))
                circle = list(range(j0,segments))+list(range(j0))
                a = np.r_[first_angles,first_angles[0]+math.tau]
                b = first_angles[0]+(directions[circle]-first_angles[0])%math.tau
                b = np.r_[b,b[0]+math.tau]
                i=j=0
                while i<len(first) or j<segments:
                    v, u = first[i%len(first)], row[circle[j%segments]]
                    if j==segments or (i<len(first) and a[i+1]<b[j+1]):
                        face(v,first[(i+1)%len(first)],u,mat); i+=1
                    else:
                        face(v,row[circle[(j+1)%segments]],u,mat); j+=1
            else:
                for j in range(segments):
                    n=(j+1)%segments
                    face(previous[j],previous[n],row[n],mat)
                    face(previous[j],row[n],row[j],mat)
            previous=row
