"""Build a continuous skinned neck between the actual wardrobe and portrait boundaries."""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree


def edge_loops(points,faces):
    ids,inv = np.unique(faces,return_inverse=True)
    coords,first,weld = np.unique(points[ids].round(3),axis=0,return_index=True,return_inverse=True)
    f = weld[inv.reshape(-1,3)]
    e,count = np.unique(np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0,return_counts=True)
    e=e[count==1]
    verts,im=np.unique(e,return_inverse=True)
    g=csr_matrix((np.ones(len(e)),im.reshape(-1,2).T),shape=(len(verts),len(verts)))
    _,labels=connected_components(g,directed=False)
    for k in np.unique(labels):
        yield ids[first[verts[labels==k]]]


def sort_ring(indices,points):
    v=points[indices];center=(v[:,:2].max(0)+v[:,:2].min(0))*.5
    angle=np.mod(np.arctan2(v[:,1]-center[1],v[:,0]-center[0]),2*np.pi)
    order=np.argsort(angle)
    return indices[order],angle[order]


def connect(a,ta,b,tb):
    # Advance around two closed contours, using angular order to accommodate
    # different vertex counts. Both contours complete exactly one revolution.
    ta=np.r_[ta,ta[0]+2*np.pi];tb=np.r_[tb,tb[0]+2*np.pi]
    i=j=0;faces=[]
    while i<len(a) or j<len(b):
        if j==len(b) or (i<len(a) and ta[i+1]<tb[j+1]):
            faces.append((a[i%len(a)],b[j%len(b)],a[(i+1)%len(a)]));i+=1
        else:
            faces.append((a[i%len(a)],b[j%len(b)],b[(j+1)%len(b)]));j+=1
    return faces


def build_collar(points,faces,slots,patch,fitted,weights,names):
    """Fit the retained edges in place and return the skinned connecting strip."""
    mask=np.zeros(len(faces),bool);mask[patch]=True
    body=[]
    for ring in edge_loops(points,faces[slots==0]):
        q=points[ring]
        if q[:,2].min()>131 and q[:,2].max()<147 and abs(q[:,0]).max()<10 and np.ptp(q[:,0])>10:
            body.append(ring)
    portrait=[]
    for ring in edge_loops(points,faces[(slots==1)&~mask]):
        q=points[ring]
        if q[:,2].min()>137 and q[:,2].max()<149 and abs(q[:,0]).max()<5.5 and np.ptp(q[:,0])>4 and np.ptp(q[:,2])<1.55 and q[:,1].max()<1.5:
            portrait.append(ring)
    if len(body)!=1 or len(portrait)!=1:
        raise ValueError('Could not isolate neck boundaries '+str(([len(x) for x in body],[len(x) for x in portrait])))
    lo,la=sort_ring(body[0],points);hi,ha=sort_ring(portrait[0],points)
    portrait_faces=faces[(slots==1)&~mask]
    ids,inv=np.unique(portrait_faces,return_inverse=True)
    _,weld=np.unique(points[ids].round(3),axis=0,return_inverse=True)
    triangles=weld[inv.reshape(-1,3)]
    graph=csr_matrix((np.ones(triangles.size),(triangles.ravel(),np.roll(triangles,1,axis=1).ravel())),
                     shape=(weld.max()+1,weld.max()+1))
    _,groups=connected_components(graph,directed=False)
    shell=ids[np.isin(groups[weld],np.unique(groups[weld[np.searchsorted(ids,hi)]]))]
    center=(points[hi,:2].min(0)+points[hi,:2].max(0))*.5
    angle_at=np.mod(np.arctan2(points[shell,1]-center[1],points[shell,0]-center[0]),2*np.pi)
    above=points[shell,2]-np.interp(angle_at,ha,points[hi,2],period=2*np.pi)
    # Rue's original portrait rim passes underneath the rear collar. Raise
    # that rim into the nape, releasing the adjustment beneath the jaw.
    clearance=np.maximum(0.,np.interp(ha,la,fitted[lo,2],period=2*np.pi)+3.65-fitted[hi,2])
    u=np.clip(above/4.8,0.,1.);gate=1.-u*u*(3.-2.*u)
    radius=np.linalg.norm(points[shell,:2]-center,axis=1)
    rim=np.interp(angle_at,ha,np.linalg.norm(points[hi,:2]-center,axis=1),period=2*np.pi)
    outside=np.clip((radius-rim-.12)/1.5,0.,1.)
    gate*=1.-outside*outside*(3.-2.*outside)
    lift=np.interp(angle_at,ha,clearance,period=2*np.pi)
    u=np.clip(above/np.maximum(7.5,3.0*lift),0.,1.)
    far=np.clip((radius-rim-.6)/5.0,0.,1.)
    fitted[shell,2]+=lift*(1.-u*u*(3.-2.*u))*(1.-far*far*(3.-2.*far))
    from ruby_projection_anatomy import preserve_folded_edges
    preserve_folded_edges(points,fitted,portrait_faces)
    # Form an even skinning ring before interpolating through the throat.
    # The portrait is rigid above the jaw and supported by the neck below it.
    w=np.zeros(weights.shape[1]);index=list(names).index
    w[[index('bip01-spine2'),index('bip01-neck'),index('bip01-head')]]=[.27,.55,.18]
    weights[shell]+=gate[:,None]*(w-weights[shell])
    # The wardrobe opening follows the chest. Old head influences at the rear
    # collar made adjacent edge vertices move apart while the dancer turned.
    body_ids=np.unique(faces[slots==0])
    distance=cKDTree(points[lo]).query(points[body_ids])[0]
    keep=distance<4.2
    ids=body_ids[keep]
    u=distance[keep]/4.2
    gain=(1.-u*u*(3.-2.*u))[:,None]
    joints=[index('bip01-spine2'),index('bip01-neck'),index('bip01-head')]
    old=weights[np.ix_(ids,joints)]
    weights[np.ix_(ids,joints)]+=gain*(old.sum(1)[:,None]*np.array([.94,.06,0.])-old)
    # Importing the portrait splits vertices at UV seams. Several wedges on the
    # cut differ by less than a micron in the original but acquired different
    # offsets during fitting. Join every copy used by the surviving faces.
    retained=faces[(slots==0)|((slots==1)&~mask)]
    used=np.unique(retained)
    use=used[(abs(points[used,0])<11.)&(points[used,2]>130.)&(points[used,2]<151.)]
    pairs=cKDTree(points[use]).query_pairs(.001,output_type='ndarray')
    graph=csr_matrix((np.ones(len(pairs)),pairs.T),shape=(len(use),len(use)))
    count,groups=connected_components(graph,directed=False)
    freq=np.bincount(groups,minlength=count)[:,None]
    original=points.copy()
    for field in (original,fitted,weights):
        sums=np.zeros((count,field.shape[1]))
        np.add.at(sums,groups,field[use])
        field[use]=(sums/freq)[groups]
    preserve_folded_edges(original,fitted,retained)
    # Sample each boundary periodically on the intermediate rings. The neck
    # flares toward the collarbones and has a flatter tangent at the upper jaw.
    angle=np.arange(48)*2*np.pi/48.
    def sample(values,angles):
        return np.column_stack([np.interp(angle,angles,col,period=2*np.pi) for col in values.T])
    low,high=sample(fitted[lo],la),sample(fitted[hi],ha)
    lower_w,upper_w=sample(weights[lo],la),sample(weights[hi],ha)
    rows=[fitted[lo]];bones=[weights[lo]];angles=[la]
    for t in (.18,.36,.54,.72,.87):
        v=high+(low-high)*(1.-t)**1.55
        v[:,2]=low[:,2]*(1.-t)+high[:,2]*t
        rows.append(v);bones.append(lower_w*(1.-t)+upper_w*t);angles.append(angle)
    rows.append(fitted[hi]);bones.append(weights[hi]);angles.append(ha)
    strips=[];offset=0
    for j in range(len(rows)-1):
        start=np.arange(len(rows[j]))+offset;offset+=len(start)
        end=np.arange(len(rows[j+1]))+offset
        strips.extend(connect(start,angles[j],end,angles[j+1]))
    tri=np.asarray(strips);p=np.concatenate(rows);w=np.concatenate(bones)
    # Use the original opaque skin swatch from the portrait atlas.
    uvs=np.concatenate([np.column_stack((.25+.045*np.cos(a),.117+.003*j+.004*np.sin(a))) for j,a in enumerate(angles)])
    return p,tri,w,uvs,lo,hi
