import struct,json,numpy as np
from pathlib import Path
def load_vrm(path):
 data=Path(path).read_bytes();n=struct.unpack_from('<I',data,12)[0];g=json.loads(data[20:20+n]);raw=data[28+n:]
 def view(b,dt,count,size=1,offset=0):
  v=g['bufferViews'][b];return np.frombuffer(raw,dtype=dt,count=count*size,offset=v.get('byteOffset',0)+offset).reshape(count,size).copy()
 def acc(i):
  a=g['accessors'][i];size={'VEC3':3,'VEC2':2,'VEC4':4,'SCALAR':1}[a['type']];dt={5123:'<u2',5125:'<u4',5126:'<f4',5121:'u1'}[a['componentType']];n=a['count']
  x=view(a['bufferView'],dt,n,size,a.get('byteOffset',0)) if 'bufferView' in a else np.zeros((n,size),dtype=dt)
  if 'sparse' in a:
   z=a['sparse'];idx=z['indices'];sub=view(idx['bufferView'],{5121:'u1',5123:'<u2',5125:'<u4'}[idx['componentType']],z['count'],1,idx.get('byteOffset',0)).ravel();v=z['values'];x[sub]=view(v['bufferView'],dt,len(sub),size,v.get('byteOffset',0))
  return x
 b=next(z for z in g['extensions']['VRM']['blendShapeMaster']['blendShapeGroups'] if z['presetName'].lower()=='blink')['binds'][0];rows=[]
 for pr in g['meshes'][b['mesh']]['primitives']:
  m=g['materials'][pr['material']]['name'];tri=acc(pr['indices']).reshape(-1,3);inds,remap=np.unique(tri,return_inverse=True);p=acc(pr['attributes']['POSITION'])[inds];ds=acc(pr['targets'][b['index']]['POSITION'])[inds];rows.append((m,p,ds,remap.reshape(-1,3)))
 return rows

from scipy.optimize import linear_sum_assignment
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix

def islands(vertices, triangles):
 a=triangles.ravel();b=triangles[:,[1,2,0]].ravel()
 graph=coo_matrix((np.ones(len(a)),(a,b)),(len(vertices),len(vertices))).tocsr()
 groups=connected_components(graph,directed=False)[1];idx=np.unique(triangles)
 return [idx[groups[idx]==v] for v in np.unique(groups[idx])]

def eye_deltas(name,vertices,triangles,slots,root):
 if not name.startswith('Ruby_'):
  rows=load_vrm(root/'VRoidCast'/name/(name+'.vrm'))
  coords=np.vstack([p for _,p,_,_ in rows])[:,[0,2,1]]*100
  delta=np.vstack([d for _,_,d,_ in rows])[:,[0,2,1]]*100
  dist,index=cKDTree(coords).query(vertices)
  values=np.where((dist<.001)[:,None],delta[index],0.)
  assert (np.linalg.norm(values,axis=1)>.01).sum()>350
  return values
 # The eight custom portraits use differently fitted heads. Match each skin/lash island
 # separately so a nearby iris or hair card cannot borrow a lid vertex's displacement.
 ref=root.parents[2]/'Characters/Jay/ReferenceEdition/Base/HairSample_Male.vrm'
 rows=load_vrm(ref)
 axes=np.array([100.,-100.,100.])
 targets=islands(vertices,triangles[slots==1])
 face=next(i for i in targets if len(i)==596);main=vertices[face]
 orig=next(p[:,[0,2,1]]*axes for mat,p,d,t in rows if 'Face_' in mat and len(p)==596)
 scale=np.ptp(main,axis=0)/np.ptp(orig,axis=0);offset=main.min(0)-orig.min(0)*scale
 values=np.zeros_like(vertices);assigned=set()
 for mat,p,d,tri in rows:
  pos=p[:,[0,2,1]]*axes;delta=d[:,[0,2,1]]*axes
  for idx in islands(p,tri):
   if np.linalg.norm(delta[idx],axis=1).max()<.005:continue
   q=pos[idx];expected=q*scale+offset
   candidates=[k for k,v in enumerate(targets) if k not in assigned and len(v)==len(q)]
   if not candidates:raise ValueError((name,mat,len(q)))
   def cost(k):
    g=vertices[targets[k]]
    return np.linalg.norm(g.mean(0)-expected.mean(0))+np.linalg.norm(np.ptp(g,axis=0)-np.ptp(expected,axis=0))*.35
   k=min(candidates,key=cost);ids=targets[k];g=vertices[ids]
   assert cost(k)<4.,(name,mat,cost(k))
   assigned.add(k)
   def norm(a):return (a-a.mean(0))/np.maximum(np.ptp(a,axis=0),.15)
   dest,src=linear_sum_assignment(cdist(norm(g),norm(q)))
   local=np.ptp(g,axis=0)/np.maximum(np.ptp(q,axis=0),.01)
   values[ids[dest]]=delta[idx[src]]*np.clip(local,scale*.80,scale*1.20)
 assert len(assigned)>=5
 return values
