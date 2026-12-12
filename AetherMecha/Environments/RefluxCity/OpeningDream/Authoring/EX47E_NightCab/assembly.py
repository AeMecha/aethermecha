"""Refit the fixed EX-47E tub with an absorptive liner and recessed orange guide lights."""
import ast, bpy, bmesh, math, sys
from pathlib import Path
from math import pi, tau, sin, cos
from mathutils import Vector as V
from mathutils.kdtree import KDTree

here=Path(__file__).resolve().parent
base=here.parents[1]
out=base/'Source/EX47E_NightCab'
scene=bpy.context.scene
cab=bpy.data.objects['Carriage']
industrial=here.parent/'EX47E_Industrial'
sys.path.insert(0,str(here.parent))
from walker_hatch import PIVOT
def load_functions(path, names):
    defs=[entry for entry in ast.parse(path.read_text()).body if getattr(entry,'name',None) in names]
    assert len(defs)==len(names)
    exec(compile(ast.Module(body=defs,type_ignores=[]),str(path),'exec'),globals())
load_functions(base.parent/'DreamsTunnel/Authoring/tunnel.py',{'Batch','tube'})
load_functions(industrial/'model.py',{'rail','smooth_path','sweep'})
load_functions(industrial/'machinery.py',{'enclosure','aft','pane','perimeter'})
load_functions(here.parent/'EX47E_TiltServos/assembly.py',{'add_batch'})
load_functions(here.parent/'EX47E_Survey/assembly.py',{'export'})
def material(name,rgb,rough,glow):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    sh=m.node_tree.nodes.get('Principled BSDF');sh.inputs['Base Color'].default_value=(*rgb,1)
    sh.inputs['Roughness'].default_value=rough;sh.inputs['Emission Color'].default_value=(*rgb,1)
    sh.inputs['Emission Strength'].default_value=glow
    cab.data.materials.append(m);return len(cab.data.materials)-1
lining=material('CabAbsorber',(.012,.014,.017),.90,0.)
main=material('CabGuide',(1.,.108,.004),.33,3.1)
satin=material('CabSatin',(.046,.051,.059),.53,0.)
cab.data.materials[satin].node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=.64
night=material('CabGuideDim',(1.,.125,.006),.39,.92)

# Recover the inboard shell from the same tooling profile that produced the cab.
DESIGN=4
g=Batch()
sections=[]
class EndOfShell(Exception):pass
def band(a,b,mat,reverse=False):
    if reverse:
        if not sections:sections.append(list(a))
        sections.append(list(b))
    elif sections:raise EndOfShell()
try:enclosure()
except EndOfShell:pass
assert len(sections)==4
def mesh_space(p):return V((p.x,-p.y,p.z))
verts=[mesh_space(p) for loop in sections for p in loop]
verts.append(mesh_space(sum(sections[-1],V())/len(sections[-1])))
kd=KDTree(len(verts))
for i,p in enumerate(verts):kd.insert(p,i)
kd.balance()
inner_ids={v.index for v in cab.data.vertices if kd.find(v.co)[2]<.00010}
count=0;oldglow=0
for p in cab.data.polygons:
    slot=cab.data.materials[p.material_index].name
    if slot=='Graphite' and all(i in inner_ids for i in p.vertices):
        p.material_index=lining;count+=1
    if slot=='Amber':
        x,y,z=p.center; y=-y
        if abs(x)<.545 and -.194<y<.025 and .16<z<1.588:
            p.material_index=night;oldglow+=1
assert count>250 and oldglow>150,(count,oldglow)

# Standoffs terminate on actual rear equipment or the tub behind each lamp.
# The bent returns are narrow enough to frame the shoulders from the frontal camera.
g=Batch()
for side in (-1,1):
    def rail_run(path,glow,radius):
        xyz=[V((side*x,y,z)) for x,y,z in path]
        mounts=[p+V((0,.010,0)) for p in xyz]
        rail(mounts,radius+.006,'Graphite')
        rail(xyz,radius,glow)
        for i in (0,len(path)-1):
            p=mounts[i];h=cab.ray_cast(mesh_space(p+V((0,.003,0))),V((0,-1,0)),distance=.67)
            assert h[0],(side,p)
            tip=V((h[1].x,-h[1].y,h[1].z))
            if tip.y>p.y:tube(p,tip,.009,'Graphite',12)
    # Shoulder-height guides have separate upper returns and lower service lengths.
    rail_run([(.262,.115,1.352),(.323,.115,1.352),(.355,.115,1.341),(.416,.115,1.269),(.424,.115,1.242),(.424,.115,1.147)],'CabGuide',.0050)
    rail_run([(.424,.115,1.110),(.424,.115,.842),(.419,.115,.821),(.389,.115,.782)],'CabGuide',.0044)
    rail_run([(.409,.115,.695),(.409,.115,.572),(.399,.115,.548),(.358,.115,.517)],'CabGuideDim',.0040)
    # A low-level guide follows the floor sill outboard of the boot and pedal travel.
    rail_run([(.337,-.411,.032),(.352,-.373,.032),(.365,-.29,.032),(.365,-.200,.032)],'CabGuideDim',.0040)
add_batch(cab,'Cabin LED channels')
exec(compile((here/'panel_housings.py').read_text(),str(here/'panel_housings.py'),'exec'))
cab.data.update()
export(cab,'Carriage')
exec(compile((here/'dress_assembly.py').read_text(),str(here/'dress_assembly.py'),'exec'))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'EX47E_NightCab.blend'),compress=True)
print('CAB REFIT READY',count,'liner faces',oldglow,'existing lens faces')
