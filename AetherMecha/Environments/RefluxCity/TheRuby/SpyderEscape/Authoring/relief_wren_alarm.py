"""Wren's free-hand performance, in her own shoulder and head space."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R
from relief_survivor_motion import data,rig,make,fk,unit,ik,gate,save
from relief_refuge_gestures import chest,world,palm,relaxed_digits,phrase

def arms(sk,tr,part):
    n=len(tr['J_Bip_C_Head']);f=np.arange(n)
    exit=part=='Exit'
    center,basis=chest(sk,tr)
    alarm=(gate(f,60,93)*(1.-gate(f,111,151)) +
           .29*gate(f,348,377)) if exit else .42*gate(f,181,203)*(1.-gate(f,250,294)) if part=='Shelter' else 0.*f
    if exit:
        alarm=.32+.63*gate(f,2,33)-.16*gate(f,99,125)-.50*gate(f,132,164)+.56*gate(f,197,231)+.14*gate(f,340,376)
        support=.86*gate(f,22,61)*(1.-gate(f,94,131))
    elif part=='Shelter':
        alarm=.23*gate(f,5,39)+.72*gate(f,165,195)-.24*gate(f,238,284)
        support=.72*gate(f,180,210)*(1.-gate(f,245,291))
    else:
        support=0.*f
    # Breath, hesitation and the recoil play across shoulders before the wrists.
    from relief_survivor_motion import rotate
    recoil=gate(f,64,83)*(1.-gate(f,90,133)) if exit else 0.*f
    hold=gate(f,118,151) if exit else 0.*f
    for side in 'LR':
        sg=1 if side=='L' else -1
        # Fade into the authored offer. The left hand stays with Sera after contact.
        weight=1.-gate(f,121,152) if exit and side=='L' else np.ones(n)
        k='J_Bip_'+side+'_';wrist=k+'Hand';elbow=k+'LowerArm'
        rotate(sk,tr,k+'Shoulder',(0,1,0),-sg*(3.7*recoil+.9*np.sin(.077*f+.4))*weight)
        rotate(sk,tr,k+'Shoulder',(0,0,1),sg*2.3*recoil*weight)
        center,basis=chest(sk,tr)
        other='J_Bip_'+('R' if side=='L' else 'L')+'_Foot'
        p,q=fk(sk,tr,[other,'J_Bip_C_Hips','J_Bip_C_Head',wrist])
        stride=np.einsum('nji,nj->ni',basis,p[other]-p['J_Bip_C_Hips'])[:,1]
        stride=gaussian_filter1d(stride,1.4)
        pace=(1.-gate(f,30,47)+gate(f,208,239)*(1.-gate(f,338,366))) if exit else np.ones(n)
        arm_len=np.linalg.norm(p[elbow]-p[k+'UpperArm'],axis=1)+np.linalg.norm(p[wrist]-p[elbow],axis=1)
        # Keep the wrist near the side seam, with a little room for the skirt.
        # Stride comes from the opposite foot rather than a free-running oscillator.
        offsets=np.c_[sg*(15.3+.42*np.cos(f*.074)),4.9+pace*np.clip(.53*stride,-8.5,8.5),-arm_len+3.9+1.25*pace*np.abs(np.tanh(stride/14.))]
        # The unoccupied hand brushes the dress and draws back when the grille shifts.
        # Lead one side of the step with the elbow and allow the wrist to lag into the stop.
        wrist_lag=np.interp(f-3,f,stride)
        offsets[:,1]+=pace*(.29*wrist_lag)+1.6*np.sin(.073*f+(1.2 if sg>0 else -.5))
        offsets[:,0]+=sg*(1.4*np.tanh(wrist_lag/12.)*pace+.95*np.sin(.054*f+.46))
        if exit:
            check=gate(f,36,58)*(1.-gate(f,59,82))
            offsets+=np.c_[sg*(1.4*check+1.3*recoil),3.4*check+5.6*recoil,3.1*check+7.2*recoil]
        target=center+world(basis,offsets)
        cover=alarm if side=='R' else support
        head='J_Bip_C_Head';headspace=q[head]*R.from_quat(sk[head][2][3:7]).inv()
        # Keep the lips clear by a finger's breadth. The wrist approaches from
        # below the jaw, and only the index and middle fingers rise to the mouth.
        lip=p[head]+headspace.apply(np.array([0.,-8.6,119.9])-sk[head][2][:3])
        outward=unit(headspace.apply(np.broadcast_to([0.,-1.,0.],(n,3))))
        long=unit(headspace.apply(np.broadcast_to([sg*.56,-.02,.83],(n,3))))
        stop=lip+(5.3+.48*np.sin(f*.108+.3))[:,None]*outward-long*9.8
        stop+=world(basis,np.c_[sg*(1.15+.48*np.sin(f*.061)),.3*np.cos(f*.09),.72*np.sin(f*.085)])
        if side=='L':
            stop+=world(basis,[4.9,2.6,-4.6])
        target=(1.-cover[:,None])*target+cover[:,None]*stop
        target+=world(basis,np.c_[sg*1.5*np.sin(np.pi*cover),6.5*np.sin(np.pi*cover),0.*cover])
        pole=world(basis,np.c_[sg*(6.+2.3*cover),-10.+11.*cover,-22.-3.*cover])
        ik(sk,tr,side,target,pole,weight)
        p,_=fk(sk,tr,[wrist])
        hanging=unit(p[wrist]-p[elbow]+world(basis,[0.,.1,-2.3]))
        heading=unit(hanging*(1-cover[:,None])+long*cover[:,None])
        inner=unit(world(basis,[-sg,-.13,.03])*(1-cover[:,None])-outward*cover[:,None])
        palm(sk,tr,side,heading,inner,weight)
        tuck=gate(f,43,62)*(1.-gate(f,63,86)) if exit else 0.*f
        seek=gate(f,112,131)*(1.-gate(f,137,159)) if exit else 0.*f
        tension=.17+.27*alarm+.24*pace*np.tanh(wrist_lag/11.)+.50*tuck-.19*seek
        if side=='R':
            tension+=.20*np.sin(.093*f-.7)+.075*np.sin(.16*f+.4)
        relaxed_digits(sk,tr,side,f,tension,.78*cover+.19*seek,weight)
        if side=='R':
            # Let the last two fingers remain curled below the lip.
            for digit in ('Little','Ring'):
                for seg,degrees in enumerate((8.,12.,6.),1):
                    bone=k+digit+str(seg);raw=sk[k+digit+'2'][2][:3];base=sk[k+digit+'1'][2][:3]
                    flex=R.from_quat(sk[bone][2][3:7]).inv().apply(unit(np.cross(np.subtract(raw,base),[0,0,-1.])))
                    tr[bone][:,3:7]=(R.from_quat(tr[bone][:,3:7])*R.from_rotvec(np.deg2rad(cover*degrees)[:,None]*flex)).as_quat()

def generate():
    sk=rig('Sample2')
    for part,source,n in [('Exit','SoloThreshold8',409),('Shelter','RefugeShift8',361),('Crowd','VR_Resident8',721)]:
        rows=data(source);tr=make(sk,rows.get('tracks',rows),n)
        arms(sk,tr,part)
        from relief_wren_skirt_clearance import fit
        fit(sk,tr,part)
        from relief_wren_forearm import fit as align_forearms
        align_forearms(sk,tr,part)
        save('WrenAlarm'+part,{k:v for k,v in tr.items() if k.startswith(('J_Bip_R_','J_Bip_L_')) and k.split('_')[-1].startswith(('Shoulder','UpperArm','LowerArm','Hand','Thumb','Index','Middle','Ring','Little'))})
if __name__=='__main__':generate()

