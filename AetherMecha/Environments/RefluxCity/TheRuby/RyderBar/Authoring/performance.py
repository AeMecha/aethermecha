"""Solve the two bar performances in UE skeleton space. Coordinates are centimetres."""
from pathlib import Path
import gzip,json,math,subprocess,sys
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.signal import butter,sosfilt

S=Path(__file__).resolve().parents[1]/'Source'
club=S.parents[1]/'SensualPrime/Source'
from bar_timing import LENGTH,RYDER,RYDER_RECORDING,KIKI,action_frame
N=LENGTH+1
ts=np.arange(N)/24
action_frames=np.array([action_frame(i) for i in range(N)])
action_seconds=action_frames/24
def ease(a,b,t):
    v=np.clip((t-a)/(b-a),0,1)
    return v*v*(3-2*v)
def unit(v):return v/max(1e-8,np.linalg.norm(v))
def align(a,b):
    a,b=unit(a),unit(b);n=np.cross(a,b)
    return R.from_rotvec(unit(n)*math.atan2(np.linalg.norm(n),np.dot(a,b)))
def rot(v):return R.from_euler('xyz',v,degrees=True)
def bell(t,c,d):return np.exp(-((t-c)/d)**2)
def fingers(phase):return .5+.5*math.sin(phase)
def lerp(a,b,t):return np.array(a)*(1-t)+np.array(b)*t
from service_action import glass_at,service_at,RAIL_Z

def blend_rotation(start,end,amount):
    return R.from_rotvec((end*start.inv()).as_rotvec()*amount)*start

def push_mark(f):
    # The pads drive the first few centimetres. Leave a bend in the elbow at release.
    over=max(0.,f-209.65)
    return glass_at(min(f,209.65)+.55*(-math.expm1(-over/.55)))

def service_wrist(f,display):
    push=push_mark(f)
    forward=unit(np.array([.28,-.96,0.]))
    outward=np.array([forward[1],-forward[0],0.])
    upright=R.from_matrix(np.column_stack((-forward,[0,0,-1],outward)))
    ready=rot([3,0,99])
    engage=ease(105,119,f)
    retract=ease(253,278,display)
    wrist=push+5.95*outward-7.85*forward+[0,0,5.15]
    # The original actor origin adds another 8.5 cm in Z after the arm solve.
    rest=np.array([-21.,-24.,132.])
    target=lerp(rest,wrist-[-8,1183,0],engage)
    target=lerp(target,rest,retract)
    target[2]+=2.4*math.sin(math.pi*retract)
    return target,blend_rotation(ready,upright,engage*(1-retract))

def receiver_wrist(g,display):
    reach=ease(270,301,display)
    # Stage the open hand at the stopping mark. The glass arrives under its own momentum.
    rest=np.array([-.5,52.6,RAIL_Z+3.03])
    caught=np.array([-15.5-6.45,1032.5-969-8.5,g[2]+5.45])
    # Keep the hand on an outside path, with room for the fingers until contact.
    target=lerp(rest,caught,reach)
    target[0]-=4.8*math.sin(math.pi*reach)+1.15*ease(271,288,display)*(1-ease(296,307,display))
    target[2]+=4.1*math.sin(math.pi*reach)
    flat=rot([0,0,-105])
    upright=R.from_matrix([[0,0,-1],[-1,0,0],[0,1,0]])
    return target,blend_rotation(flat,upright,ease(272,302,display))

def glass_finger(n,segment,base,cup,serving,closure,palm,reference):
    # Start with a loose open palm. The index leads the catch and the thumb opposes it.
    thumb='Thumb' in n
    flat=1-ease(0,.85,abs(palm.apply([0,0,1])[0]))
    shaft=unit(reference)
    if thumb:
        # A relaxed thumb leaves a mouth for the glass without pointing at the ceiling.
        handed=-1 if serving else 1
        receive=np.array([-.64,handed*(.35,.23,.12)[segment-1],-.54])
        shaft=unit(lerp(receive,shaft,flat if not serving else 0))
    else:
        shaft=unit(shaft+[0,0,-(.065,.28,.55)[segment-1]*(1-flat if not serving else 1.)])
    open_dir=palm.apply(shaft)
    if not serving:
        pad_z=(RAIL_Z+.96,RAIL_Z+.78,RAIL_Z+.69)[segment-1]
        if thumb:pad_z=(RAIL_Z+1.94,RAIL_Z+1.02,RAIL_Z+.70)[segment-1]
        settle=np.clip((pad_z-base[2])/np.linalg.norm(reference),-.50,.31)
        open_dir[2]=open_dir[2]*(1-flat)+settle*flat
    mounted=palm.apply(unit(reference))
    opened=align(mounted,open_dir)*palm
    if closure<=0:return opened
    radius=(5.48 if serving else 5.72) if not thumb else (5.95 if serving else 6.0)
    dx,dy=base[:2]-cup[:2]
    if thumb:
        angles=(162,181,199) if serving else (-87,-53,-28)
        angle=math.radians(angles[segment-1])
        z=cup[2]+((6.1,7.6,7.4) if serving else (8.25,8.0,7.6))[segment-1]
    else:
        # The chord between adjacent finger joints follows the outside of the tumbler.
        step=2*math.asin(min(.94,np.linalg.norm(reference)/(2*radius)))
        angle=math.atan2(dy,dx)+(1 if serving else -1)*step
        z=base[2]-.09
    tip=np.r_[cup[:2]+radius*np.array([math.cos(angle),math.sin(angle)]),z]
    swing=align(unit(open_dir),tip-base)
    return R.from_rotvec(swing.as_rotvec()*closure)*opened

def glass(t):
    return glass_at(t*24)
def bake(role,bones):
    ry=role=='Ryder';rows={};marks=[]
    ref={n:np.array(v[2][:3]) for n,v in bones.items()};rq={n:R.from_quat(v[2][3:7]) for n,v in bones.items()}
    for display,f in enumerate(action_frames):
        t=f/24
        breath=math.sin(1.62*t-.2)
        pour=service_at(f) if not ry else None
        if not ry:
            axis=np.array(pour['axis']);radial=np.array(pour['radial']);tangent=np.array(pour['tangent'])
            center=np.array(pour['center'])-[-8.,1183.,8.5];grip=ease(103,124,f)*(1-ease(188,203,f))
        g=glass(t);give=ease(8.77,9.45,t)
        gaze=(5+4*ease(.05,.64,t)-4*bell(t,3.95,.42)-14*ease(7.01,8.19,t)+13*ease(9.17,10.38,t))*(1 if ry else -1)
        support=ease(95,122,f)*(1-ease(250,266,f))
        torso=(-7-.9*breath-4*give) if ry else (3+.55*breath*(1-support)+2.2*ease(98,133,f)*(1-ease(245,267,f)))
        angles={'J_Bip_C_Hips':[torso*.32,0,0],'J_Bip_C_Spine':[torso*.38,0,math.sin(.65*t)*1.2],
            'J_Bip_C_Chest':[torso*.30,1.1*math.sin(.72*t),.8*math.sin(.7*t)],
            'J_Bip_C_Neck':[.4*gaze,0,.55*math.sin(.91*t)],'J_Bip_C_Head':[.6*gaze+2*bell(t,2.75,.22),1.4*math.sin(.88*t),2.4*math.sin(.7*t)-2]}
        for side,sgn in [('R',-1),('L',1)]:
            angles['J_Bip_'+side+'_Shoulder']=[0,-sgn*(1.8+1.5*bell(t,4.35,.6)),0]
        ws={};at={};goal={}
        def ik(n,mid,end,target,pole,delta):
            root=at[n];l1=np.linalg.norm(ref[mid]-ref[n]);l2=np.linalg.norm(ref[end]-ref[mid])
            ax=unit(target-root);distance=np.clip(np.linalg.norm(target-root),abs(l1-l2)+.01,l1+l2-.01)
            along=(l1*l1-l2*l2+distance**2)/(2*distance)
            elbow=root+ax*along+math.sqrt(max(0,l1*l1-along**2))*unit(pole-ax*(pole@ax))
            goal[n]=align(ref[mid]-ref[n],elbow-root)*rq[n]
            fore=align(ref[end]-ref[mid],root+ax*distance-elbow)
            if end.endswith('Hand'):
                direction=unit(root+ax*distance-elbow)
                rad=unit(ref[end.replace('Hand','Index1')]-ref[end.replace('Hand','Little1')])
                v=fore.apply(rad);w=delta.apply(rad)
                v=unit(v-direction*(v@direction));w=unit(w-direction*(w@direction))
                roll=math.atan2(direction@np.cross(v,w),v@w)
                if not ry:
                    # Let the wrist supply the last part of pronation as the bottle rolls.
                    # One continuous pronation arc. Computing a separate twist from
                    # projected finger axes was unstable near the upright bottle.
                    if end.startswith('J_Bip_R_'):
                        roll=math.radians(-12.-21.*pour['pitch']/117.)*grip
                    else:
                        roll=math.radians(11.)*ease(101,122,f)*(1-ease(251,277,display))
                else:roll*=.78
                fore=R.from_rotvec(direction*roll)*fore
            goal[mid]=fore*rq[mid];goal[end]=delta*rq[end]
        for n,(parent,local,wref,*unused) in bones.items():
            p=ws.get(parent,R.identity());s=np.array(bones[parent][2][7:]) if parent in ws else np.ones(3)
            a=np.array(local[:3]);q=R.from_quat(local[3:7])
            if n=='J_Bip_C_Hips':a+=p.inv().apply([0,9.,-5.2] if ry else [0,-2.6*ease(99,129,f)*(1-ease(238,263,f)),-.5])/s
            at[n]=at[parent]+p.apply(a*s) if parent in ws else a
            if n in angles:q=q*rq[n].inv()*rot(angles[n])*rq[n]
            for side in ('L','R'):
                pre='J_Bip_'+side+'_';sg=(1 if side=='L' else -1)*(1 if ry else -1);front=1 if ry else -1
                if n==pre+'UpperLeg':
                    target=np.array([sg*(16 if ry else 10),((22 if sg<0 else 15) if ry else (-2 if sg>0 else 3)),(37 if sg<0 else 34) if ry else ref[pre+'Foot'][2]])
                    ik(n,pre+'LowerLeg',pre+'Foot',target,np.array([sg*.15,front,.14]),rot([3*front,0,sg*4]))
                hold=ry and sg<0
                if n==pre+'UpperArm':
                    if ry:
                        if hold:
                            target,delta=receiver_wrist(g,display)
                        else:
                            target=np.array([19+1.3*breath,23+4*bell(t,2.1,.55),96+9*bell(t,2.3,.7)+.45*breath])
                            delta=rot([4,8,80])
                    else:
                        if sg<0:
                            target,delta=service_wrist(f,display)
                        else:
                            reach=ease(99,120,f)*(1-ease(192,217,f))
                            serving=np.array(pour['wrist'])-[-8,1183,0]
                            target=lerp([25.,-28.,132.],serving,reach)
                            relaxed=rot([-5,-8,-83])
                            grasp=R.from_matrix(np.column_stack((tangent,-axis,radial)))
                            delta=R.from_rotvec((grasp*relaxed.inv()).as_rotvec()*reach)*relaxed
                    if not ry:target[2]-=8.5
                    pole=np.array([sg*.89,-front*.53,-.9])
                    if not ry and sg<0:
                        # Keep the elbow behind and just outside the hand on the serving stroke.
                        pole=np.array([-.52,.82,-.54])
                    ik(n,pre+'LowerArm',pre+'Hand',target,pole,delta)
                if n.startswith(pre) and n[-1:] in '123' and any(d in n for d in ('Thumb','Index','Middle','Ring','Little')):
                    digit=int(n[-1]);child=n[:-1]+str(digit+1) if digit<3 else n+'_end'
                    if child not in ref:continue
                    if hold or (not ry and sg<0):
                        serving=not ry
                        if serving:
                            closure=ease(105,121,f)*(1-ease(248,256,display))
                            cup=push_mark(f)-[-8,1183,8.5]
                        else:
                            lag=next(i for tag,i in [('Index',0),('Middle',.8),('Ring',1.9),('Little',2.8),('Thumb',3.8)] if tag in n)
                            closure=ease(293+lag,304+lag,display)
                            cup=g-[0,969,0]
                            if 'Thumb' in n:
                                # Stay on the near wall while the last centimetres of slide play out.
                                cup=at[pre+'Hand']+np.array([6.45,8.5,-5.45])
                        palm=ws[pre+'Hand']*rq[pre+'Hand'].inv()
                        aim=glass_finger(n,digit,at[n],cup,serving,closure,palm,ref[child]-ref[n])
                        goal[n]=aim*rq[n]
                    else:
                        wrap=(ease(110,129,f)*(1-ease(179,199,f)) if sg>0 else ease(110,128,f)*(1-ease(211,221,f))) if not ry else 0
                        curl=(9+12*wrap if 'Thumb' in n else 17+3*fingers(t+digit)+32*wrap)
                        q=q*rq[n].inv()*rot([0,sg*curl,0])*rq[n]
                        if not ry and sg>0 and grip>0:
                            # Seat each phalanx around the barrel and oppose the thumb to the index.
                            vec=at[n]-center;angle=math.atan2(vec@tangent,vec@radial)
                            radius=3.85 if 'Thumb' in n else 4.05
                            length=np.linalg.norm(ref[child]-ref[n])
                            advance=2*math.asin(min(.92,length/(2*radius)))
                            thumb='Thumb' in n
                            angle+=(-1 if thumb else 1)*advance
                            axial=vec@axis+((1.35 if digit==1 else .25) if thumb else -.12)
                            tip=center+axial*axis+radius*(math.cos(angle)*radial+math.sin(angle)*tangent)
                            contact=align(ref[child]-ref[n],tip-at[n])*rq[n]
                            current=p*q
                            goal[n]=R.from_rotvec((contact*current.inv()).as_rotvec()*grip)*current
            if n in goal:q=p.inv()*goal[n]
            ws[n]=p*q;rows.setdefault(n,[]).append([*a,*q.as_quat(),*local[7:]])
        marks.append({k:at['J_Bip_'+k].tolist() for k in ('R_Hand','L_Hand','C_Head','C_Hips')})
    if not ry:
        # Grip poses are fixed in palm space. Targeting individual segments in world
        # space while approaching the prop can reverse the bend of a finger.
        for n,keys in rows.items():
            if not any(d in n for d in ('Thumb','Index','Middle','Ring','Little')) or n[-1:] not in '123':continue
            serving='_L_' in n
            rest=R.from_quat(keys[40][3:7]);closed=R.from_quat(keys[160][3:7])
            # Both props are held steadily at frame 160. The bottle and wrist share
            # one transform during the entire tilt, so the grip can travel with it.
            delta=(closed*rest.inv()).as_rotvec()
            for frame,(key,source) in enumerate(zip(keys,action_frames)):
                amount=(ease(103,121,source)*(1-ease(248,258,frame)) if serving
                        else ease(99,120,source)*(1-ease(191,211,source)))
                key[3:7]=(R.from_rotvec(delta*amount)*rest).as_quat().tolist()
    for n,vals in rows.items():
        if np.max(np.abs(np.array(vals)-vals[0]))<1e-7:rows[n]=vals[:1]
    face={'Fcl_EYE_Close':[ts.tolist(),np.maximum.reduce([bell(action_seconds,c,.077) for c in ((.45,3.72,7.42) if ry else (1.35,4.95,8.29))]).tolist()]}
    if role in ('Ryder','Bartender'):
        mouthfile='Ryder_Order_Mouth.json' if ry else 'KiKi_Reply_Mouth.json'
        audiofile=RYDER_RECORDING if ry else 'here_you_go_hun.mp3'
        cues=json.loads((S/mouthfile).read_text())['mouthCues']
        raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(S/audiofile),'-ac','1','-ar','24000','-f','f32le','-'])
        sig=sosfilt(butter(3,[130,3800],fs=24000,btype='bandpass',output='sos'),np.frombuffer(raw,'<f4'));dt=ts-(RYDER if ry else KIKI)/24
        shapes={'X':[0]*5,'A':[0]*5,'B':[.20,.48,0,.15,0],'C':[.49,.1,0,.55,0],'D':[.95,0,0,.04,.05],'E':[.13,0,.08,0,.86],'F':[.11,0,.8,0,.18],'G':[.14,.35,0,.25,0],'H':[.3,.26,0,.14,0]}
        def shape(t):return np.array(next((shapes[c['value']] for c in cues if c['start']<=t<c['end']),shapes['X']))
        level=[]
        for t in dt:
            c=round(t*24000)+280;win=sig[max(0,c-600):max(0,c+600)];level.append(np.sqrt(np.mean(win**2)) if len(win) else 0)
        level=np.clip(np.array(level)/np.percentile(np.array(level)[np.array(level)>0],85),0,1)**.56
        weights=np.array([(.18*shape(t-.018)+.65*shape(t+.006)+.17*shape(t+.034))*(.41+.59*a)*min(1,a/.14) for t,a in zip(dt,level)])
        for i,v in enumerate('AIUEO'):face['Fcl_MTH_'+v]=[ts.tolist(),weights[:,i].tolist()]
        face['Fcl_MTH_Fun']=[ts.tolist(),((.18*bell(action_seconds,9.9,.77)) if ry else (.21*bell(action_seconds,7.89,.84))).tolist()]
        face['Fcl_BRW_Surprised']=[ts.tolist(),((.15*bell(ts,1.1,.6)+.09*bell(ts,4.3,.45)) if ry else (.13*bell(action_seconds,6.27,.65))).tolist()]
    with gzip.open(S/(role+'.json.gz'),'wt') as fp:json.dump(dict(N=N,tracks=rows,face=face),fp,separators=(',',':'))
    print(role,marks[191])
if __name__=='__main__':
    bartender_only='--bartender-only' in sys.argv
    if not bartender_only:
        bake('Ryder',json.loads((club/'Chuck_exit_rig.json').read_text())['bones'])
    bake('Bartender',json.loads((club/'partner_rigs.json').read_text())['Sample3']['bones'])
    if not bartender_only:
        (S/'GlassPath.json').write_text(json.dumps([glass(t).tolist() for t in action_seconds]))
        (S/'ServicePath.json').write_text(json.dumps([service_at(f) for f in action_frames],separators=(',',':')))
