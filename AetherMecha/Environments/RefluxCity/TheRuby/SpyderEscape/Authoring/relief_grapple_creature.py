"""Animate the cast stalker across a real gripper socket and onto the exchange floor."""
from pathlib import Path
import sys,math,json
from mathutils import Euler
import numpy as np
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from relief_grapple_motion import rig,ramp
code=here/'pursuit_caches.py';ns={'__file__':str(code)}
exec(code.read_text().split("for surface in ('Hide'")[0],ns)
parts,abc,deform,orig=[ns[k] for k in ('parts','abc','deform','orig')]
ns['src']=here.parent/'Source/Relief'
sys.path.insert(0,str(orig.parent/'Authoring'))
from crimstalker_fangs import form,tube,faces as blade_faces
axes=lambda a:np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
poses=json.loads((here.parent/'Source/Relief/LoadBearingPerformance.json').read_text())
def carriage(v,f):
    x,y,z,r,p,yaw=poses[str(f)]['Hull']
    rot=np.array(Euler(tuple(map(math.radians,(-r,-p,yaw))),'XYZ').to_matrix())
    return np.asarray(v)@rot.T+[x,y,z]
from relief_captive_pose import hand_frame,basis,anchor,socket,rotation

from relief_stalker_struggle import skin_weights,caught_delta,apply_joint,landing_spasm

def deform_held(v,part,f,weights=None):
    # Retain the incoming gait until the forearm arrives at the pads. As the
    # thumb seats, the wrist is pinned and the torso and free legs lag behind.
    source=min(400,f);wr,hand=hand_frame(source)
    engage=ramp(f,353,371);lift=ramp(f,374,396)
    phase=.38+(f-351)*.028
    p=deform(v,phase%1.,head=part not in ('Husk','Claws'),jaw=part=='Jaw')
    extent=np.linalg.norm(v-anchor,axis=1)
    freedom=1-np.exp(-((extent/31.)**4))
    delta=(p-v)*(.30+.49*engage)*(1-ramp(f,398,406))
    if part=='Husk' and 368<f<405:
        limbs=ns['limbs']
        if weights is None:weights=skin_weights(v,limbs)
        # Keep the entire caught forearm and its neighbouring contacts in the
        # solved pose; the free shoulder, knees and claws perform independently.
        clear=np.clip((extent-62.)/31.,0.,1.)
        delta+=caught_delta(v,limbs,weights,f)*(clear*clear*(3.-2.*clear))[:,None]
    local=((v-anchor)+delta*freedom[:,None])@basis.T
    # Curl the captured paw beyond the fingers; the bend tapers at the wrist.
    angle=-.20*engage+.19*math.sin(phase*math.tau)*lift
    hinge=rotation([0,1,0],angle)
    local=local@hinge.T*.87+socket*1.18
    # A loose claw pulls away from the back of the palm as the unit cocks its
    # wrist for release. The captured wrist stays seated between the pads.
    corner=ramp(f,393,397)*np.clip((local[:,1]-4.)/7.,0.,1.)*np.clip((local[:,0]+16.)/7.,0.,1.)
    local[:,2]-=corner*np.maximum(0.,local[:,2]+30.)
    # Enter the open jaws from beneath rather than across the fingertips.
    approach=1-engage
    local+=np.array([0.,-8.,-80.])*approach
    in_shell=local@hand.T+wr
    airborne=carriage(in_shell,source)

    # Uncoil around the release point and turn onto the flank before the impact.
    hit=ramp(f,400,405)
    if hit:
        relaxed=v
        if f>405 and part=='Husk':
            limbs=ns['limbs']
            w=weights if weights is not None else skin_weights(v,limbs)
            relaxed=v.copy()
            for j,(_,(a,b,c),_) in enumerate(limbs):
                side=-1 if j in (0,2) else 1
                for k,posed in enumerate(apply_joint(v,a,b,c,landing_spasm(f-405,j),side)):
                    relaxed+=(posed-v)*w[3*j+1+k,:,None]
        fallen=.87*((relaxed-np.array([.0,4.,63.]))@rotation([0,1,0],1.22).T)
        below=np.maximum(0,fallen[:,2]+37)
        fallen[:,2]=np.maximum(2.1,2.1+below*.84)
        fallen+=np.array([145.,-205.,0.])
        bounce=max(0.,5.6*math.sin((f-405)*.50)*math.exp(-(f-405)*.26)) if f>405 else 0.
        airborne=airborne*(1-hit)+(fallen+[0,0,bounce])*hit
        if f<405:
            now,frame=hand_frame(f)
            center=carriage(now,f);axes=np.array([carriage(now+frame[:,i],f)-center for i in range(3)])
            rel=(airborne-center)@axes.T
            radius=np.maximum(abs(rel[:,0])/32.,abs(rel[:,1])/42.)
            weight=np.clip((1.60-radius)/.40,0.,1.)
            rel[:,2]-=weight*np.maximum(0.,rel[:,2]+31.)*ramp(f,400,401)
            airborne=center+rel@axes
    return airborne

for cat in ('Hide','Marrow','Alloy','Eyes','Feelers'):
    clips=[[] for _ in range(73)];ff=[];offset=0
    if cat=='Feelers':
        for i in range(73):
            for j in range(4):
                pts,r,_=form(j,656 if j==0 else 780);t=np.linspace(0,1,len(pts))
                pts[:,0]+=t*t*(3.+4.*math.sin(i*.16+j));pts[:,2]+=t*t*(4.*math.sin(i*.13+j)-3.)
                clips[i].append(deform_held(tube(pts,r,16)+[-9,49,113],'Skull',351+i))
        ff=blade_faces(39,16)
    else:
        for (layer,part),(verts,polys) in parts.items():
            if layer!=cat:continue
            ids=sorted({k for poly in polys for k in poly});remap={k:offset+j for j,k in enumerate(ids)};offset+=len(ids)
            ff.extend(tuple(remap[k] for k in poly) for poly in polys)
            selected=verts[ids]
            wt=skin_weights(selected,ns['limbs']) if part=='Husk' else None
            for i in range(73):clips[i].append(deform_held(selected,part,351+i,wt))
    abc('GC_LockNine_Slam'+cat,[np.concatenate(clip) for clip in clips],ff)
# Provide the camera with stable 3rd/97th-percentile body extents. Antennae and
# detached droplets should not steer the tilt or pull the subject off centre.
framing=[]
for f in range(351,424):
    filmed=[deform_held(v[np.unique(polys)],part,f)+[486.,1640.,4.]
            for (_,part),(v,polys) in parts.items() if part in ('Husk','Skull')]
    framing.append(np.percentile(np.vstack(filmed),[3,97],axis=0).round(2).tolist())
(here.parent/'Source/Relief/GripFraming.json').write_text(json.dumps(framing,separators=(',',':')))
print('GRAPPLE CACHES COMPLETE')

