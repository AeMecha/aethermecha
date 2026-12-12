"""Wind-weighted grasses, seedheads and night flowers rooted in the moon clearing."""
import bpy, random, math, bisect, sys
from math import sin,cos,pi
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geography import ROOT,ground
from littoral_ground import terrain_surface as floor
bpy.ops.wm.read_factory_settings(use_empty=True)
mats=[bpy.data.materials.new(n) for n in ('Moon grass','Pale seed silk','Twilight flowers','Flower heart')]
for band in range(7):
    rng=random.Random(1823+band);verts=[];faces=[];ids=[];colors=[]
    def v(x,y,z,bend,hue,tone):
        verts.append((x*.01,-y*.01,z*.01));colors.append((min(1.,max(0.,bend)),hue,tone,1));return len(verts)-1
    def face(ids_,slot):faces.append(tuple(reversed(ids_)));ids.append(slot)
    for n in range(1550):
        u=120+(band+rng.random())*515;w=rng.uniform(-1720,1720)
        # The woodland fringe breaks into drifts with a narrow, sinuous walking lane.
        edge=min(1.,max(.0,(u-170)/390))
        lane=abs(w+8*sin(u*.006))
        if rng.random()>edge*(.25+.75*min(1.,max(0.,(lane-28)/81))):continue
        x=435+.891*u-.454*w;y=4275+.454*u+.891*w
        z=floor(x,y)-1.3
        h=rng.uniform(18,43)*(.23 if lane<32 else 1);hue=rng.random();tone=rng.random()
        for k in range(rng.randint(7,11)):
            a=rng.uniform(0,2*pi);dx=cos(a);dy=sin(a);rad=rng.uniform(1,7);width=rng.uniform(.52,1.50)
            H=h*rng.uniform(.57,1.22);lean=rng.uniform(6,18);idx=[]
            for f,m in [(0,1),(.53,.81),(.82,.44)]:
                px=x+dx*(rad+lean*f*f);py=y+dy*(rad+lean*f*f)
                idx.append([v(px+side*dy*width*m,py-side*dx*width*m,z+H*f,f*f*H/57,hue,tone) for side in (-1,1)])
            tip=v(x+dx*(rad+lean),y+dy*(rad+lean),z+H,.98*H/57,hue,tone)
            for l,r in zip(idx,idx[1:]):face([l[0],r[0],r[1],l[1]],0)
            face([*idx[-1],tip],0)
        pattern=sin(u*.012+.8*sin(w*.014))+cos(w*.019+1.4*sin(u*.021))
        if lane<38 or rng.random()>(.11+.35*max(0,pattern/2)):continue
        H=h*rng.uniform(1.10,1.62);bd=min(.98,H/65);tx=x+4;ty=y+2;tz=z+H
        stem=[]
        for dx,dy in [(1,0),(-.5,.86),(-.5,-.86)]:
            stem.append((v(x+.53*dx,y+.53*dy,z,0,hue,tone),v(tx+.38*dx,ty+.38*dy,tz,bd,hue,tone)))
        for k in range(3):
            a,b=stem[k],stem[(k+1)%3];face([a[0],b[0],b[1],a[1]],0)
        if hue<.30:
            for k in range(7):
                a=k*2.399;xx=tx+1.7*cos(a);yy=ty+1.7*sin(a);zz=tz+k*.89
                base=v(tx,ty,zz-1,bd,hue,tone)
                face([base,v(xx+1.25*cos(a+1),yy+1.25*sin(a+1),zz+1.8,bd,hue,tone),v(xx+2.7*cos(a),yy+2.7*sin(a),zz+5.2,bd,hue,tone),v(xx+cos(a-1),yy+sin(a-1),zz+1.8,bd,hue,tone)],1)
        else:
            a0=rng.random()*6.28;size=rng.uniform(1.9,3.7);pollen=[]
            for k in range(5):
                a=a0+k*2*pi/5
                def petal(r,off,dz):return v(tx+size*(r*cos(a)-off*sin(a)),ty+size*(r*sin(a)+off*cos(a)),tz+dz,bd,hue,tone)
                base=petal(.08,0,0);pollen.append(petal(.26,0,.7))
                face([base,petal(.68,-.32,.8),petal(1.27,-.18,1.0),petal(1.32,.08,1.25),petal(.65,.37,1)],2)
            face(pollen,3)
    name='SM_MoonMeadow%02d'%band
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    for m in mats:me.materials.append(m)
    for p,i in zip(me.polygons,ids):p.material_index=i;p.use_smooth=True
    col=me.color_attributes.new(name='Breeze',type='FLOAT_COLOR',domain='POINT')
    col.data.foreach_set('color',[k for c in colors for k in c]);me.color_attributes.active_color=col
    bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=str(ROOT/'Source'/(name+'.fbx')),use_selection=True,axis_forward='-Y',axis_up='Z',colors_type='LINEAR',bake_anim=False,mesh_smooth_type='FACE')
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
