"""Arm performances in the shelter. Positions are in centimetres in the actor's chest frame."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R

from relief_survivor_motion import make, data, fk, ik, unit, mix, rotate, weighted, axes


def phrase(f, cues):
    times, values = zip(*cues)
    spline = CubicSpline(times, values, bc_type='clamped')
    return spline(np.clip(f, times[0], times[-1]))


def ease(f, start, end):
    x = np.clip((f-start)/(end-start), 0., 1.)
    return x*x*x*(10.+x*(-15.+6.*x))


def chest(sk, tr):
    left, right = ('J_Bip_'+s+'_UpperArm' for s in 'LR')
    p, _ = fk(sk, tr, [left, right])
    across = unit(p[left]-p[right])
    front = unit(np.cross([0.,0.,1.], across))
    return (p[left]+p[right])*.5, np.stack((across, front, np.cross(across, front)), axis=2)


def world(basis, vectors):
    return np.einsum('nij,nj->ni', basis, np.broadcast_to(vectors,(len(basis),3)))


def palm(sk, tr, side, heading, inward, weight):
    k='J_Bip_'+side+'_'
    wrist, mid, index, little = [k+s for s in ('Hand','Middle1','Index1','Little1')]
    p,q=fk(sk,tr,[mid,index,little])
    lateral=np.cross(inward,heading)*(1 if side=='R' else -1)
    turn=R.from_matrix(axes(heading,lateral) @ axes(p[mid]-p[wrist],p[index]-p[little]).transpose(0,2,1))
    weighted(sk,tr,wrist,turn*q[wrist],weight)


def relaxed_digits(sk,tr,side,f,tension,lead,weight):
    """Fingers uncurl from the knuckles, with the thumb opposed across the palm."""
    k='J_Bip_'+side+'_'
    for j,digit in enumerate(('Index','Middle','Ring','Little','Thumb')):
        root=k+digit+'1'; second=k+digit+'2'
        delta=unit(np.subtract(sk[second][2][:3],sk[root][2][:3]))
        normal=np.array([0.,0.,-1.])
        if j==4:
            normal=unit(.45*unit(np.subtract(sk[k+'Middle1'][2][:3],sk[root][2][:3]))+[0.,0.,-.86])
        flex=unit(np.cross(delta,normal))
        for seg in range(3):
            b=k+digit+str(seg+1)
            delay=[2.,1.,0.,3.,4.][j]+seg*1.7
            grip=np.interp(f-delay,f,tension)
            release=np.interp(f-delay,f,lead)
            relax=([11.,14.,8.][seg]+j*[2.,3.,1.][seg]) if j<4 else [12.,15.,8.][seg]
            flexion=relax+grip*([16.,25.,15.][seg] if j<4 else [9.,14.,8.][seg])
            flexion-=release*([7.,9.,5.][seg] if j in (0,1) else [2.,3.,2.][seg])
            bind=R.from_quat(sk[b][2][3:7])
            turn=R.from_rotvec(np.deg2rad(flexion)[:,None]*flex)
            if seg==0:
                # A small fan closes as the hand cups. The outer edge moves last.
                spread=(1.-.6*grip)*[1.5,.7,-1.,-3.,6.][j]*(1 if side=='L' else -1)
                turn=R.from_rotvec(np.deg2rad(spread)[:,None]*np.array([0.,0.,1.]))*turn
            target=(R.from_quat(sk[b][1][3:7])*bind.inv()*turn*bind).as_quat()
            tr[b][:,3:7]=mix(tr[b][:,3:7],target,weight)


def before_offer(i,sk,tr):
    child=i==8
    f=np.arange(409)
    # Keep the precisely paired reach and finger contact from the accepted take.
    blend=1.-ease(f,139 if child else 117,174 if child else 153)
    capture=make(sk,{b:v[:409] for b,v in data('VR_Exit'+str(i))['tracks'].items()},len(f))
    _,capbasis=chest(sk,capture)
    for side in 'LR':
        sg=1 if side=='L' else -1
        inside=side==('L' if child else 'R')
        k='J_Bip_'+side+'_'
        arm,el,h=[k+s for s in ('UpperArm','LowerArm','Hand')]
        if child:
            # Right hand comes to the ribs while the left checks the dress at her hip.
            gather=phrase(f,[(0,.08),(21,0.),(39,.34),(59,.57),(78,.85),(93,1.),(111,.86),(128,.63),(149,.22),(170,.02)])
            attend=ease(f,96,138)
            rise=(3.3 if inside else 6.8)*gather
            local=([8.5,10.8,-30.] if inside else [-10.3,10.0,-30.])
            accent=([0.,5.1,8.] if inside else [8.,10.,19.])
            concern=(.27 if inside else .72)*gather
            walk=1.-ease(f,33,51)
        else:
            gather=phrase(f,[(0,.18),(28,.31),(49,.18),(80,.35),(100,.47),(121,.64),(144,.38),(163,.18)])
            attend=ease(f,81,127)
            rise=(3.8 if inside else 1.7)*gather
            local=([-9.7,11.5,-36.] if inside else [12.8,10.5,-36.])
            accent=([4.6,10.,9.] if inside else [-2.8,5.2,6.])
            concern=.28*gather
            walk=ease(f,8,23)*(1.-ease(f,90,116))
        rotate(sk,tr,k+'Shoulder',(0,1,0),-sg*rise*blend)
        rotate(sk,tr,k+'Shoulder',(0,0,1),sg*(2.3*gather+1.2*attend)*blend)
        _,basis=chest(sk,tr)
        cp,_=fk(sk,capture,[h])
        motion=np.einsum('nji,nj->ni',capbasis,cp[h]-cp[arm])
        motion=gaussian_filter1d(motion,1.75,axis=0,mode='nearest')
        # Carry the actual counter-swing and heel timing from the travelling take.
        swing=np.column_stack((.26*(motion[:,0]-np.median(motion[:40,0])),
                               .46*motion[:,1],.39*(motion[:,2]+(33 if child else 39))))
        offset=np.array(local)+gather[:,None]*accent+walk[:,None]*swing
        # The skirt flares toward the knee. Carry the returning hand around its side.
        returning=.5*(1.-np.tanh((motion[:,1]+1.)/8.))
        offset[:,0]+=sg*walk*returning*(5.8 if child else 3.8)
        offset[:,2]+=walk*returning*(3.2 if child else 1.9)
        if not child and inside:offset+=attend[:,None]*[2.5,4.3,3.5]
        if child and inside:offset+=attend[:,None]*[1.4,3.0,1.2]
        posed,_=fk(sk,tr,[h])
        pole=world(basis,[sg*5.,-10.,-16.])
        ik(sk,tr,side,posed[arm]+world(basis,offset),pole,blend)
        pos,_=fk(sk,tr,[h])
        heading=unit(.90*unit(pos[h]-pos[el])+world(basis,[0,.015,-.10]))
        inward=world(basis,np.column_stack((-sg*(1.-.57*gather),-.13-(.8 if child and not inside else .39)*gather,.08+0.*f)))
        palm(sk,tr,side,heading,inward,blend)
        relaxed_digits(sk,tr,side,f,.27+concern+.15*walk*np.tanh(motion[:,1]/13.),attend*(.70 if inside else .15),blend)


def touch_sleeve(sk,tr,f):
    right='J_Bip_R_';left='J_Bip_L_'
    h=right+'Hand'
    w=ease(f,921,947)
    center,basis=chest(sk,tr)
    lift=phrase(f,[(920,0.),(945,.08),(963,.34),(984,.68),(1006,.94),(1021,1.),(1048,.84),(1080,.72)])
    pull=phrase(f,[(920,0.),(948,0.),(970,.35),(998,.83),(1022,1.),(1041,.86),(1080,.73)])
    rotate(sk,tr,right+'Shoulder',(0,0,1),-4.6*lift*w)
    rotate(sk,tr,left+'Shoulder',(1,0,0),-1.6*pull*w)
    center,basis=chest(sk,tr)
    # Let the arm hang beside the seam of the dress. The wrist is a little
    # forward of the elbow, with only the small transfer of weight at contact.
    # She lets the cuff come a little forward to meet the opposite hand.
    # This gives the crossing forearm room over the sternum and the fitted dress.
    rest=np.column_stack((18.5+.5*pull,5.8+11.6*pull,-40.2+2.2*pull))
    goal=center+world(basis,rest)
    ik(sk,tr,'L',goal,world(basis,[4.,-6.,-17.]),w)
    p,_=fk(sk,tr,[left+'Hand'])
    palm(sk,tr,'L',unit(p[left+'Hand']-p[left+'LowerArm']),world(basis,[-.92,-.25,-.10]),w)
    relaxed_digits(sk,tr,'L',f,.46-.19*lift+.26*pull,.12*lift,w)

    tension=phrase(f,[(920,.46),(950,.58),(968,.36),(990,.14),(1008,.04),(1025,.30),(1044,.42),(1063,.31),(1080,.35)])
    relaxed_digits(sk,tr,'R',f,tension,.88*ease(f,962,1003),w)
    elbow=p[left+'LowerArm'];receiving=p[left+'Hand']-elbow
    axis=unit(receiving)
    normal=world(basis,[.39,1.,.04])
    normal=unit(normal-axis*(normal*axis).sum(1)[:,None])
    # Lead with the first two fingertips, then brush down the outside of the cuff.
    stroke=phrase(f,[(920,.18),(996,.18),(1014,.25),(1027,.45),(1040,.55),(1051,.53),(1065,.55),(1080,.57)])
    surface=elbow+(.22+.76*stroke)[:,None]*receiving
    # Pad-to-cloth clearance changes as the fingers travel from the full
    # upper sleeve down onto the narrower, tailored forearm.
    radius=phrase(f,[(920,5.25),(994,5.25),(1005,5.14),(1014,5.54),
                     (1021,5.09),(1029,4.29),(1038,4.07),(1048,4.11),
                     (1061,4.32),(1079,4.54)])
    # Slide lengthwise along the sleeve with the back of the hand facing camera.
    tangent=world(basis,unit(np.array([.96,.10,.12])))
    wrist0=phrase(f,[(920,[-11.,13.,-37.]),(941,[-11.6,10.9,-38.]),(954,[-12.8,12.3,-37.]),
                      (968,[-10.8,17.5,-32.6]),(984,[-4.5,22.,-24.]),(1004,[5.4,20.5,-21.]),
                      (1022,[6.,20.,-21.]),(1080,[6.,20.,-21.])])
    # Follow the skin-fitted sleeve as the fingers change from brushing its
    # front to resting around its side. Distances are in chest-space cm.
    contact_trim=phrase(f,[(920,[0,0,0]),(987,[0,0,0]),(996,[-.10,-.55,.09]),
                          (1007,[-.29,-.66,-.02]),(1019,[-.37,-1.12,.20]),
                          (1026,[-.20,-1.01,.21]),(1035,[.12,-.68,.43]),
                          (1043,[.18,-.41,.66]),(1054,[.06,-.19,.39]),
                          (1064,[.05,-.34,.60]),(1080,[.05,-.49,.94])])
    # The heel of the palm travels in a small arc ahead of the torso.
    wrist0[:,1]+=5.4*ease(f,947,973)*(1.-ease(f,1003,1022))
    target=center+world(basis,wrist0);approach=ease(f,968,1008)
    pole=world(basis,[-9.,9.,-20.])
    # Iterate wrist alignment with the fingertip target. The arm and palm follow
    # the approach in separate curves so the wrist stays in line with the forearm.
    src={k:v.copy() for k,v in tr.items() if k.startswith(right) and k in (right+'UpperArm',right+'LowerArm',h)}
    upper,_=fk(sk,tr,[right+'UpperArm'])
    for j in range(3):
        for b,v in src.items():tr[b][:]=v
        shoulder=upper[right+'UpperArm']
        reach_axis=unit(target-shoulder)
        desired=target-21.4*tangent-shoulder
        desired+=world(basis,[-4.2,13.0,1.])
        contact_pole=unit(desired-reach_axis*(reach_axis*desired).sum(1)[:,None])
        continuity=unit(pole)*(1.-approach[:,None])+contact_pole*approach[:,None]
        ik(sk,tr,'R',target,continuity,w)
        p,q=fk(sk,tr,[right+'Middle3',right+'Index3'])
        free=unit(p[h]-p[right+'LowerArm'])
        roll=ease(f,958,1006)
        direction=unit(free*(1-roll[:,None])+tangent*roll[:,None])
        initial=world(basis,[.97,-.15,.04])
        palm(sk,tr,'R',direction,unit(initial*(1-roll[:,None])-normal*roll[:,None]),w)
        p,q=fk(sk,tr,[right+'Middle3',right+'Index3'])
        pads=[]
        for digit in ('Middle','Index'):
            b=right+digit
            tip=p[b+'3']+.9*(p[b+'3']-p[b+'2'])
            pads.append(tip)
        rel=(pads[0]+pads[1])*.5-p[h]
        if j<2:
            settle=ease(f,1018,1051)
            # The palm follows the cloth as the receiving elbow settles.
            distance=radius-1.35*settle+phrase(f,[(920,0.),(1005,0.),(1018,-.19),(1025,.01),
                                                (1033,.26),(1049,.49),(1060,.39),(1080,.12)])
            target=(center+world(basis,wrist0))*(1-approach[:,None])+(surface+normal*distance[:,None]-rel+world(basis,contact_trim))*approach[:,None]
    return [n for n in tr if n.startswith((left,right)) and any(n.endswith(s) for s in ('Shoulder','UpperArm','LowerArm','Hand'))]

