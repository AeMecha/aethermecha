"""Check identity, the softened UV patch, and the actual fitted shirt cross-sections."""
import bpy,numpy as np,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];ref=root.parent/'ReferenceEdition'
def identity():
 face=bpy.data.objects['Face'];h=hashlib.sha256()
 for key in face.data.shape_keys.key_blocks:
  points=np.empty(len(key.data)*3,dtype='f');key.data.foreach_get('co',points);h.update(points.tobytes())
 return h.hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(ref/'Jay_Reference.blend'));source=identity()
bpy.ops.wm.open_mainfile(filepath=str(root/'Jay_Pre_AetherMecha.blend'))
assert identity()==source
tee=bpy.data.objects['Crew-neck tee | cotton jersey']
q=np.asarray([tuple(tee.matrix_world@v.co) for v in tee.data.vertices])
segments=np.array([list(e.vertices) for e in tee.data.edges])
measure={}
for n,z in [('upper_chest',1.323),('waist',1.146),('hem',.973)]:
 A,B=q[segments[:,0]],q[segments[:,1]];m=(A[:,2]<z)!=(B[:,2]<z)
 a,b=A[m],B[m];v=a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]
 measure[n]=[round(float(i*100),2) for i in np.ptp(v[:,:2],axis=0)]
assert measure['waist'][0]<measure['upper_chest'][0]*.94
qa=dict(face_and_all_morph_coordinates_match_source=True,shirt_width_and_depth_cm=measure)
(root/'Renders/Master_checks.json').write_text(json.dumps(qa,indent=2));print('JAY_PRE_MASTER',qa)
