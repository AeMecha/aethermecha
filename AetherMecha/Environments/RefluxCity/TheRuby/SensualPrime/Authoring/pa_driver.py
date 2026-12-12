"""The macro insert resolves from a polished dust cap into a ribbed house PA woofer."""
import bpy
import math
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
mats = [bpy.data.materials.new(k) for k in ('Powder','Grille','Rubber','Hardware','Bronze','Inset')]
verts, faces, slots = [],[],[]

def rings(section, material, cx=0., cy=0., segments=128, angle=0):
    start = len(verts)
    for r,h in section:
        for j in range(segments):
            t = 2*math.pi*j/segments+angle
            verts.append(((cx+r*math.cos(t))*.01,(cy+r*math.sin(t))*.01,h*.01))
    for i in range(len(section)-1):
        for j in range(segments):
            a = start+segments*i+j
            b = start+segments*i+(j+1)%segments
            faces.append((a,a+segments,b+segments,b))
            slots.append(material)

rings([(.01,5.7),(1,5.68),(3,5.42),(4.6,4.98),(6,4.32),(7,3.68),(8.4,2.2),(8.7,2.05)],3)
rings([(8.55,2.05),(8.7,2.25),(9.15,2.35),(9.55,2.07)],2)
cone=[(9.45,2.02)]
for j in range(1,129):
    r=9.45+(25.8-9.45)*j/128.
    rib=.34*(.5+.5*math.cos(2*math.pi*(r-10.)/2.15))**3
    cone.append((r,2.02+(r-9.45)*.28+rib))
rings(cone,1)
rings([(25.6,6.56),(26.3,7.08),(27.,7.94),(27.8,8.35),(28.5,8.40),(29.3,7.96),(30.,7.1),(30.6,6.32),(31.6,6.22)],2)
rings([(31.,6.12),(31.6,6.39),(32.0,6.19),(34.2,6.19),(34.65,5.92),(34.95,5.6)],0)
for k in range(8):
    t=(k+.5)*math.pi/4.
    x,y=33.15*math.cos(t),33.15*math.sin(t)
    rings([(.04,6.31),(.37,6.31),(.44,6.53),(.69,6.53),(.83,6.31)],4,x,y,6,t)
mesh=bpy.data.meshes.new('Pressed cone and rubber surround')
mesh.from_pydata(verts,[],faces)
mesh.update()
for m in mats:mesh.materials.append(m)
for p,s in zip(mesh.polygons,slots):
    p.material_index=s
    p.use_smooth=s!=4
obj=bpy.data.objects.new('SM_HousePADriver',mesh)
bpy.context.collection.objects.link(obj)
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
path=Path(__file__).resolve().parents[1]/'Source/HouseMotion/SM_HousePADriver.fbx'
bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Y',axis_up='Z',mesh_smooth_type='FACE')
