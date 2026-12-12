"""Bake the travelling free surface of the pour at the retimed camera samples."""
import bpy,math,sys
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from service_action import packet,bottle_pose,discharge,glass_at,fraction,FLOW_START,FLOW_END,RAIL_Z
from bar_timing import action_frame
bpy.ops.wm.read_factory_settings(use_empty=True)
FIRST,LAST=132,210
anchor=np.array([-17.,1142.,RAIL_Z])
sides=16;rad_angles=np.arange(sides)*math.tau/sides
def normal(v):return v/max(np.linalg.norm(v),1.e-9)
def geometry(frame):
    t=action_frame(frame);fill=fraction(t);center=glass_at(t);level=center[2]+1.53+6.18*fill
    latest=np.clip(t,FLOW_START,FLOW_END);early=max(FLOW_START,t-8.)
    def plane(em):return packet(em,t)[2]-level
    active=t>=FLOW_START and early<=latest and plane(latest)>=-.06
    if active and plane(early)<0:
        a,b=early,latest
        for _ in range(18):
            mid=(a+b)*.5
            if plane(mid)<0:a=mid
            else:b=mid
        early=b
    source=np.linspace(latest,early if active else latest,33)
    curve=np.array([packet(e,t) for e in source]) if active else np.repeat([bottle_pose(latest)[0]],len(source),axis=0)
    if active and latest==t:curve[0]-=.085*bottle_pose(t)[3]
    rows=[]
    for i,(em,p) in enumerate(zip(source,curve)):
        v=normal(curve[min(i+1,len(curve)-1)]-curve[max(0,i-1)])
        if np.linalg.norm(v)<.1:v=bottle_pose(em)[3]
        normal1=normal(np.cross(v,[0.,1.,0.]));normal2=np.cross(v,normal1)
        age=max(0.,(t-em)/24);rate=discharge(em)
        r=.435*math.sqrt(rate)*math.sqrt(67/max(67,67+810*age)) if active else .0002
        variable=1.+.034*np.sin(rad_angles*3.+(t-em)*1.8+.34*t)*min(1.,age*15.)
        rows.append(p+r*variable[:,None]*(np.cos(rad_angles)[:,None]*normal1+np.sin(rad_angles)[:,None]*normal2))
    faces=connect(len(rows),sides,False);vertices=np.concatenate(rows)
    coords=(vertices-anchor)[:,[0,2,1]]*[1,-1,1]
    return np.ascontiguousarray(coords,dtype='f4'),faces
def connect(rows,cols,reverse):
    faces=[]
    for i in range(rows-1):
        for j in range(cols):
            jj=(j+1)%cols;r=(i*cols+j,(i+1)*cols+j,(i+1)*cols+jj,i*cols+jj)
            faces.append(r[::-1] if reverse else r)
    return faces
def basin(frame):
    """Connected surface and volume. The reflected highlights follow the surface normals."""
    t=action_frame(frame);h=fraction(t);floor=1.53
    flow=discharge(t-2.7)
    spread=min(1.,max(.006,(h/.028)**.40))
    poolradius=(3.88+.20*h)*spread;sides=80;rings=24
    theta=np.arange(sides)*2*math.pi/sides
    radial=np.column_stack((np.cos(theta),np.sin(theta)))
    level=floor+6.18*h
    a=max(FLOW_START,t-7.);b=min(FLOW_END,t)
    for _ in range(12):
        m=(a+b)*.5
        if packet(m,t)[2]<RAIL_Z+level:a=m
        else:b=m
    impact=packet(b,t)[:2]-anchor[:2]
    impact=np.clip(impact,-2.8,2.8)
    # Blend into the settled meniscus before the camera cuts to KiKi.
    rows=[np.column_stack((radial*max(.003,poolradius-.06),np.full(sides,floor)))]
    for ratio in np.linspace(1.,.0005,rings):
        xy=radial*poolradius*ratio;dist=np.linalg.norm(xy-impact,axis=1)
        edge=.079*ratio**18
        wall=1-ratio**7
        disturbance=(-.15*np.exp(-(dist/.45)**2)+.116*np.exp(-dist*.51)*np.sin(6.9*dist-2.26*t+.50*np.sin(theta*3.))+.035*np.sin(2.1*xy[:,0]-1.17*t)*np.sin(2.5*xy[:,1]+.88*t))
        rise=min(1.,h*24);zz=level+rise*(edge+flow*wall*disturbance)
        rows.append(np.column_stack((xy,zz)))
    a=np.concatenate(rows);faces=connect(len(rows),sides,True)
    return np.ascontiguousarray(a[:,[0,2,1]]*[1,-1,1],dtype='f4'),faces

def export_cache(name,evaluate):
    pts,faces=evaluate(FIRST);mesh=bpy.data.meshes.new(name);mesh.from_pydata(pts.tolist(),[],faces);mesh.update()
    ob=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(ob);mesh.materials.append(bpy.data.materials.new('Cordial jet'))
    for p in mesh.polygons:p.use_smooth=True
    ob.shape_key_add(name='Basis');shape=mesh.shape_keys;shape.use_relative=False
    for fr in range(FIRST+1,LAST+1):
        block=ob.shape_key_add(name='Flow_%03d'%fr);block.data.foreach_set('co',evaluate(fr)[0].ravel())
    for i,block in enumerate(shape.key_blocks):
        block.interpolation='KEY_LINEAR';shape.eval_time=block.frame;shape.keyframe_insert(data_path='eval_time',frame=i)
    for layer in shape.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    scene=bpy.context.scene;scene.render.fps=24;scene.frame_start=0;scene.frame_end=LAST-FIRST;scene.frame_set(0)
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.wm.alembic_export(filepath=str(here.parent/'Source'/(name+'.abc')),start=0,end=LAST-FIRST,selected=True,flatten=True,normals=True,face_sets=True,global_scale=1.)
export_cache('GC_Azure_CordialFlight',geometry)
export_cache('GC_Azure_Filling',basin)
