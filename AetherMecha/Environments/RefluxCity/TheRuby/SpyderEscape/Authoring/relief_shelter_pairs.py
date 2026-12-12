"""Evacuees regroup on the landing after the shutter closes."""
# Fixed marks across the camera cut back inside, away from the children's passage.
MARKS={1:(-220,3152,15),15:(-150,3192,1),6:(89,3162,20),20:(34,3099,6),
       11:(267,3208,17),17:(197,3163,11),
       2:(-83,3438,4),4:(-18,3489,2),12:(115,3443,21),21:(177,3493,12)}
WOMEN=(2,4,12,21)
START,END=898,1488

def stage(body,root,key,asset):
    import math,unreal as u
    for i,(x,y,partner) in MARKS.items():
        b=next(v for n,v in root.items() if n.startswith('Night shift %02d |'%i))
        tx,ty,_=MARKS[partner]
        yaw=math.degrees(math.atan2(ty-y,tx-x))-90
        # The captured chests already turn 12–29 degrees toward their own left.
        yaw-=14 if i in (6,20) else 23
        ch=b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
        for channel,value in zip((ch[0],ch[1],ch[5]),(x,y,yaw)):
            for k in list(channel.get_keys()):
                if k.get_time().frame_number.value>=START:channel.remove_key(k)
            if i in WOMEN:
                # Her evacuation continues through the gate before the exterior cut.
                last=next((k for k in reversed(channel.get_keys()) if k.get_time().frame_number.value<START),None)
                if last:key(channel,START-1,last.get_value())
            key(channel,START,value);key(channel,END-1,value)
        track=b.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        for sec in list(track.get_sections()):
            if sec.get_start_frame()>=START:track.remove_section(sec)
            elif sec.get_end_frame()>START:sec.set_end_frame(START)
        sec=track.add_section();sec.set_range(START,END);p=sec.params;p.animation=asset('A_LockNine_RefugePair'+str(i));sec.params=p

def generate():
    import numpy as np
    from relief_survivor_motion import data, make, fk, ik, rotate, save, gate, unit
    from relief_crowd_roles import miner_rig
    from relief_refuge_gestures import chest, world, palm, relaxed_digits
    sk,back=miner_rig();n=END-START;f=np.arange(n)
    for i in MARKS:
        src=(data('VR_Shift'+str(i))['tracks'] if i in WOMEN else data('RefugeShift'+str(i)));canonical={}
        for b in sk:
            if back.get(b,b) in src:
                arr=np.asarray(src[back.get(b,b)]);canonical[b]=arr[0 if i in WOMEN else min(275,len(arr)-1)]
        tr=make(sk,canonical,n)
        pair,reply=next((j,int(i==y)) for j,(x,y) in enumerate(((1,15),(6,20),(11,17),(2,4),(12,21))) if i in (x,y))
        def beat(lo,high,tail,end):
            return gate(f,lo,high)*(1.-gate(f,tail,end))
        delay=pair*13+reply*32
        first=beat(6+delay,32+delay,67+delay,108+delay)
        answer=beat(130+delay,162+delay,202+delay,244+delay)
        check=beat(257+delay,282+delay,316+delay,358+delay)
        guide=beat(372+delay,406+delay,452+delay,506+delay)
        settle=beat(492+delay,513+delay,546+delay,600+delay)
        breath=np.sin(f*.095+.8*i)
        listen=beat(30+delay,53+delay,103+delay,135+delay)+.8*check
        nod=beat(66+delay,78+delay,82+delay,94+delay)+.65*beat(190+delay,203+delay,206+delay,224+delay)
        active='R' if i in (1,20,11,2,21) else 'L'
        sign=1. if active=='L' else -1.
        for bone,axis,amount in [('C_Spine',(1,0,0),2.4*first-2.8*check+.5*breath),
            ('C_UpperChest',(0,0,1),sign*(5.*first-10.*guide+3.*answer)),
            ('C_Neck',(1,0,0),-3.*listen+3.*nod),('C_Head',(1,0,0),5.*nod-5.*check+.6*breath),
            ('C_Head',(0,0,1),sign*(4*answer-15*guide+8.*check+3.*settle))]:
            rotate(sk,tr,'J_Bip_'+bone,axis,amount)
        center,basis=chest(sk,tr)
        for side in 'LR':
            s=1 if side=='L' else -1;primary=side==active
            # Harlan checks on Ivo. Tomas shows his partner his wrist. 
            # Calder indicates the exit; Orin leans in before following his gaze.
            gesture=(first if not reply else answer)+.66*guide if primary else .40*listen+.32*settle
            own=answer if not reply else first
            point=guide if primary else 0*f
            if pair in (2,4) and primary:point=np.maximum(point,first*.8)
            if pair==3 and not primary:own=.9*own+.45*check
            wrist='J_Bip_'+side+'_Hand';p,_=fk(sk,tr,[wrist])
            rest=np.c_[s*(15.3+.65*breath),9.+.8*breath,-43.5+.58*breath]
            if primary:
                rest+=np.c_[s*(-1.7*gesture-7*own+7.*point),19*gesture+7*own+7*point,24.*gesture+19.*own+9.*point]
            else:
                rest+=np.c_[-s*(6.*gesture+4.*own),9.*gesture+5*own,23.*gesture+10.*own]
            pole=world(basis,[s*21.,-5.,-29.])
            ik(sk,tr,side,center+world(basis,rest),pole,np.ones(n))
            p,_=fk(sk,tr,[wrist]);heading=unit(p[wrist]-p['J_Bip_'+side+'_LowerArm']+world(basis,np.c_[0*f,2.7*gesture,2.1*gesture]))
            inner=unit(world(basis,np.c_[np.full(n,-s),.20+.25*gesture,.1+.55*gesture]))
            palm(sk,tr,side,heading,inner,np.ones(n))
            relaxed_digits(sk,tr,side,f,.20+.17*own+.12*breath-.14*gesture,.73*gesture,np.ones(n))
        save('RefugePair'+str(i),{back.get(b,b):v for b,v in tr.items() if back.get(b,b) in src})

if __name__=='__main__':generate()

