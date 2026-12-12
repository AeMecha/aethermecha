"""Build Jay's Ruby shift jacket, on his original face, body and armature."""
from pathlib import Path
import sys,math
import bpy,bmesh,numpy as np
from mathutils import Vector
SOURCES=Path(__file__).resolve().parents[1]/'Source/HandoffCast'
BASE=Path('/mnt/MECHA/AetherMecha/Characters/Jay/ReferenceEdition')
bpy.ops.wm.open_mainfile(filepath=str(BASE/'Jay_Reference.blend'))
sys.path.insert(0,str(BASE/'Scripts'))
import atelier as sewing
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
sewing.ARM=arm
pieces=('zipper tape','gunmetal zip chain','jacket felled seam','notched lapel','lapel snap',
        'gathered sleeve','rolled cuff','chest patch','pocket flap','flap stitching','pocket snap',
        'waist pocket','shoulder attachment','sleeve compression','articulated shoulder plate',
        'rolled plate edge','shoulder rivet')
for o in list(bpy.context.scene.objects):
    if (o.name.startswith(('Jacket •','Hood •')) or any(n in o.name for n in pieces)
            or any(slot.name=='JayRef_Scarf' for slot in o.material_slots) or o.name=='Plain work shirt'):
        bpy.data.objects.remove(o,do_unlink=True)
assert not any('shoulder plate' in o.name for o in bpy.context.scene.objects)
sys.path.insert(0,str(Path(__file__).parent))
from flight_shell_finish import FINISHES
for name,(color,roughness,metallic) in FINISHES.items():
    mat=bpy.data.materials.new('JayFlight_'+name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*color,1)
    shader.inputs['Roughness'].default_value=roughness
    shader.inputs['Metallic'].default_value=metallic
    if name in ('FlightNylon','Tangerine'):
        shader.inputs['Coat Weight'].default_value=.22
        shader.inputs['Coat Roughness'].default_value=.34
    if name=='EmberLED':
        shader.inputs['Emission Color'].default_value=(1,.125,.008,1)
        shader.inputs['Emission Strength'].default_value=2.85
    if name=='RibKnit':
        rib_image=bpy.data.images.new('JayFlight_Rib_N',width=256,height=256,alpha=False)
        rib_image.colorspace_settings.name='Non-Color'
        y,x=np.mgrid[:256,:256];phase=(x+.32*np.sin(2*math.pi*y/32))*2*math.pi/16
        slope=.16*np.sin(phase)+.028*np.sin(2*phase)
        norm=1/np.sqrt(1+slope*slope)
        values=np.stack((.5+.5*slope*norm,np.full_like(norm,.5),.5+.5*norm,np.ones_like(norm)),-1)
        rib_image.pixels.foreach_set(values.astype('float32').ravel())
        rib_image.filepath_raw=str(SOURCES/'JayFlight_Rib_N.png');rib_image.file_format='PNG';rib_image.save();rib_image.pack()
        tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=rib_image
        normal=mat.node_tree.nodes.new('ShaderNodeNormalMap')
        mat.node_tree.links.new(tex.outputs['Color'],normal.inputs['Color'])
        mat.node_tree.links.new(normal.outputs['Normal'],shader.inputs['Normal'])
    if name in ('Graphite','RibKnit','BondedSeam'):shader.inputs['Specular IOR Level'].default_value=.26
    sewing.MATERIALS[name]=mat
def smooth(a,b,x):
    f=min(1.,max(0.,(x-a)/(b-a)));return f*f*(3-2*f)
def weights(p):
    x,y,z=p;r=abs(x);rib=sewing.torso(p);rib=rib if isinstance(rib,dict) else {rib:1.}
    limb=sewing.arm_weights(p)
    # The sleeve and its armhole share the same continuous shoulder weights.
    ax=smooth(.095,.238,r)*smooth(1.26,1.384,z+.55*max(0,r-.14))
    ax=max(ax,smooth(.218,.29,r))
    w={n:v*(1-ax) for n,v in rib.items()}
    for n,v in limb.items():w[n]=w.get(n,0)+ax*v
    return w
# Rib waistband, lightly bloused lower body, fitted upper chest and a folded collar.
levels=np.array([
 (.997,.147,.111,-.012),(1.000,.151,.114,-.012),(1.027,.153,.115,-.012),
 (1.034,.158,.120,-.012),(1.052,.166,.126,-.013),(1.101,.163,.125,-.014),
 (1.17,.157,.125,-.015),(1.23,.163,.128,-.016),(1.28,.176,.126,-.014),
 (1.318,.183,.119,-.012),(1.347,.191,.110,-.009),(1.381,.191,.102,-.006),
 (1.411,.181,.094,-.004),(1.437,.158,.081,-.003),(1.453,.126,.074,-.003),
 (1.460,.097,.070,-.002),(1.464,.091,.067,-.002),(1.476,.085,.061,-.002),
 (1.485,.077,.055,-.002),(1.486,.074,.052,-.002),(1.481,.066,.045,-.002),
 (1.476,.060,.040,-.002),(1.471,.044,.029,-.002)])
def surface(th,z,extra=0,profile=None):
    rx,ry,cy=(profile if profile is not None else [np.interp(z,levels[:20,0],levels[:20,i]) for i in (1,2,3)])
    # The front collar rolls down on either side of the centre zip. The back
    # stays high enough to wrap the nape as Jay leans over the tablet.
    dc=.015*(max(0.,math.cos(th))**8)*smooth(1.453,1.476,z)
    ease=.0013*math.sin(6*th+.4)*math.exp(-((z-1.065)/.038)**2)
    # Carry the chest yoke in one shallow sweep across the front into the sleeves.
    sweep=(.025*max(0.,math.cos(th))**2+.014*max(0.,-math.cos(th))**2)*math.exp(-((z-1.411)/.046)**2)
    return Vector(((rx+ease+extra)*math.sin(th),cy-(ry+ease+extra)*math.cos(th),z-dc-sweep))
slots=['FlightNylon','Graphite','RibKnit','Tangerine']
verts=[];faces=[];uvs=[];mats=[]
def vert(p):verts.append(tuple(p));return len(verts)-1
def face(ids,coords,material):
    faces.append(ids);uvs.append(coords);mats.append(material)
N=80
rings=[[vert(surface(2*math.pi*i/N,z,profile=(rx,ry,cy))) for i in range(N)] for z,rx,ry,cy in levels]
cuts=[(12,28),(52,68)]
for k,(lo,hi) in enumerate(zip(rings,rings[1:])):
    for i in range(N):
        if 9<=k<14 and any(a<=i<b for a,b in cuts):continue
        j=(i+1)%N
        cloth='FlightNylon'
        if k<3 or k>=16:cloth='RibKnit'
        elif k>=8 and (7<=i<32 or 48<=i<73):
            cloth='Tangerine' if k>=11 or (k>=9 and (9<=i<31 or 50<=i<71)) else 'Graphite'
        elif k>=12:cloth='Graphite'
        v0=(levels[k,0]-.976)/.25;v1=(levels[k+1,0]-.976)/.25
        face([lo[i],lo[j],hi[j],hi[i]],[(4*i/N,v0),(4*(i+1)/N,v0),(4*(i+1)/N,v1),(4*i/N,v1)],cloth)
for s,(i0,i1) in zip([1,-1],cuts):
    hole=(rings[9][i0:i1+1]+[rings[k][i1] for k in range(10,15)]+rings[14][i0:i1][::-1]
          +[rings[k][i0] for k in range(13,9,-1)])
    angles=np.unwrap([math.atan2((verts[i][2]-1.386)/.068,-(verts[i][1]+.012)/.090) for i in hole])
    # Remain ordered around the limb. Equalized spacing distributes the elbow folds.
    direction=1 if angles[-1]>angles[0] else -1
    th=angles[0]+direction*np.arange(len(hole))*2*math.pi/len(hole)
    old=hole;old_x=.165
    for row,(x,ry,rz) in enumerate([(.207,.083,.065),(.236,.073,.058),(.267,.069,.055),(.300,.065,.051),
                (.326,.064,.051),(.345,.064,.052),(.357,.062,.047),(.373,.066,.052),(.388,.058,.045),
                (.402,.064,.050),(.419,.057,.044),(.445,.057,.044),(.472,.053,.043),
                (.497,.053,.044),(.515,.049,.042),(.523,.045,.038),(.540,.044,.037),(.545,.043,.036),(.545,.040,.032)]):
        ring=[]
        for i,t in enumerate(th):
            bend=math.exp(-((x-.38)/.068)**2)
            ripple=bend*(.0013*math.sin(3*t+row*.79)+.0008*math.cos(5*t-row*.43))
            p=np.array([s*(x+.0055*bend*math.sin(t*2+.61*row)),-.008-(ry+ripple)*math.cos(t),
                        1.397+(rz+ripple)*math.sin(t)])
            if row==0:
                origin=np.array(verts[hole[i]])
                p=.40*origin+.60*p;p[2]+=.004*max(0,math.sin(t))
            ring.append(vert(p))
        for i in range(len(ring)):
            j=(i+1)%len(ring)
            ids=[old[i],old[j],ring[j],ring[i]]
            tex=[(i/len(ring)*1.6,old_x*4),( (i+1)/len(ring)*1.6,old_x*4),
                 ((i+1)/len(ring)*1.6,x*4),(i/len(ring)*1.6,x*4)]
            face(ids,tex,'RibKnit' if row>=15 else ('FlightNylon' if row<=2 and math.sin(th[i])>.70 else 'Tangerine'))
        old=ring;old_x=x
mesh=bpy.data.meshes.new('Fitted flight shell');mesh.from_pydata(verts,[],faces)
shell=bpy.data.objects.new('Ruby flight bomber • welded raglan shell',mesh);bpy.context.collection.objects.link(shell)
for m in slots:mesh.materials.append(sewing.MATERIALS[m])
uv=mesh.uv_layers.new(name='Surface')
for p,m,coords in zip(mesh.polygons,mats,uvs):
    p.material_index=slots.index(m);p.use_smooth=True
    for i,xy in zip(p.loop_indices,coords):uv.data[i].uv=xy
bm=bmesh.new();bm.from_mesh(mesh)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
for _ in range(7):
    shifts={}
    for v in bm.verts:
        x,y,z=v.co;f=smooth(.10,.15,abs(x))*(1-smooth(.223,.27,abs(x)))*smooth(1.295,1.34,z)*(1-smooth(1.456,1.474,z))
        if f:
            neigh=[e.other_vert(v).co for e in v.link_edges];avg=sum(neigh,Vector())/len(neigh)
            shifts[v]=v.co.lerp(avg,.48*f)
    for v,p in shifts.items():v.co=p
bm.to_mesh(mesh);bm.free()
for v in mesh.vertices:
    for bone,amt in weights(v.co).items():
        if amt>1.e-6:(shell.vertex_groups.get(bone) or shell.vertex_groups.new(name=bone)).add([v.index],amt,'REPLACE')
shell.parent=arm
bpy.context.view_layer.objects.active=shell
sub=shell.modifiers.new('Relax cut fabric','SUBSURF');sub.levels=2
bpy.ops.object.modifier_apply(modifier=sub.name)
shell.modifiers.new('Workwear rig','ARMATURE').object=arm

# Place the bonded detail on the final subdivided surface.
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromPolygons([v.co.copy() for v in shell.data.vertices],[list(p.vertices) for p in shell.data.polygons])
def fitted(th,z,d):
    nominal=surface(th,z);ray=Vector((math.sin(th),-math.cos(th),0))
    hit,n,_,_=tree.ray_cast(nominal+ray*.15,-ray,.245)
    return (hit+n*d if hit is not None else nominal+ray*d)
def trim(name,fn,radius,mat,count=38):
    return sewing.tube(name,[fn(i/(count-1)) for i in range(count)],radius,mat,weights,n=6)
def zip_point(t,dy=0,d=.002):
    z=1.010+.454*t
    return fitted(dy,z,d)
# A narrow centre storm zip and low-pocket welts keep the front uncluttered.
trim('Centre storm zip • bonded tape',lambda t:zip_point(t),.0032,'BondedSeam',72)
trim('Centre zip • satin coil',lambda t:zip_point(.942*t,0,.0041),.00125,'Titanium',72)
for sign in (-1,1):
    trim('Slant pocket • single jet',lambda t,s=sign:fitted(s*(.59+.44*t),1.061+.090*t,.0021),.0027,'BondedSeam',34)
    trim('Slant pocket • blind coil',lambda t,s=sign:fitted(s*(.59+.44*t),1.062+.089*t,.0037),.001,'Titanium',34)
trim('Back yoke • swept flight seam',lambda t:fitted(1.99+2.30*t,1.397-.031*math.sin(math.pi*t)**2,.0016),.0020,'BondedSeam',60)
# A slim sleeve zip is set directly into the outward-facing left bicep.
# Raycast the subdivided shell so the hardware follows its local curve.
def sleeve_point(t,d):
    x=.240+.069*t
    direction=Vector((0,-.83,.55)).normalized()
    centre=Vector((x,-.008,1.397))
    hit,n,index,dist=tree.ray_cast(centre+direction*.16,-direction,.21)
    assert hit is not None
    return hit+d*n
trim('Sleeve flight pocket • inset tape',lambda t:sleeve_point(t,.0016),.0032,'BondedSeam',32)
trim('Sleeve flight pocket • smoked coil',lambda t:sleeve_point(t,.0039),.0014,'Titanium',32)
trim('Sleeve zip • amber stop',lambda t:sleeve_point(.77+.18*t,.0053),.0016,'Amber',9)
# Chamfered graphite sliders with one small amber enamel inset.
p=zip_point(.94,0,.0055)
def slider(name,offset,scale,material):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0))
    ob=bpy.context.object;ob.name=name
    for v in ob.data.vertices:
        v.co=Vector((v.co.x*scale[0],v.co.y*scale[1],v.co.z*scale[2]))+p+Vector(offset)
    ob.data.materials.append(sewing.MATERIALS[material])
    bevel=ob.modifiers.new('Rounded edges','BEVEL');bevel.width=.001;bevel.segments=3
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    for v in ob.data.vertices:
        for bone,amount in weights(v.co).items():
            if amount>1e-6:(ob.vertex_groups.get(bone) or ob.vertex_groups.new(name=bone)).add([v.index],amount,'REPLACE')
    ob.parent=arm;ob.modifiers.new('Zip binding','ARMATURE').object=arm
    if not ob.data.uv_layers:ob.data.uv_layers.new(name='Surface')
slider('Centre zip • dark machined pull',(0,-.002,-.004),(.009,.004,.020),'Titanium')
slider('Centre zip • flush amber inset',(0,-.0043,-.009),(.004,.0013,.0065),'Amber')
# Stand collar on its own folded pattern. Open ends give the jaw room to turn.
collar=[]
for lift,rim in [(0,0),(.12,.001),(.88,.001),(1,0),(1,-.003),(.84,-.004),(.1,-.006)]:
    course=[]
    for i in range(65):
        t=i/64;th=.86+(2*math.pi-1.72)*t
        tip=smooth(0,.09,min(t,1-t))
        course.append(Vector(((.094+.004*lift+rim)*math.sin(th),-.002-(.072+.004*lift+rim)*math.cos(th),
                         1.451+lift*(.028+.021*tip-.007*math.cos(th)))))
    collar.append(course)
sewing.surface('Split flight collar • obsidian laminate',collar,'Tangerine',weights)
sewing.tube('Collar • luminous rolled edge',collar[3],.00155,'EmberLED',weights,n=8)
trim('Rear shoulder • inset light pipe',lambda t:fitted(2.03+2.22*t,1.397-.031*math.sin(math.pi*t)**2,.0040),.00135,'EmberLED',72)
for side in (-1,1):
    trim('Front panel • amber light pipe',lambda t,s=side:fitted(s*(.60+.42*(1-smooth(0,.56,t))),1.260+.181*t,.0050),.00195,'EmberLED',72)
    for gap,finish,width in ((0,'BondedSeam',.0029),(.046,'Graphite',.0014)):
        trim('Shoulder channel',lambda t,s=side,g=gap:fitted(s*(.60+.42*(1-smooth(0,.56,t))+g),1.260+.181*t,.0024),width,finish,55)
# Convert the four-letter word to fitted geometry. Each point samples the actual
# panel, so neither overlays nor texture mipmaps can make the marking flicker.
font=bpy.data.curves.new('RUBY transfer','FONT');font.body='RUBY';font.size=1
font.font=bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
label=bpy.data.objects.new('RUBY • chest transfer',font);bpy.context.collection.objects.link(label)
bpy.ops.object.select_all(action='DESELECT');label.select_set(True);bpy.context.view_layer.objects.active=label
bpy.ops.object.convert(target='MESH');label=bpy.context.object
vs=label.data.vertices
xmin=min(v.co.x for v in vs);xmax=max(v.co.x for v in vs);ymin=min(v.co.y for v in vs);ymax=max(v.co.y for v in vs)
for v in vs:
    t=(v.co.x-xmin)/(xmax-xmin);across=(v.co.y-ymin)/(ymax-ymin)
    v.co=fitted(.24+.193*across,1.400-.115*t,.0017)
    for n,amt in weights(v.co).items():
        if amt>1e-6:(label.vertex_groups.get(n) or label.vertex_groups.new(name=n)).add([v.index],amt,'REPLACE')
bm=bmesh.new();bm.from_mesh(label.data)
for poly in bm.faces:
    poly.normal_update()
    if poly.normal.y>0:poly.normal_flip()
bm.to_mesh(label.data);bm.free()
label.parent=arm;label.modifiers.new('Printed on panel','ARMATURE').object=arm
label.data.materials.append(sewing.MATERIALS['Letter'])
if not label.data.uv_layers:label.data.uv_layers.new(name='Surface')
# Keep editable pattern pieces in Blender and export a separate single-mesh UE actor.
for o in [o for o in bpy.context.scene.objects if o.type=='MESH']:
    layers=o.data.uv_layers;u=next((l for l in layers if l.active_render),None) or layers.active
    assert u,o.name
    for l in list(layers):
        if l!=u:layers.remove(l)
    u.name='Surface';u.active_render=True
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCES/'Jay_Ruby_Flight_Bomber.blend'),compress=True)
face=bpy.data.objects['Face'];bpy.ops.object.select_all(action='DESELECT')
for o in bpy.context.scene.objects:
    if o.type=='MESH':o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=face;bpy.ops.object.join()
face.name=face.data.name='JayReference';arm.hide_set(False);arm.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(SOURCES/'SK_Jay_FlightBomber.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},
                         bake_anim=False,add_leaf_bones=False,use_mesh_modifiers=False,mesh_smooth_type='FACE',
                         axis_forward='-Y',axis_up='Z',path_mode='STRIP')
print('Flight bomber',len(face.data.shape_keys.key_blocks),'facial shapes')

