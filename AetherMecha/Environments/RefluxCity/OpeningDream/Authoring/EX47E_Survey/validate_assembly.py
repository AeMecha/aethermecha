import bpy,math,sys
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree as Tree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from design import *
s=bpy.context.scene;objects=bpy.data.objects;dg=bpy.context.evaluated_depsgraph_get()
body=next(c for arm in s.objects if arm.type=='ARMATURE' for c in arm.children if c.type=='MESH')
cab=objects['Carriage'];mapob=objects['KilnGateSurvey'];fixture=objects['RouteProjector']
def geom(o):
    m=o.evaluated_get(dg).data
    return [v.co.copy() for v in m.vertices],[list(f.vertices) for f in m.polygons]
def convert(o,vs,fs):
    t=cab.matrix_world.inverted()@o.matrix_world
    return Tree.FromPolygons([t@v for v in vs],fs)
cache={}
def solid(o):
    if o.name not in cache:cache[o.name]=geom(o)
    return convert(o,*cache[o.name])
def check(a,b):
    if a.overlap(b):raise ValueError((s.frame_current,first,second))
s.frame_set(820);bpy.context.view_layer.update()
for first,second in [('KilnGateSurvey','Monitor'),('RouteProjector','Monitor'),('KilnGateSurvey','ControlSticks'),('RouteProjector','ControlSticks')]:
    check(solid(objects[first]),solid(objects[second]))
# Detailed operator and actual deforming controls at sample poses, including the close switch reach.
for f in sorted(set([*range(648,985,8),735,780,800,801,815,833,848,853,895,964,984])):
    s.frame_set(f);bpy.context.view_layer.update()
    for first in ('RouteProjector','KilnGateSurvey','Exhaust duct Port','Exhaust duct Starboard'):
        static=solid(objects[first])
        for second in ['Canopy','LampPort','LampStarboard','HatchRodPort','HatchRodStarboard']:
            check(static,solid(objects[second]))
        if first in ('RouteProjector','KilnGateSurvey'):
            second='skinned operator';check(static,convert(body,*geom(body)))
for side in ('Port','Starboard'):
    wheel=objects['Impeller '+side];housing=objects['Exhaust duct '+side];assert wheel.parent==housing
    for f in range(820,890,2):
        s.frame_set(f);bpy.context.view_layer.update();first=wheel.name;second=housing.name;check(solid(wheel),solid(housing))
    s.frame_set(820);a=wheel.rotation_euler.z;s.frame_set(822);b=wheel.rotation_euler.z;s.frame_set(870);c=wheel.rotation_euler.z;s.frame_set(872);d=wheel.rotation_euler.z
    print('EXTRACTOR SPEED rpm',side,(b-a)/-math.tau*720,(d-c)/-math.tau*720)
assert not [i.filepath for i in bpy.data.images if i.source=='FILE' and i.filepath and not i.packed_file]
print('VERIFIED pilot, controls, terminal, canopy, rams, lamps, rotors and stored dependencies')
