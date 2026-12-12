"""Build portrait variants on the performers' production rigs, including all speech shapes."""
from pathlib import Path
import bpy,math,json,sys,numpy as np
from mathutils import Vector
out=Path(__file__).resolve().parents[1]/'Source/HandoffCast'
root=Path('/mnt/MECHA/AetherMecha/Characters')
def smooth(a,b,v):
    r=np.clip((v-a)/(b-a),0,1);return r*r*(3-2*r)
def sculpt(v,name,part):
    x,y,z=v.T;u=np.abs(x);sg=np.sign(x);front=smooth(.017,.084,-y)
    eye=np.exp(-((u-.045)/.040)**4-((z-1.606)/.024)**4)*front
    jaw=np.exp(-((z-1.524)/.027)**2)*smooth(.005,.05,u)
    chin=np.exp(-((z-1.509)/.025)**2)*front
    lower=np.exp(-((z-1.552)/.028)**2)*front
    temple=np.exp(-((z-1.624)/.045)**2)*smooth(.057,.083,u)
    ridge=np.exp(-((z-1.624)/.009)**2-((u-.044)/.032)**4)*front
    nose=np.exp(-(x/.019)**2-((z-1.576)/.023)**2)*front
    wing=np.exp(-((u-.015)/.010)**2-((z-1.563)/.009)**2)*front
    cheek=np.exp(-((u-.065)/.024)**2-((z-1.58)/.020)**2)*front
    lip=np.exp(-(x/.035)**4-((z-1.545)/.012)**2)*front
    w=smooth(1.477,1.502,z)
    dx=sg*(.009*jaw+.003*lower-(.005 if name=='Al' else .0028)*temple+.003*wing)-sg*(u-.045)*(.26 if name=='Al' else .19)*eye
    dy=-.011*chin-.005*ridge-.006*nose-.0025*cheek+.003*eye
    dz=-(.010 if name=='Al' else .007)*chin-(z-1.605)*(.38 if name=='Al' else .31)*eye
    if name=='Chuck':dz+=.0025*sg*smooth(.01,.035,u)*lip
    if part.startswith('Satin black'):
        dx=-.001*sg;dy=-.0025*np.ones_like(y);dz=(z-1.606)*.06-.001
    return v+w[:,None]*np.stack(np.broadcast_arrays(dx,dy,dz),1)
def warp(o,n):
    matrix=np.array(o.matrix_world);inv=np.linalg.inv(matrix);mesh=o.data
    def coordinates(data):
        xyz=np.empty((len(data),3),'f')
        data.foreach_get('co',xyz.ravel())
        return xyz
    keys=mesh.shape_keys
    basis=coordinates(keys.reference_key.data if keys else mesh.vertices)
    world=basis@matrix[:3,:3].T+matrix[:3,3]
    displacement=sculpt(world,n,o.name)-world
    if keys:
        # Keep the calibrated lip, dental and eyelid contacts. Put portrait form
        # into the silhouette and chin, leaving the moving surface near its rig.
        x,y,z=world.T
        mouth=np.exp(-(np.abs(x)/.055)**6-((z-1.549)/.031)**6)
        eye=np.exp(-((np.abs(x)-.046)/.047)**6-((z-1.610)/.025)**6)
        midface=smooth(.022,.061,-y)*np.maximum(eye,mouth)
        displacement*=1-.93*midface[:,None]
    offset=(displacement@inv[:3,:3].T).astype('f')
    if keys:
        worst=0.
        for key in keys.key_blocks:
            orig=coordinates(key.data)
            shaped=orig+offset
            worst=max(worst,float(np.max(np.abs((shaped-(basis+offset))-(orig-basis)))))
            key.data.foreach_set('co',shaped.ravel())
        assert worst<3e-6,(o.name,worst)
        print('Original expression deltas',n,o.name,len(keys.key_blocks),worst)
    mesh.vertices.foreach_set('co',(basis+offset).ravel())
    mesh.update()
def fit_lenses(arm):
    mat=bpy.data.materials.new('Al_Lens')
    for rim in [o for o in bpy.context.scene.objects if o.name.startswith('Satin black / bevelled eyewire')]:
        verts=[rim.matrix_world@v.co for v in rim.data.vertices]
        border=[sum(verts[i:i+8],Vector())/8 for i in range(0,len(verts),8)]
        center=sum(border,Vector())/len(border)
        vs=[center+Vector((0,-.002,0))]+[center+(p-center)*.997 for p in border]
        tris=[[0,i+1,(i+1)%len(border)+1] for i in range(len(border))]
        mesh=bpy.data.meshes.new('Prescription glass');mesh.from_pydata(vs,[],tris);mesh.materials.append(mat)
        ob=bpy.data.objects.new('Thin slightly bowed lens',mesh);bpy.context.collection.objects.link(ob);mesh.uv_layers.new(name='Surface')
        vg=ob.vertex_groups.new(name='J_Bip_C_Head');vg.add(list(range(len(vs))),1.,'REPLACE')
        ob.parent=arm;ob.modifiers.new('Head','ARMATURE').object=arm
# Blender arguments after the UV directory optionally limit the export to one actor.
actors = ('Al','Chuck')
if '--' in sys.argv:
    actors = sys.argv[sys.argv.index('--')+2:] or actors
for n in actors:
    bpy.ops.wm.open_mainfile(filepath=str(root/n/(n+'.blend')));arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
    if '--' in sys.argv:
        # The texture baker uses the canonical, unposed UV layout.
        dest=Path(sys.argv[sys.argv.index('--')+1]);dest.mkdir(parents=True,exist_ok=True)
        face=bpy.data.objects['Face'];mesh=face.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active.data
        tri=[(list(t.vertices),[list(uv[i].uv) for i in t.loops],mesh.materials[t.material_index].name) for t in mesh.loop_triangles]
        (dest/(n+'_face.json')).write_text(json.dumps(dict(v=[list(face.matrix_world@q.co) for q in mesh.vertices],tri=tri)))
    sys.path.insert(0,str(Path(__file__).parent))
    if n=='Al':
        from tailor_staff_shell import tailor
        tailor(arm)
    if n=='Chuck':
        from chuck_swept_crop import fit_cap
        fit_cap()
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:warp(o,n)
    if n=='Chuck' and '--' in sys.argv:
        from chuck_swept_crop import sample
        sample(arm,dest)
        body=bpy.data.objects['Body'];mesh=body.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active.data
        tri=[(list(t.vertices),[list(uv[i].uv) for i in t.loops],mesh.materials[t.material_index].name) for t in mesh.loop_triangles]
        (dest/'Chuck_body.json').write_text(json.dumps(dict(v=[list(body.matrix_world@q.co) for q in mesh.vertices],tri=tri)))
    if n=='Al':fit_lenses(arm)
    if n=='Chuck':
        # The field shell stands higher at the shoulders than it does in front.
        # Fold a short collar from its neckline so it clears both the coat and neck.
        for obj in list(bpy.context.scene.objects):
            if obj.name.startswith(('Split storm collar','Collar binding','Collar signal')):
                bpy.data.objects.remove(obj,do_unlink=True)
        angles=np.linspace(.16,2*math.pi-.16,81)
        profile=[(.135,.119,.089,0.),(.140,.122,.091,.24),
                 (.125,.104,.080,.92),(.124,.103,.079,1.0),
                 (.121,.100,.076,.96),(.130,.116,.084,.10)]
        verts=[];faces=[];uvs=[]
        for rx,front,back,v in profile:
            for a in angles:
                c=math.cos(a);y=-(front if c>0 else back)*c
                base=1.447-.025*max(c,0)**1.6+.004*max(-c,0)
                verts.append((rx*math.sin(a),y,base+v*(.026+.002*c)))
        for j in range(len(profile)):
            for i in range(len(angles)-1):
                a=j*len(angles)+i;b=((j+1)%len(profile))*len(angles)+i
                faces.append((a,a+1,b+1,b));uvs.append([(i/80,j/6),((i+1)/80,j/6),((i+1)/80,(j+1)/6),(i/80,(j+1)/6)])
        for i in [0,80]:
            cap=tuple(j*81+i for j in range(len(profile)))
            faces.append(cap if i==0 else cap[::-1]);uvs.append([(.50,.50)]*len(cap))
        cloth=bpy.data.meshes.new('Rolled collar facing');cloth.from_pydata(verts,[],faces)
        for mat in ['Chuck_Lapel','Chuck_Binding']:cloth.materials.append(bpy.data.materials[mat])
        uv=cloth.uv_layers.new(name='Surface')
        for poly,coordinates in zip(cloth.polygons,uvs):
            poly.use_smooth=True;poly.material_index=int(160<=poly.index<320)
            for li,co in zip(poly.loop_indices,coordinates):uv.data[li].uv=co
        collar=bpy.data.objects.new('Short folded field collar',cloth);bpy.context.collection.objects.link(collar)
        # Mesh vertices were authored in world space. Keep them there when attaching.
        collar.parent=arm;collar.matrix_parent_inverse=arm.matrix_world.inverted()
        collar.vertex_groups.new(name='J_Bip_C_UpperChest').add(list(range(len(verts))),1.,'REPLACE')
        collar.modifiers.new('Collar seam to jacket','ARMATURE').object=arm

    face=bpy.data.objects['Face']
    for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
        layers=o.data.uv_layers;a=next((l for l in layers if l.active_render),None) or layers.active
        for l in list(layers):
            if l!=a:layers.remove(l)
        a.name='Surface'
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type=='MESH':o.hide_set(False);o.select_set(True)
    bpy.context.view_layer.objects.active=face;bpy.ops.object.join()
    face.name=face.data.name=n
    arm.hide_set(False);arm.select_set(True)
    bpy.ops.export_scene.fbx(filepath=str(out/('SK_'+n+'_Handoff.fbx')),use_selection=True,object_types={'MESH','ARMATURE'},bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',axis_forward='-Y',axis_up='Z',path_mode='STRIP')
    print('EXPORTED',n,len(face.data.shape_keys.key_blocks))
