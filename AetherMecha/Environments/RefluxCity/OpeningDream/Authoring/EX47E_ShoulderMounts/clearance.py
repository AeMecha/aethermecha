"""Check shoulder articulation and the map sightline from the real cinematic cameras."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector as V,Matrix
from mathutils.bvhtree import BVHTree as Tree
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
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
guide=O['KilnGateSurvey'];m=guide.evaluated_get(dg).data
# Centroids on the length of each low-poly luminous tube, plus its extrema.
xf=rel(guide);local=[xf@f.center for f in list(m.polygons)[::5]]+[xf@v.co for v in list(m.vertices)[::7]]
old=V((.301-PROJECTOR[0],-( -.675-PROJECTOR[1]),.885-PROJECTOR[2]))
cam_file=Path('/tmp/ex47shoulder/cameras.json')
if cam_file.exists():
    samples=json.loads(cam_file.read_text());bad={'new':[0,0,0],'old':[0,0,0]};worst={}
    for f,pt in samples.items():
        eye=bl(pt);frame(int(f));door=mesh(*geo_door,rel(O['Canopy']))
        for version,shift in [('new',V()),('old',old)]:
            # Compare both mounts through the same lens. The three occluders include the whole terminal stand.
            hits=[0]*3
            for p in local:
                delta=p+shift-eye;end=delta.length-.0002
                for j,surface in enumerate([monitor,shell,door]):
                    if surface.ray_cast(eye,delta,end)[0] is not None:hits[j]+=1
            for j,h in enumerate(hits):bad[version][j]+=h
            if version not in worst or sum(hits)>sum(worst[version][1]):worst[version]=(f,hits)
    print('MAP sightline, diagnostic screen / carriage and stand / frame; samples per camera',len(local),'totals',bad,'worst',worst,flush=True)
    assert not any(bad['new']),bad
frame(820)
# True compound swing of the yoke and drum, including independent pan/tilt stops.
lamp=geo(O['LampPort']);yoke=geo(O['GimbalPort'])
def at(v,az,elev=0):
    return Matrix.Translation(v)@Matrix.Rotation(-math.radians(az),4,'Z')@Matrix.Rotation(math.radians(elev),4,'X')
bad=[];ray_hits=[];tests=0
for side in ('Port','Starboard'):
    centre=bl(pivot(side))
    duct=mesh(*geo(O['Exhaust duct '+side]),rel(O['Exhaust duct '+side]))
    for az in range(-35,36,5):
        yt=mesh(*yoke,at(centre,az))
        if yt.overlap(shell) or yt.overlap(duct):bad.append((side,az,'yoke'))
        for elev in range(-50,21,5):
            xf=at(centre,az,elev);housing=mesh(*lamp,xf);tests+=1
            if housing.overlap(shell) or housing.overlap(duct):bad.append((side,az,elev,'housing'))
            pos=xf@V((0,.135,0));axis=xf.to_3x3()@V((0,1,0))
            if shell.ray_cast(pos,axis,1.25)[0] is not None:ray_hits.append((side,az,elev))
# Verify both optical assemblies across the actual hatch stroke and arm swing as well.
for f in range(648,985):
    frame(f);leaf=mesh(*geo_door,rel(O['Canopy']));glazing=mesh(*geo(O['Canopy'],()),rel(O['Canopy'])) if f%4==0 else leaf
    for side in ('Port','Starboard'):
        for n,g in [('Lamp',lamp),('Gimbal',yoke)]:
            o=O[n+side];xf=rel(o);dev=(xf.translation-bl(pivot(side))).length
            assert dev<.00005,(n,f,dev)
            obj=mesh(*g,xf)
            if obj.overlap(glazing):bad.append((side,f,'canopy',n))
print('LIGHTS: sampled angles',tests,'rig frames 337; intersections',bad[:12],'blocked central beams',ray_hits[:10],len(ray_hits),flush=True)
assert not bad and not ray_hits
assert not [im for im in bpy.data.images if im.source=='FILE' and im.filepath and not im.packed_file]
print('CLEARANCE PASSED',flush=True)
