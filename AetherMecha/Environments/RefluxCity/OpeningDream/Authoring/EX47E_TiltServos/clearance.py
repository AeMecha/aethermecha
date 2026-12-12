"""Check lamp articulation, console clearance and the actual helmet geometry through the entire shot."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree as Tree
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent/'EX47E_ShoulderMounts'))
from mount import *
O=bpy.data.objects;scene=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();cab=O['Carriage']
def bl(p):return V((p[0],-p[1],p[2]))
def geo(o,exclude=()):
    m=o.evaluated_get(dg).data
    return [v.co.copy() for v in m.vertices],[list(f.vertices) for f in m.polygons if m.materials[f.material_index].name not in exclude]
def mesh(vs,fs,xf=None):return Tree.FromPolygons([xf@v for v in vs] if xf is not None else vs,fs)
def frame(f):scene.frame_set(f);bpy.context.view_layer.update()
def rel(o):return cab.matrix_world.inverted()@o.matrix_world
frame(820);shell=mesh(*geo(cab));monitor=mesh(*geo(O['Monitor']),rel(O['Monitor']))
geo_door=geo(O['Canopy'],('Windshield','GlassInner'));door=mesh(*geo_door,rel(O['Canopy']))
# True compound swing of the yoke and drum, including independent pan/tilt stops.

def at(v,az,elev=0):
    return Matrix.Translation(v)@Matrix.Rotation(-math.radians(az),4,'Z')@Matrix.Rotation(math.radians(elev),4,'X')
bad=[];ray_hits=[];tests=0
for side in ('Port','Starboard'):
    lamp=geo(O['Lamp'+side]);yoke=geo(O['Gimbal'+side]);centre=bl(pivot(side))
    duct=mesh(*geo(O['Exhaust duct '+side]),rel(O['Exhaust duct '+side]))
    for az in range(-35,36,5):
        yt=mesh(*yoke,at(centre,az))
        if yt.overlap(shell) or yt.overlap(duct):bad.append((side,az,'yoke'))
        for elev in range(-50,21,5):
            xf=at(centre,az,elev);housing=mesh(*lamp,xf);tests+=1
            if az==0 and housing.overlap(yt):bad.append((side,elev,'shaft/fork',len(housing.overlap(yt))))
            if housing.overlap(shell) or housing.overlap(duct):bad.append((side,az,elev,'housing'))
            pos=xf@V((0,.135,0));axis=xf.to_3x3()@V((0,1,0))
            if shell.ray_cast(pos,axis,1.25)[0] is not None:ray_hits.append((side,az,elev))
m=cab.evaluated_get(dg).data;group=cab.vertex_groups['Overhead console'].index
ids={v.index for v in m.vertices if any(g.group==group and g.weight>.45 for g in v.groups)}
polys=[list(p.vertices) for p in m.polygons if all(i in ids for i in p.vertices)]
assert len(polys)>400
console=mesh([v.co for v in m.vertices],polys)
parts={n+side:geo(O[n+side]) for side in ('Port','Starboard') for n in ('Lamp','Gimbal')}
helm=O['Helmet'];hg=geo(helm);glazing_geo=geo(O['Canopy'])
min_helmet_gap=100.;seen=set()
# Verify both optical assemblies across the actual hatch stroke and arm swing as well.
for f in range(648,985):
    frame(f);leaf=mesh(*geo_door,rel(O['Canopy']));glazing=mesh(*glazing_geo,rel(O['Canopy']))
    if console.overlap(glazing):bad.append(('overhead','hatch',f))
    transform=rel(helm);sig=tuple(round(k,6) for row in transform for k in row)
    if sig not in seen:
        seen.add(sig);helmet=mesh(*hg,transform)
        if helmet.overlap(console):bad.append(('overhead','helmet',f))
        min_helmet_gap=min(min_helmet_gap,min(console.find_nearest(transform@p)[3] for p in hg[0]))

    for side in ('Port','Starboard'):
        for n in ('Lamp','Gimbal'):
            g=parts[n+side]
            o=O[n+side];xf=rel(o);dev=(xf.translation-bl(pivot(side))).length
            assert dev<.00005,(n,f,dev)
            obj=mesh(*g,xf)
            if obj.overlap(glazing):bad.append((side,f,'canopy',n))
print('LIGHTS: sampled angles',tests,'rig frames 337; intersections',bad[:12],'blocked central beams',ray_hits[:10],len(ray_hits),flush=True)
print('Smallest helmet clearance (centimetres)',round(min_helmet_gap*100,2),flush=True)
assert not bad and not ray_hits and min_helmet_gap>.012
assert not [im for im in bpy.data.images if im.source=='FILE' and im.filepath and not im.packed_file]
print('CLEARANCE PASSED',flush=True)
