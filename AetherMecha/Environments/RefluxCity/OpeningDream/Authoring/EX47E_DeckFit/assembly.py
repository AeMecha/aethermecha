"""Replace the cambered shoulder lids with shouldered, flat seats for the lamp bearings."""
from pathlib import Path
import ast,sys,math,bpy,bmesh
from math import sin,cos,tau,pi
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
here=Path(__file__).resolve().parent
old=here.parent/'EX47E_NightCab';out=here.parents[1]/'Source/EX47E_DeckFit'
sys.path.insert(0,str(here.parent/'EX47E_ShoulderMounts'))
from mount import pivot,TOP
scene=bpy.context.scene;cab=bpy.data.objects['Carriage']
def functions(path,names):
    tree=ast.parse(path.read_text());parts=[x for x in tree.body if getattr(x,'name','') in names]
    assert len(parts)==len(names)
    exec(compile(ast.Module(body=parts,type_ignores=[]),str(path),'exec'),globals())
functions(here.parents[2]/'DreamsTunnel/Authoring/tunnel.py',{'Batch','tube'})
functions(here.parent/'EX47E_TiltServos/assembly.py',{'add_batch','polygon_radius'})
functions(here.parent/'EX47E_Survey/assembly.py',{'export'})
top_z=[1.50,1.579,1.558,1.496,1.519,1.574,1.579,1.532]
bm=bmesh.new();bm.from_mesh(cab.data)
for side,sgn in [('Port',-1),('Starboard',1)]:
    cx,cy,_=pivot(side)
    targets=[V((sgn*(x+.106),-y,z-d)) for (x,y),z in zip(TOP,top_z) for d in (0.,.043)]
    ids={v for v in bm.verts if any((v.co-w).length_squared<1.e-10 for w in targets)}
    faces=[f for f in bm.faces if all(v in ids for v in f.verts)]
    assert len(faces)>=10,(side,len(ids),len(faces))
    bmesh.ops.delete(bm,geom=faces,context='FACES')
    for radius in (.133,.045):
        verts=[v for v in bm.verts if .98<v.co.z<1.605 and abs(math.hypot(v.co.x-cx,v.co.y+cy)-radius)<.000012]
        assert len(verts)==64,(side,radius,len(verts))
        for v in verts:v.co.z=1.605
bm.to_mesh(cab.data);bm.free();cab.data.update()
deck=BVHTree.FromPolygons([v.co for v in cab.data.vertices],[p.vertices[:] for p in cab.data.polygons])
# Rays share the same angles as the turntable flange. Every point on its rim lands on one horizontal face.
platform=[(-.172,-.12),(-.124,-.171),(.124,-.171),(.172,-.12),(.172,.12),(.124,.171),(-.124,.171),(-.172,.12)]
crown=[(-.240,-.088),(-.154,-.205),(.147,-.205),(.243,-.087),(.23,.278),(.146,.343),(-.155,.339),(-.242,.255)]
angles=[i*tau/64 for i in range(64)]
g=Batch()
def bridge(a,b,mat):
    for i in range(len(a)):
        j=(i+1)%len(a);g.face([a[i],a[j],b[j],b[i]],mat)
for side in ['Port','Starboard']:
    cx,cy,_=pivot(side)
    sgn=1 if side=='Starboard' else -1
    shapes=[[],[],[],[],[],[],[],[],[]]
    for a in angles:
        dx,dy=cos(a),sin(a);skirt=polygon_radius(crown,a);flat=polygon_radius(platform,a)
        assert flat-.134>=.036
        x,y=cx+sgn*dx*skirt,cy+dy*skirt
        hit=deck.ray_cast(V((x,-y,1.64)),V((0,0,-1)),.22)[0]
        seat=max(1.514,min(1.557,hit.z if hit is not None else 1.52))
        heights=[(skirt-.004,seat-.008),(skirt,seat+.002),(skirt,seat+.009),(skirt-.003,seat+.011),
                 (skirt-.003,seat+.015),(skirt-.006,seat+.018),(flat+.008,1.602),(flat,1.605),(.0400,1.605)]
        for row,(r,z) in zip(shapes,heights):row.append(V((cx+sgn*dx*r,cy+dy*r,z)))
    if sgn<0:
        for row in shapes:row.reverse()
    for a,b,mat in zip(shapes,shapes[1:],['Graphite','Steel','Rubber','Graphite','Steel','Porcelain','Steel','CabSatin']):bridge(a,b,mat)
    # The sealed rear corners are accessible with the lamp installed.
    for u in (-.108,.108):
        x=cx+u;y=cy+.129;z=1.605
        tube((x,y,z-.0003),(x,y,z+.0011),.0080,'Graphite',24)
        tube((x,y,z+.0011),(x,y,z+.0020),.0056,'Steel',8)
        tube((x,y,z+.0020),(x,y,z+.0022),.0027,'Graphite',6)
add_batch(cab,'Lamp bearing decks')
exec(compile((here/'cabin_ribbon.py').read_text(),str(here/'cabin_ribbon.py'),'exec'))
cab.data.update();export(cab,'Carriage')
exec(compile((here/'dress_assembly.py').read_text(),str(here/'dress_assembly.py'),'exec'))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out/'EX47E_DeckFit.blend'),compress=True)
print('DECKFIT READY',flush=True)
