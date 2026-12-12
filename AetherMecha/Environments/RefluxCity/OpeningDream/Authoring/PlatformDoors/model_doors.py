"""Refit the existing Kiln Gate consist with recessed double-leaf vestibules."""
from pathlib import Path
import math
import bpy
import bmesh
from mathutils import Vector
from math import sin, cos, pi

root = Path(__file__).resolve().parents[2]
shared = root.parent / 'DreamsTunnel/Authoring/tunnel.py'
exec(compile(shared.read_text().split('def arch(')[0],str(shared),'exec'))
out = root/'Source/PlatformDoors'
out.mkdir(exist_ok=True)
cars = (-11.,0.,11.)
bpy.ops.import_scene.fbx(filepath=str(root/'Source/SM_Fleet_Local.fbx'))
car = next(o for o in bpy.context.scene.objects if o.type=='MESH')
# Remove the old doors, their short headers and the decorative window sheets in
# the far vestibule. Everything outside the three existing door bays is retained.
mesh=car.data
bm=bmesh.new()
bm.from_mesh(mesh)
discard=[]
for face in bm.faces:
    pts=[car.matrix_world@v.co for v in face.verts]
    x=sum(v.x for v in pts)/len(pts)
    mid=min(cars,key=lambda k:abs(x-k))
    X=[v.x-mid for v in pts];Y=[-v.y for v in pts];Z=[v.z for v in pts]
    xmin,xmax=min(X),max(X);ymin,ymax=min(Y),max(Y);zmin,zmax=min(Z),max(Z)
    mat=mesh.materials[face.material_index].name
    in_bay=xmin>=-.845 and xmax<=.845
    side=max(abs(ymin),abs(ymax))>1.229 and min(abs(ymin),abs(ymax))>1.225
    shell=in_bay and side and zmin>1.013 and zmax<2.895
    far_plate=in_bay and ymin>1.40 and zmin>.988 and zmax<2.635
    old_post=((.869<xmin and xmax<.951) or (-.951<xmin and xmax<-.869)) and side and mat=='Brass' and zmin>1.006 and zmax<2.675 
    far_window=ymin>1.43 and xmin<.84 and xmax>-.84 and zmin>1.48 and zmax<2.48
    far_lining=ymin>.82 and ymax<1.02 and xmin>-1.09 and xmax<1.09 and zmin>1.45 and zmax<2.62
    if shell or far_plate or far_window or far_lining or old_post:
        discard.append(face)
assert len(discard)>100
bmesh.ops.delete(bm,geom=discard,context='FACES')
bm.to_mesh(mesh);bm.free();mesh.update()
car.name='SM_KilnVestibuleCar'
mesh.name=car.name
bpy.ops.object.select_all(action='DESELECT')
car.select_set(True);bpy.context.view_layer.objects.active=car
bpy.ops.export_scene.fbx(filepath=str(out/(car.name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,mesh_smooth_type='FACE')
bpy.data.objects.remove(car,do_unlink=True)

def rounded(w,low,high,r):
    pts=[]
    for x,z,start in [(w/2-r,high-r,0),(-w/2+r,high-r,90),(-w/2+r,low+r,180),(w/2-r,low+r,270)]:
        for i in range(7):
            a=math.radians(start+90*i/6);pts.append((x+r*cos(a),z+r*sin(a)))
    return pts

def leaf(x,y,side,hand):
    def ring(w,low,high,r,depth):
        return [(x+i,y+side*depth,k) for i,k in rounded(w,low,high,r)]
    def skin(loop1,loop2,mat):
        for j in range(len(loop1)):
            k=(j+1)%len(loop1)
            a=[loop1[j],loop1[k],loop2[k],loop2[j]]
            g.face(a if side<0 else a[::-1],mat)
    outer=ring(.830,1.035,2.841,.024,.028)
    aperture=ring(.666,1.39,2.709,.081,.028)
    rear=ring(.830,1.035,2.841,.024,-.025)
    rear_aperture=ring(.666,1.39,2.709,.081,-.025)
    skin(outer,aperture,'TrainNickel')
    skin(rear_aperture,rear,'TrainNickel')
    skin(rear,outer,'TrainLivery')
    skin(aperture,rear_aperture,'RailSkirt')
    outer_bead=ring(.682,1.382,2.717,.085,.030)
    inset=ring(.629,1.409,2.683,.070,.037)
    skin(outer_bead,inset,'RailSkirt')
    inside=ring(.624,1.411,2.681,.069,.007)
    skin(inset,inside,'RailSkirt')
    pane=ring(.638,1.404,2.688,.073,.005)
    g.face(pane if side<0 else pane[::-1],'DoorGlass')
    # Exterior kick plate, stainless sill and narrow safety marking on the glass.
    box((x,y+side*.036,1.177),(.763,.014,.208),'TrainLivery')
    for level in (1.098,1.123):
        box((x,y+side*.046,level),(.706,.012,.010),'TrainNickel')
    for k in range(5):
        box((x+(k-2)*.094,y+side*.009,1.985),(.066,.002,.010),'DoorMark')
    for dx in (-.332,.332):
        for z in (1.109,1.247):
            tube((x+dx,y+side*.043,z),(x+dx,y+side*.050,z),.009,'TrainNickel',12)
    # Flexible meeting seal is on the closing edge of each leaf.
    box((x-hand*.407,y,1.935),(.015,.066,1.77),'RailSkirt')

for hand,label in [(-1,'Left'),(1,'Right')]:
    g=Batch()
    for mid in cars: leaf(mid,0,-1,hand)
    g.save('SM_KilnDoor'+label)

g=Batch()
for mid in cars:
    for side in (-1,1):
        for sign in (-1,1):
            box((mid+sign*.861,side*1.319,1.94),(.058,.185,1.820),'TrainNickel')
            box((mid+sign*.843,side*1.408,1.94),(.020,.028,1.800),'RailSkirt')
        box((mid,side*1.303,2.856),(1.747,.192,.084),'TrainNickel')
        box((mid,side*1.348,2.901),(1.785,.113,.038),'TrainLivery')
        box((mid,side*1.380,1.035),(1.735,.222,.029),'TrainNickel')
        for lane in (-.055,.018,.080):
            box((mid,side*(1.38+lane),1.051),(1.70,.012,.005),'RailSkirt')
        if side>0:
            for hand in (-1,1):leaf(mid+hand*.417,1.247,1,hand)
g.save('SM_KilnDoorCasings')
print('VESTIBULE ASSETS READY')
