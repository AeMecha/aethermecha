"""Bake one continuous rail climb, release and airborne struggle for each shoulder rider."""
from pathlib import Path
import sys,json,math
import bpy,numpy as np
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
source=here/'relief_canopy_performance.py'
ns={'__file__':str(source)};exec(source.read_text().split("for category in ('Hide'")[0],ns)
parts,abc,limbs,unit,align,form,tube,blade_faces=[ns[k] for k in ('parts','abc','limbs','unit','align','form','tube','blade_faces')]
from relief_stalker_struggle import ease,key_pose,skin_weights,apply_joint,beats
from relief_captive_pose import rotation
from relief_rider_cues import RELEASE,TOUCHDOWN
from relief_stalker_struggle import landing_spasm
out=here.parent/'Source/Relief';exterior=np.load(out/'UnitOneExterior.npz')
xs,zs,ys=[exterior[k] for k in ('x','z','y')]
def wall(x,z):
    i=np.clip(np.rint((x-xs[0])/.75).astype(int),0,len(xs)-1)
    j=np.clip(np.rint((z-zs[0])/.75).astype(int),0,len(zs)-1)
    return np.nan_to_num(ys[i,j],nan=400.)
def rail(x,z):
    i,j=np.where(np.isfinite(ys)&(ys<-80))
    near=(xs[i]-x)**2+(zs[j]-z)**2;k=np.argmin(near)
    return np.array([xs[i[k]],ys[i[k],j[k]]-1.1,zs[j[k]]])
dirs=np.array([(math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))
    for a in np.arange(16)*math.pi/8 for e in np.linspace(-math.pi/2,math.pi/2,9)])
body=next(v for (cat,part),(v,_) in parts.items() if part=='Husk')
pads=[]
for _,(_,_,c),_ in limbs:
    tip=body[(np.linalg.norm(body-c,axis=1)<34)&(body[:,1]>-1)]
    pads.append(tip[np.argmax(tip[:,1]-.12*np.abs(tip[:,0]-c[0]))])
pads=np.array(pads);floor={};marks={}
for rider,leave in enumerate(RELEASE):
    # Three planted claws carry the load through most reaches. The trunk follows
    # the planted foreclaw two frames after contact, then the hind leg pushes.
    lateral=17. if rider==0 else -48.;scale=.79 if rider==0 else .68
    knots=[[(0,19,188),(3,19,188),(13,24,242),(27,24,242),(38,29,286)],
           [(0,55,207),(14,55,207),(25,49,268),(39,49,268)],
           [(0,0,159),(10,0,159),(19,1,204),(32,1,204),(41,8,236)],
           [(0,36,160),(21,36,160),(30,42,216),(42,42,216)]]
    def pins(f):
        pts=[]
        for j,seq in enumerate(knots):
            seq=[(k,rail((x-22)*scale/.79+lateral,z+(8 if rider else 17))) for k,x,z in seq]
            clock=np.clip(f-485-rider*3,0,45)
            v=seq[0][1].copy()
            for (lo,a),(hi,b) in zip(seq,seq[1:]):
                if clock<lo:break
                u=np.clip((clock-lo)/(hi-lo),0,1)
                v=a+(b-a)*ease(u)
                if np.linalg.norm(b-a)>1:
                    v[1]-=22*math.sin(math.pi*u)**1.5
                    if 0<u<1:v[1]=min(v[1],wall(v[0],v[2])-2.)
                if clock<=hi:break
            pts.append(v)
        return pts
    def posture(frame):
        f=min(frame,leave);dt=f-485-rider*3
        rise=36*ease((dt-8)/13)+30*ease((dt-23)/13)+9*ease((dt-36)/7)
        shift=-6*ease((dt-4)/8)+11*ease((dt-15)/12)-8*ease((dt-29)/9)
        twist=.16*np.sin(.15*dt)-.09
        Q=rotation((0,0,1),twist)@rotation((1,0,0),.20+.085*np.sin(.18*dt))
        origin=np.array([lateral+shift,-145.+3.4*np.cos(dt*.20)+(13 if rider else 0),139.+rise+(8 if rider else 17)])
        return Q,origin
    def joints(frame):
        Q,origin=posture(frame);world=lambda v:scale*v@Q.T+origin
        planted=pins(min(frame,leave))
        result=[]
        for j,(_, (a,b,c),_) in enumerate(limbs):
            hinge=world(a);end=planted[j]+scale*(c-pads[j])@Q.T
            ab=scale*np.linalg.norm(b-a);bc=scale*np.linalg.norm(c-b)
            direction=unit(end-hinge);reach=np.linalg.norm(end-hinge)
            along=np.clip((reach*reach+ab*ab-bc*bc)/(2*max(reach,.01)),-.9999*ab,.9999*ab)
            pole=world(b)-hinge;pole-=direction*(pole@direction)
            elbow=hinge+along*direction+unit(pole)*math.sqrt(max(.001,ab*ab-along*along))
            if abs(np.linalg.norm(end-elbow)-bc)>.1:
                raise ValueError(f'Claw {j} cannot reach its rail at frame {frame}')
            result.append((hinge,elbow,end))
        return result
    def deform(v,part,w,frame):
        Q,origin=posture(frame);base=scale*v@Q.T+origin
        t=max(0,frame-leave)
        if part=='Husk':
            defs=[base]
            for j,(_, (a,b,c),_) in enumerate(limbs):
                hinge,elbow,end=joints_table[frame][j]
                def segment(a,b,p,q):
                    axis=unit(b-a);s=(v-a)@axis
                    return p+(scale*(v-a)@Q.T+(s*(np.linalg.norm(q-p)/np.linalg.norm(b-a)-scale))[:,None]*(Q@axis))@align(Q@axis,q-p).T
                chain=[segment(a,b,hinge,elbow),segment(b,c,elbow,end),end+scale*(v-c)@Q.T]
                if t:
                    side=-1 if j in (0,2) else 1
                    air=min(t,TOUCHDOWN[rider]-leave)
                    angles=key_pose(air*(1.12-.05*rider),beats[(j+2*rider)%4])+landing_spasm(frame-TOUCHDOWN[rider],j)
                    sweep,fan,curl=np.deg2rad(angles)
                    upper=rotation((1,0,0),sweep)@rotation((0,1,0),side*fan)
                    lower=upper@rotation((.88,side*.19,.31),curl)
                    bent=hinge+upper@(elbow-hinge);wrist=bent+lower@(end-elbow)
                    chain=[hinge+(chain[0]-hinge)@upper.T,bent+(chain[1]-elbow)@lower.T,wrist+(chain[2]-end)@(lower@rotation((0,0,1),.39*side*fan)).T]
                defs.extend(chain)
            p=np.einsum('ij,ijk->jk',w,np.stack(defs))
        else:
            ph=(min(frame,leave)-485)*.15
            nod=.105*np.sin(ph-.45)+(.29*np.sin(.39*t)*ease(t/4) if t else 0)
            neck=scale*np.array([-8,35,104])@Q.T+origin
            p=neck+(base-neck)@rotation((0,0,1),nod).T
            if part=='Jaw':p[:,2]-=(1.55+4*ease(t/3))*(.5+.5*np.sin(.36*t+ph))
            if part=='Blade':
                strength=np.clip((v[:,1]-51)/36.,0,1)**1.5
                p[:,0]+=strength*(6*np.sin(ph+strength*2)+17*ease(t/4)*np.sin(t*.43-strength*2))
        # Only enforce hull clearance while claws are still finding the metal;
        # release from the exact last contact surface, then let the body open out.
        clamp=np.maximum(0,p[:,1]-wall(p[:,0],p[:,2])+1.0)
        p[:,1]-=clamp*(1.-ease(t/4.))
        return p
    joints_table={f:joints(f) for f in range(485,563)}
    for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
        geom=[];ff=[];n=0
        if layer=='Feelers':
            for j in range(4):
                p,r,_=form(j,660);geom.append(('Blade',tube(p,r,16)+[-9,49,113],None))
            ff=blade_faces(39,16)
        else:
            for (cat,part),(full,faces) in parts.items():
                if cat!=layer:continue
                ids,tri=np.unique(faces,return_inverse=True);v=full[ids]
                geom.append((part,v,skin_weights(v,limbs) if part=='Husk' else None));ff.extend(tri.reshape(-1,3)+n);n+=len(ids)
        frames=[np.concatenate([deform(v,p,w,f) for p,v,w in geom]) for f in range(485,563)]
        if layer=='Hide':
            center=np.median(frames[leave-485],axis=0);marks[rider]=center.round(4).tolist();support=[]
            for v in frames[leave-485:]:
                rel=v-center;ids=np.unique((rel@dirs.T).argmin(0));support.append(rel[ids].round(3).tolist())
            floor[rider]=support
        abc(f'GC_LockNine_CastOff{rider}'+layer,frames,ff)
(out/'CastOffSupport.json').write_text(json.dumps(floor,separators=(',',':')))
(out/'CastOffPivot.json').write_text(json.dumps(marks))
print('CAST OFF COMPLETE',flush=True)

