"""Open-ocean swell and ribbons of water along the actual eroded first-floor slab."""
import bpy,math,random
from pathlib import Path
dst=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
def export(name,V,F,UV):
    me=bpy.data.meshes.new(name);me.from_pydata([(x*.01,-y*.01,z*.01) for x,y,z in V],[],[tuple(reversed(f)) for f in F]);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    uv=me.uv_layers.new()
    for p in me.polygons:
        p.use_smooth=True
        for i in p.loop_indices:
            u,v=UV[me.loops[i].vertex_index];uv.data[i].uv=(u,1-v)
    me.materials.append(bpy.data.materials.new(name))
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(dst/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE',bake_anim=False)
V=[];F=[];UV=[]
for j in range(90):
    for i in range(143):
        u=i/142;v=j/89;V.append(((u-.5)*8000,-4800+6400*v,-20));UV.append((u,v))
        if j*i:
            k=len(V)-1;F.append((k-144,k-143,k,k-1))
export('SM_TerraceSwell',V,F,UV)
V=[];F=[];UV=[]
for slot,(a,b) in enumerate([(-820,-418),(-306,28),(140,412)]):
    offset=len(V)
    for j in range(13):
        z=j/12
        for i in range(29):
            s=i/28;x=a+(b-a)*s;V.append((x,-563-9*math.sin(s*6.+slot)-30*z**1.45,275-286*z));UV.append(((slot+s)/3,z))
            if i*j:
                k=len(V)-1;F.append((k-30,k-29,k,k-1))
export('SM_TerraceRunoff',V,F,UV)
