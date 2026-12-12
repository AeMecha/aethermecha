"""Fit the bartender's ruby service dress to the project's Sample3 performer."""
from pathlib import Path
import bpy,bmesh,addon_utils,sys,math,json
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1];cast=D.parents[1]/'Environments/RefluxCity/TheRuby/VRoidCast/Sample3'
bpy.ops.wm.read_factory_settings(use_empty=True);addon_utils.enable('bl_ext.user_default.vrm',default_set=True)
bpy.ops.import_scene.vrm(filepath=str(cast/'Sample3.vrm'))
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');face=bpy.data.objects['Face'];body=bpy.data.objects['Body'];bpy.data.objects.remove(bpy.data.objects['Hair001'],do_unlink=True)
sys.path.insert(0,str(D.parent/'Jay/ReferenceEdition/Scripts'));import atelier as a
a.ROOT=D;a.ARM=arm
names=['Mouth','Sclera','Liner','Lashes','Brows','Iris','EyeLight','Face','EyeExtra','Skin','Dress','Boots','Roots']
extra=['Arms','Ruby','Gold','SideSilk','Binding','Ribbon','Nameplate']
for name in names+extra:
    m=a.material(name,name,cut=name in ['Brows','Liner','Lashes','EyeLight','EyeExtra','Iris']);m.name='KiKi_'+name
    bs=m.node_tree.nodes.get('Principled BSDF')
    if name=='Gold':bs.inputs['Metallic'].default_value=.73
for ob,slots in [(face,names[:9]),(body,names[9:])]:
    for j,slot in enumerate(slots):ob.data.materials[j]=a.MATERIALS[slot]
m=body.data;m.calc_loop_triangles();pts=[body.matrix_world@v.co for v in m.vertices]
skin_tree=BVHTree.FromPolygons(pts,[[i for i in t.vertices] for t in m.loop_triangles if t.material_index==0],all_triangles=True)
for i in {i for f in m.polygons if f.material_index==1 for i in f.vertices}:
    pt=pts[i];weight=min(1.,max(0.,(abs(pt.x)-.21)/.14))
    if not weight:continue
    near,normal,_,dist=skin_tree.find_nearest(pt)
    if near is not None and dist>.005:
        fitted=near+(pt-near).normalized()*(.004+.24*dist);pts[i]=pt.lerp(fitted,weight);m.vertices[i].co=body.matrix_world.inverted()@pts[i]
m.update()
# Cut only the garment polygons. Keep the donor's weighted elbow, wrist and hand geometry.
bm=bmesh.new();bm.from_mesh(m);world=body.matrix_world
for side in (-1,1):
    for width in (.222,.229,.232,.245):
        faces=[f for f in bm.faces if f.material_index==1]
        geom=set(faces)
        for face_piece in faces:geom.update(face_piece.edges);geom.update(face_piece.verts)
        x=side*width
        bmesh.ops.bisect_plane(bm,geom=list(geom),plane_co=world.inverted()@Vector((x,0,0)),
                              plane_no=(world.to_3x3().transposed()@Vector((side,0,0))).normalized(),dist=1e-7)
    cut=[f for f in bm.faces if f.material_index==1 and side*(world@f.calc_center_median()).x>.24501]
    bmesh.ops.delete(bm,geom=cut,context='FACES')
# Shape the entire opening in the garment topology, including the back neckline.
# Intersect the curved cutting surface in flattened coordinates, preserving the donor's UVs and skin weights.
def neckline(x,y):
    depth=np.clip((y+.060)/.112,0.,1.)
    return 1.284+.052*depth*depth*(3-2*depth)+.086*(min(abs(x),.16)/.11)**2

upper=[f for f in bm.faces if f.material_index==1 and
       abs((world@f.calc_center_median()).x)<.185 and (world@f.calc_center_median()).z>1.235]
edges={edge for face in upper for edge in face.edges}
bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=2,use_grid_fill=True)
inverse=world.inverted()
def garment():
    faces=[f for f in bm.faces if f.material_index==1]
    edges={e for f in faces for e in f.edges};verts={v for f in faces for v in f.verts}
    return faces,edges,verts
for vert in garment()[2]:
    v=world@vert.co;v.z-=neckline(v.x,v.y);vert.co=inverse@v
for level in (-.009,-.003,0.):
    faces,edges,verts=garment()
    bmesh.ops.bisect_plane(bm,geom=faces+list(edges)+list(verts),plane_co=inverse@Vector((0,0,level)),
                          plane_no=(world.to_3x3().transposed()@Vector((0,0,1))).normalized(),dist=1e-7)
bmesh.ops.delete(bm,geom=[f for f in garment()[0] if (world@f.calc_center_median()).z>.00001],context='FACES')
for vert in garment()[2]:
    v=world@vert.co;distance=-v.z;v.z+=neckline(v.x,v.y)
    if distance<.023:
        nearest,normal,_,offset=skin_tree.find_nearest(v)
        if nearest is not None and .004<offset<.025:
            v=v.lerp(nearest+(v-nearest).normalized()*.0035, .70*max(0.,1-distance/.023))
    vert.co=inverse@v
bm.to_mesh(m);bm.free();m.update();m.calc_loop_triangles();pts=[world@v.co for v in m.vertices]
cloth=BVHTree.FromPolygons(pts,[[i for i in t.vertices] for t in m.loop_triangles if t.material_index==1],all_triangles=True)
def front(x,z):
    v=cloth.ray_cast(Vector((x,-.47,z)),Vector((0,1,0)),1.)[0]
    if v:return v.y
    return -.083
# Use the donor's skinned, fitted dress pattern. Break up the silhouette with darker side gores, contrasting cuffs and hem.
for mat in ['SideSilk','Binding','Ribbon','Arms','Gold']:m.materials.append(a.MATERIALS[mat])
for poly in m.polygons:
    center=sum((pts[i] for i in poly.vertices),Vector())/len(poly.vertices)
    x,y,z=center
    if poly.material_index==0 and ((abs(x)>.175 and z>1.19) or (abs(x)<.205 and z>1.237)):
        poly.material_index=7
    if poly.material_index!=1:continue
    if abs(x)<.16 and z>1.25 and neckline(x,y)-z<.011:poly.material_index=6 if neckline(x,y)-z<.004 else 5
    elif abs(x)>.220 and z>1.25:poly.material_index=8 if .229<abs(x)<.232 else 5
    elif .665<z<.692:poly.material_index=5
    elif ((abs(x)>.130 and .83<z<1.32) or (abs(x)>.095 and abs(y)<.048 and z<1.13)):poly.material_index=4
    elif 1.061<z<1.086:poly.material_index=6
ch='J_Bip_C_UpperChest'
# A bias-cut satin facing crosses the jacquard bodice. Its rolled edge follows the bust.
lapel=[]
for t in np.linspace(0,1,65):
    x=-.084+.132*t+.018*math.sin(math.pi*t)
    width=.018+.013*math.sin(math.pi*t)
    strip=[]
    for across in np.linspace(-.5,.5,9):
        sx=x+width*across;z=1.112+(neckline(sx,-.09)-.007-1.112)*t;strip.append((sx,front(sx,z)-.0028-.002*(1-(2*across)**2),z))
    lapel.append(strip)
a.surface('Garnet bias facing',lapel,'SideSilk',a.torso)
a.tube('Rose piping', [line[0] for line in lapel],.00135,'Gold',a.torso,8)
a.tube('Silk welt', [line[-1] for line in lapel],.00165,'Ribbon',a.torso,8)
# The strip sewn to the dress projects the name just forward of the fabric.
badge_z=1.269
def sheet_plane(x,z):return .22*(x-.052)+.26*(z-badge_z)
depth=min(front(x,z)-sheet_plane(x,z) for x in np.linspace(.010,.098,15) for z in np.linspace(1.250,1.292,7))-.0125
rows=[]
for v in np.linspace(0,1,7):
    row=[]
    for u in np.linspace(0,1,17):
        x=.010+.088*u;z=1.254+.035*v+.004*u
        row.append((x,depth+sheet_plane(x,z)-.0007*math.sin(math.pi*u),z))
    rows.append(row)
a.surface('KiKi | projected house identification',rows,'Nameplate',ch)
socket=[(x,front(x,z)-.0034,z-.0052) for x,_,z in rows[0][2:-2]]
a.tube('Projector | dark housing',socket,.0022,'Binding',ch,10)
a.tube('Projector | luminous slit',[(x,y-.0019,z+.0009) for x,y,z in socket],.00072,'Gold',ch,8)

# Fit each collar edge to the actual donor neck. Skin and throat rotate together.
neck='J_Bip_C_Neck'
def collar_weights(v):return {neck:.94,ch:.06}
angles=np.arange(80)*math.tau/80
def edge(z,clearance):
    out=[]
    for angle in angles:
        direction=Vector((math.sin(angle),-math.cos(angle),0))
        center=Vector((0,.007,z));p=skin_tree.ray_cast(center,direction,.094)[0]
        if p is None:raise ValueError(('missing neck cross section',z,angle))
        out.append(p+direction*clearance)
    return out
rings=[edge(1.4077,.0027),edge(1.4090,.0038),edge(1.416,.0043),edge(1.420,.0037),edge(1.4213,.0026)]
a.surface('Ruby House | velvet collar',rings,'Binding',collar_weights,closed=True)
for idx in (1,3):a.tube('Collar | oxblood rolled edge',rings[idx],.0009,'SideSilk',collar_weights,8,True)
point=rings[2][0];cx,cy,cz=point.x,point.y-.002,point.z-.004
outline=[(0,.0111),(.0083,.0020),(.0069,-.0023),(0,-.0138),(-.0069,-.0023),(-.0083,.002)]
girdle=[(cx+x,cy-.0015,cz+z) for x,z in outline]
a.tube('Ruby | rose gold bezel',girdle,.00135,'Gold',collar_weights,9,True)
table=[(cx+.53*x,cy-.0058,cz+.55*z) for x,z in outline]
verts=girdle+table+[(cx,cy-.0063,cz)];N=len(outline);faces=[]
for j in range(N):
    k=(j+1)%N;faces.extend([(j,N+j,N+k),(j,N+k,k),(N+j,2*N,N+k)])
a.mesh('Ruby | step-cut garnet',verts,faces,[[(0,0),(.5,1),(1,0)]]*len(faces),'Ruby',collar_weights,False)
# Restyle the source scalp under the strands. Free lengths use the animated strand groom.
mats={k:(a.MATERIALS[k].name) for k in names+extra};objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
for o in objs:
    for mod in list(o.modifiers):
        if mod.type=='ARMATURE':o.modifiers.remove(mod)
    mx=o.matrix_world.copy();o.parent=None;o.matrix_world=Matrix.Identity(4)
    o.data.transform(Matrix.Rotation(math.pi,4,'Z')@mx,shape_keys=True)
bpy.data.objects.remove(arm,do_unlink=True)
old=set(bpy.context.scene.objects);bpy.ops.import_scene.fbx(filepath=str(cast/'SK_Sample3.fbx'),use_anim=False)
native=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
for o in set(bpy.context.scene.objects)-old:
    if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
for o in objs:
    o.parent=native;mod=o.modifiers.new('House skeleton','ARMATURE');mod.object=native
    # Keep a single, consistent UV channel through the FBX join.
    uv=o.data.uv_layers.active
    if uv:uv.name='Surface'
    for f in o.data.polygons:f.use_smooth=True
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(D/'KiKi.blend'))
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=face;bpy.ops.object.join();face.name='KiKi';native.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(D/'Exports/SK_KiKi.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')
print('KIKI',len(face.data.vertices),len(native.data.bones),list(k.name for k in face.data.shape_keys.key_blocks if 'Close' in k.name)[:3])
