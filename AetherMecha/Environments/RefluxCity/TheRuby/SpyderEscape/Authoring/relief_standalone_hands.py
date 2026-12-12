"""Performance pickups for the keeper's farewell and the walk from the inspection bay."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_survivor_motion import data,rig,make,fk,unit,axes,mix,gate,ik,weighted,save,toward
from relief_exit_blocking import position

def orient(sk,tr,side,long,width,weight):
    k='J_Bip_'+side+'_';h=k+'Hand';m=k+'Middle1';i=k+'Index1';l=k+'Little1'
    p,q=fk(sk,tr,[m,i,l])
    turn=R.from_matrix(axes(long,width)@axes(p[m]-p[h],p[i]-p[l]).transpose(0,2,1))
    weighted(sk,tr,h,turn*q[h],weight)
    return turn

def fingers(sk,tr,side,grasp,breath,stress=0,phrasing=None):
    k='J_Bip_'+side+'_'
    for j,d in enumerate(('Index','Middle','Ring','Little','Thumb')):
        for seg in (1,2,3):
            b=k+d+str(seg)
            delta=np.array(sk[k+d+'2'][2][:3])-sk[k+d+'1'][2][:3]
            toward_palm=np.array([0.,0.,-1.]) if d!='Thumb' else unit(np.array(sk[k+'Middle1'][2][:3])-sk[b][2][:3])
            axis=unit(np.cross(delta,toward_palm));axis=R.from_quat(sk[b][2][3:7]).inv().apply(axis)
            rest=[6,10,8] if d!='Thumb' else [7,12,7]
            full=([23,40,22] if d!='Thumb' else [14,20,13])
            angle=rest[seg-1]+j*(1.9 if d!='Thumb' else 0)+grasp*(full[seg-1]+j*2.1)+breath*(1+.22*j)+stress*(3+j)
            if phrasing is not None:
                angle+=phrasing(d,j,seg)
            tr[b][:,3:7]=(R.from_quat(sk[b][1][3:7])*R.from_rotvec(np.deg2rad(angle)[:,None]*axis)).as_quat()

def threshold(i):
    sk=rig('Sample2' if i==8 else 'Sample3');f=np.arange(409);child=i==8
    tr=make(sk,data('Threshold'+str(i)),len(f));world=np.array([position(i,n/24) for n in f]);other=np.array([position(17-i,n/24) for n in f])
    walk=gate(f,215,240)*(1-gate(f,335,356));step=np.sin((world[:,1]-3770)*.053)
    # Base arm carriage and individual finger phrasing precede the fitted handhold.
    anchor=(world+other)/2;anchor[:,0]+=.92*walk*step;anchor[:,1]+=27+1.7*walk*step
    anchor[:,2]=88.5+1.15*walk*step+1.2*gate(f,352,371)
    accepted=gate(f,149 if child else 113,185 if child else 153)
    alarm=gate(f,354,372);startle=gate(f,56,77)*(1-gate(f,108,142))
    for side in 'LR':
        held=side==('L' if child else 'R');k='J_Bip_'+side+'_';sg=1 if side=='L' else -1
        arm,el,h,m=[k+n for n in ('UpperArm','LowerArm','Hand','Middle1')]
        p,q=fk(sk,tr,[m]);a=p[arm]
        # Slight forward carriage clears the moving skirt without lifting the elbows.
        motion=np.sin(f*.067+i*.72)*(.9+1.6*walk)
        loose=a+np.stack([sg*(10+motion*.28),14+motion,(-29 if child else -37)+motion*.23],1)
        if not held:
            pace=(world[:,1]-3770.)*(2*np.pi/(70 if child else 96))+(2.8 if child else .4)
            swing=np.sin(pace)
            loose+=walk[:,None]*np.stack([sg*.85*np.cos(pace), (4.1 if child else 5.7)*swing, .95*(1.-np.cos(pace))],1)
        if child:
            # Keep the elbows close as she enters; her outside hand gathers toward her ribs.
            loose[:,0]-=sg*(2.8 if held else 4.)
            loose[:,1]+=1.4 if held else 2.5
        if child and not held:loose+=startle[:,None]*np.array([3.,7.,10.])
        if child and held:loose+=startle[:,None]*np.array([-4.,6.,9.])
        ik(sk,tr,side,loose,[sg*16,-18,-21],np.ones(len(f)))
        p,q=fk(sk,tr,[m]);forward=unit(.64*unit(p[h]-p[el])+np.array([sg*.05,.045,-.46]))
        orient(sk,tr,side,forward,np.broadcast_to([0,1.,.12],forward.shape),np.ones(len(f)))
        blend=accepted if held else 0*f
        curl=gate(f,178 if child else 184,201 if child else 207) if held else 0*f
        def phrasing(d,j,seg):
            onset=[0,2,5,8,4][j]+1.8*(seg-1)
            env=(1-gate(f,125,146)) if held else np.ones_like(f)
            settle=gate(f,36+onset,54+onset)*(1-gate(f,63+onset,91+onset))
            release=gate(f,105+onset,122+onset)*(1-gate(f,129+onset,151+onset))
            stride=np.sin(f*.061+onset*.11+i)*(.8+1.9*walk)
            return env*(settle*(5+2*j)-release*(2+j)+stride)*(.65 if seg==3 else 1)
        fingers(sk,tr,side,curl*(.26 if child else .40)+(.26+.26*startle if child else .12),np.sin(f*.081+i*.43),alarm*curl,phrasing)
        if not held:continue
        p,q=fk(sk,tr,[m,k+'Index1',k+'Little1'])
        long=np.broadcast_to([.75,.65,-.10] if child else [-.65,.75,-.10],forward.shape)
        width=np.broadcast_to([-.65,.74,.08] if child else [-.75,-.65,.10],forward.shape)
        rot=R.from_matrix(axes(long,width)@axes(p[m]-p[h],p[k+'Index1']-p[k+'Little1']).transpose(0,2,1))
        ori=rot*q[h]
        offset=np.array([-.2,2.,1.85] if child else [.25,0,-.25])
        goal=anchor-world+offset-.65*rot.apply(p[m]-p[h])
        if child:
            lift=gate(f,144,164)*(1-gate(f,165,186));goal+=lift[:,None]*[0,12,27]
            pause=gate(f,138,159)*(1-gate(f,167,185));goal+=pause[:,None]*[-8,1,-1.5]
        ik(sk,tr,side,goal,[sg*4,-17,-7],blend);weighted(sk,tr,h,ori,blend)
    save('SoloThreshold'+str(i),tr)

def opening_listener():
    sk=rig('Sample4');source=data('VR_Resident7')['tracks']
    n=max(len(v) for v in source.values());tr=make(sk,source,n);f=np.arange(n)
    from relief_refuge_gestures import chest,world,palm,relaxed_digits,phrase
    take=1.-gate(f,38,58)
    center,basis=chest(sk,tr)
    # Her near hand lifts on the inhale. The other hand opens on the sound,
    # then draws inward as she locates it. Wrists trail the elbows by three frames.
    for side in 'LR':
        k='J_Bip_'+side+'_';h=k+'Hand';el=k+'LowerArm'
        right=side=='R';sg=-1 if right else 1
        if right:
            cues=[(0,[-16,10,-39]),(9,[-16,11,-38]),(16,[-17,15,-34]),(23,[-14,20,-23]),(30,[-9,20,-17]),(38,[-8,18,-18]),(51,[-15,13,-31])]
        else:
            cues=[(0,[16,8,-40]),(11,[17,9,-39]),(18,[18,11,-38]),(25,[19,16,-34]),(31,[18,17,-32]),(39,[15,14,-32]),(54,[16,9,-38])]
        offset=phrase(f,cues);ik(sk,tr,side,center+world(basis,offset),world(basis,[sg*9,-6,-20]),take)
        pp,_=fk(sk,tr,[h]);lift=gate(f,16 if right else 21,32 if right else 36)
        heading=unit(unit(pp[h]-pp[el])*(1.-.41*lift[:,None])+world(basis,(-sg*.38,.16,.63))*.50*lift[:,None])
        inward=world(basis,np.c_[-sg*(.89-.42*lift),-.15-.55*lift,.05+.18*lift])
        palm(sk,tr,side,heading,inward,take)
        grip=phrase(f,[(0,.20),(10,.29),(18,.49),(24,-.20),(32,.05),(40,.62),(55,.23)])
        advance=gate(f,15 if right else 18,25 if right else 30)*(1-gate(f,31,43))
        relaxed_digits(sk,tr,side,f,grip,advance,take)
    save('SoloOpeningListener',{b:v for b,v in tr.items() if b.startswith(('J_Bip_L_','J_Bip_R_'))})

def farewell():
    sk=rig('Sample3');source=data('VR_Resident9')['tracks'];count=max(len(v) for v in source.values());tr=make(sk,source,count);f=np.arange(count)
    amount=gate(f,604,623)*(1-gate(f,700,716));fall=gate(f,648,690)
    for side in 'LR':
        k='J_Bip_'+side+'_';h=k+'Hand';el=k+'LowerArm';upper=k+'UpperArm'
        p,q=fk(sk,tr,[h])
        if side=='L':
            # An open reach, then the elbow drops, followed by the wrist and fingertips.
            release=gate(f,650,691)
            hang=gate(f,677,692)*(1.-gate(f,692,705))
            arc=np.sin(np.pi*release)
            search=gate(f,623,638)*(1.-gate(f,642,657))
            target=p[upper]+np.stack([7.+5*release+1.8*arc,32.-20*release+3.8*arc+2.3*search,
                                      -6.-28*release+2.2*search-1.3*hang],1)
            ik(sk,tr,side,target,[14,-9,-27],amount)
            p,q=fk(sk,tr,[h]);forward=unit(.76*unit(p[h]-p[el])+np.array([0.,.15,-.095])-gate(f,661,695)[:,None]*[0.,.12,.14])
            orient(sk,tr,side,forward,unit(np.broadcast_to([-.67,.2,.72],forward.shape)+fall[:,None]*[.34,.52,-.35]),amount)
        prev={n:v[:,3:7].copy() for n,v in tr.items() if n.startswith(k)}
        def part(d,j,seg):
            # Outer fingers fold before the index. The last joint rolls in after the knuckle.
            lead=[8,3,-3,-6,12][j]+(seg-1)*3
            relax=gate(f,681+lead/2,699+lead/2)
            catch=gate(f,658+lead,672+lead)*(1-gate(f,674+lead,685+lead))
            return ((27 if seg==2 else 20)*gate(f,653+lead,685+lead)
                    -(8 if d in ('Little','Ring') else 14)*relax+5*catch
                    +2.1*np.sin((f-620)*.083-j*.83-seg*.21))*(1 if side=='L' else .45)
        fingers(sk,tr,side,.075+.20*gate(f,664,694),np.sin(f*.065),0,part)
        for n,old in prev.items():tr[n][:,3:7]=mix(old,tr[n][:,3:7],amount)
    # The first 25 seconds remain on the originally approved capture.
    save('SoloFarewell',{n:v for n,v in tr.items() if n in source or n.startswith('J_Bip_L_') or n.startswith('J_Bip_R_')})

def sleeve_touch():
    # The remembered contact is a brush with the first two fingertips, then the thumb folds back.
    # Keep the original shoulders, timing, and pose of the arm being touched.
    sk=rig('Sample3');base=data('RefugeBase');base.update(data('RefugeSleeve'))
    tr=make(sk,base,361);f=np.arange(361)+720;changed=[]
    for side in 'LR':
        k='J_Bip_'+side+'_'
        for j,d in enumerate(('Index','Middle','Ring','Little','Thumb')):
            for seg in (1,2,3):
                b=k+d+str(seg)
                direction=np.array(sk[k+d+'2'][2][:3])-sk[k+d+'1'][2][:3]
                inward=np.array([0.,0.,-1.]) if d!='Thumb' else unit(np.array(sk[k+'Middle1'][2][:3])-sk[b][2][:3])
                axis=R.from_quat(sk[b][2][3:7]).inv().apply(unit(np.cross(direction,inward)))
                wait=[5,2,0,-3,9][j]+2*(seg-1)
                recoil=gate(f,901+wait,913+wait)*(1-gate(f,928+wait,954+wait))
                offer=gate(f,953+wait,982+wait)*(1-gate(f,985+wait,1008+wait))
                touch=gate(f,1003+wait,1021+wait)
                after=gate(f,1031+wait,1049+wait)*(1-gate(f,1054+wait,1077+wait))
                angle=[9,12,16,18,10][j]*recoil-[4,5,5,4,2][j]*offer
                angle+=([9,14,20,25,16][j]*touch+[3,7,-6,-8,-5][j]*after) if side=='R' else (9+j*2)*np.sin((f-969-wait)*.053)*gate(f,953,982)
                angle*= [1.,.76,.47][seg-1]
                if side=='R' and d in ('Ring','Little','Thumb'):
                    # The index feels for the cuff. The two outside fingers stay
                    # cupped, then ease a little as she recognizes the fabric.
                    fold=gate(f,950+wait,988+wait)*(1.-.24*gate(f,1027+wait,1064+wait))
                    curve={'Ring':(12,22,12),'Little':(19,29,16),'Thumb':(2,5,8)}[d]
                    if d=='Little':fold*=1.-gate(f,994,1011)
                    angle+=curve[seg-1]*fold
                tr[b][:,3:7]=(R.from_quat(tr[b][:,3:7])*R.from_rotvec(np.deg2rad(angle)[:,None]*axis)).as_quat()
                changed.append(b)
    side='R';k='J_Bip_R_';h=k+'Hand';ch=k+'LowerArm';p,q=fk(sk,tr,[h])
    reach=gate(f,970,1009);hold=gate(f,1013,1036);glide=hold*(1-gate(f,1057,1077))
    goal=p[h]+np.stack([2.3*reach+.48*glide,2.4*reach+1.22*glide,-1.37*glide],axis=1)
    # Contact trim measured from the final posed sleeve and fingertip meshes, in centimetres.
    from pathlib import Path
    import json
    fit=Path(__file__).resolve().parents[1]/'Source/Relief/SoloSleeveFit.json'
    if fit.exists():goal[240:]+=np.asarray(json.loads(fit.read_text()))
    # The hand travels around the jacket before the first fingertip meets the cuff.
    arc=gate(f,951,976)*(1.-gate(f,978,1003))
    goal+=arc[:,None]*[-2.1,3.5,1.2]
    ik(sk,tr,side,goal,[-22,9,-31],np.maximum(reach,arc))
    weighted(sk,tr,h,q[h],np.ones(len(f)))
    # Let the elbow lead the lift. Preserve the fingertip contact and the wrist
    # position while turning the forearm underneath it as the hand settles.
    palm=k+'Middle1'
    posed,orientations=fk(sk,tr,[palm])
    shoulder,elbow,wrist=(posed[k+n] for n in ('UpperArm','LowerArm','Hand'))
    axis=unit(wrist-shoulder)
    def radial(v):return v-axis*np.sum(v*axis,axis=1)[:,None]
    original=radial(elbow-shoulder)
    wanted=radial(wrist-shoulder-unit(posed[palm]-wrist)*np.linalg.norm(wrist-elbow,axis=1)[:,None])
    flow=.82*gate(f,963,995)
    pole=unit(unit(original)*(1.-flow[:,None])+unit(wanted)*flow[:,None])
    ik(sk,tr,side,wrist,pole,np.ones(len(f)))
    weighted(sk,tr,h,orientations[h],np.ones(len(f)))
    from relief_refuge_gestures import touch_sleeve
    changed.extend(touch_sleeve(sk,tr,f))
    save('SoloSleeveContact',{b:tr[b] for b in changed})

if __name__=='__main__':
    from relief_grip_performance import perform
    opening_listener();threshold(8);threshold(9);perform();farewell();sleeve_touch()
