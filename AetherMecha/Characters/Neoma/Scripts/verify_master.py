"""Compare the original shared seam with the edited face and body, in metres."""
from pathlib import Path
import bpy,json,os,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
work=Path(os.environ.get('NEOMA_WORK','/tmp/neoma-handoff'))
def positions(o):
 m=np.array(o.matrix_world)
 return np.asarray([tuple(v.co) for v in o.data.vertices])@m[:3,:3].T+m[:3,3]
bpy.ops.wm.open_mainfile(filepath=str(work/'clean-base.blend'))
oldbody=positions(bpy.data.objects['Body']); oldface=positions(bpy.data.objects['Face'])
faceidx={tuple(k.round(5)):i for i,k in enumerate(oldface)}
common=[(i,faceidx[tuple(v.round(5))]) for i,v in enumerate(oldbody) if tuple(v.round(5)) in faceidx and v[2]>1.35]
assert common
bpy.ops.wm.open_mainfile(filepath=str(root/'Neoma.blend'))
body=bpy.data.objects['Body']; face=bpy.data.objects['Face']
a,b=positions(body),positions(face)
distances=[np.linalg.norm(a[i]-b[j])*1000 for i,j in common]
assert max(distances)<.09, max(distances)
chest=(oldbody[:,2]>1.155)&(oldbody[:,2]<1.254)&(oldbody[:,1]<-.074)
qa=dict(shared_seam_vertices=len(common),max_seam_gap_mm=round(max(distances),4),max_bust_depth_change_mm=round(float((oldbody[chest,1]-a[chest,1]).max()*1000),2),
        packed_surface_images=len([im for im in bpy.data.images if im.name.startswith('NM_Texture_') and im.packed_file]),
        native_blender=bpy.app.version_string)
assert qa['packed_surface_images']==14,qa
out=root/'Renders/Master_checks.json';out.write_text(json.dumps(qa,indent=2)); print('NEOMA_MASTER',qa)
