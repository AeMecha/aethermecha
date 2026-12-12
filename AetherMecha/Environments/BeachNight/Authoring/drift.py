"""Build small wave-side droplets, dried blades at high tide and a few pale shell fans."""
import bpy,sys
from pathlib import Path
from random import Random
from math import sin,cos,pi
sys.path.insert(0,str(Path(__file__).parent))
from coast import shore,height
r=Random(1904);dst=Path(__file__).resolve().parents[1]/'Source'
bpy.ops.wm.read_factory_settings(use_empty=True)
def save(name,vertices,faces):
    m=bpy.data.meshes.new(name);m.from_pydata([(x/100,-y/100,z/100) for x,y,z in vertices],[],faces);m.update()
    ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob);bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(dst/(name+'.fbx')),object_types={'MESH'},use_selection=True,axis_forward='-Y',axis_up='Z',bake_anim=False)
v=[];f=[]
for group in range(420):
    y=r.uniform(-1500,9500);d=r.uniform(-630,-70);x=shore(y)+d
    for i in range(r.randint(4,13)):
        px=x+r.uniform(-27,27);py=y+r.uniform(-50,50);z=r.uniform(2,28);s=r.uniform(.16,.58)
        n=len(v);v+= [(px+s,py,z),(px,py+s,z),(px-s,py,z),(px,py-s,z),(px,py,z+1.6*s),(px,py,z-1.2*s)]
        f.extend((n+k,n+(k+1)%4,n+4) for k in range(4));f.extend((n+(k+1)%4,n+k,n+5) for k in range(4))
save('SM_Spindrift',v,f)
v=[];f=[]
for i in range(2300):
    y=r.uniform(-1700,7400);d=r.choice([r.gauss(162+18*sin(y*.004),18),r.uniform(160,630)])
    x=shore(y)+d;s=r.uniform(.56,2.3);ang=r.uniform(0,6.28);n=len(v);z=height(x,y)-.04
    if i%3:
        v.extend((x+s*(cos(ang+t)*.92),y+s*(sin(ang+t)*.69),z+s*.13) for t in [0,.75,1.7,2.6,3.7,4.4,5.6])
        v.append((x,y,z+s*.39));f.extend((n+(j+1)%7,n+j,n+7) for j in range(7))
    else:
        arc=r.uniform(.18,1.1)
        for j in range(5):
            a=ang+j*arc*.25;xx=x+cos(a)*j*1.7*s;yy=y+sin(a)*j*1.7*s
            for side in [-1,1]:v.append((xx-side*.24*s*sin(a),yy+side*.24*s*cos(a),height(xx,yy)+sin(j*pi/4)*s*.30+.09))
            if j:f.append((n+2*j-2,n+2*j-1,n+2*j+1,n+2*j))
save('SM_WrackAndCockles',v,f)

# Ribbed fan shells seated in the sand where the wash crosses the close shot.
v=[];f=[]
def cockle(y,d,s,a,tilt):
    x=shore(y)+d
    n=len(v);rings=9;steps=64
    for j in range(rings+1):
        rad=.025+.975*j/rings
        for k in range(steps+1):
            theta=-1.18+2.36*k/steps
            along=rad*cos(theta);across=rad*sin(theta)
            # The fan grows from the narrow umbo, with a scalloped lip on the broad edge.
            rib=(.5+.5*cos(theta*48))**2
            along*=1+.032*rad*rib;across*=1+.032*rad*rib
            dx=s*((along-.48)*cos(a)-across*.79*sin(a))
            dy=s*((along-.48)*sin(a)+across*.79*cos(a))
            z=height(x+dx,y+dy)+s*(.048+.26*sin(pi*rad*.94)*(1-.57*abs(across))+.067*rib*rad**.6+tilt*across)
            v.append((x+dx,y+dy,z))
            if j and k:
                i=n+j*(steps+1)+k;f.append((i,i-steps-1,i-steps-2,i-1))
cockle(135,50,9.2,2.2,.11)
cockle(153,62,5.8,-.85,.095)
cockle(110,39,4.3,.75,.06)
for i in range(68):
    cockle(r.uniform(4,285),r.uniform(7,123),r.uniform(.74,3.6),r.uniform(0,6.28),r.uniform(.03,.14))
save('SM_SwashShells',v,f)
