"""Stagger the runner's hip, knee and boot reactions as the pack takes her weight."""
import numpy as np
from relief_survivor_motion import rig, data, make, rotate, fk, save

def impulse(f, peak, rise, release):
    width=np.where(f<peak,rise,release)
    return np.exp(-((f-peak)/width)**2)

def build():
    sk=rig('Sample3')
    n=721;f=np.arange(n);tr=make(sk,data('VR_Resident14')['tracks'],n)
    tracks={}
    for side,peaks,polarity in [('L',((394,1.),(405,.57),(418,.22)),1),
                                ('R',((400,.78),(410,.95),(420,.12)),-1)]:
        def pulse(lag):
            return sum(weight*impulse(f,peak+lag,2.4 if lag==0 else 3.1,4.4)
                       for peak,weight in peaks)
        for joint,axis,amount in (
                ('UpperLeg',(1,0,0),18.*pulse(0)),('UpperLeg',(0,0,1),9.*polarity*pulse(0)),
                ('LowerLeg',(1,0,0),-14.*pulse(1)),('LowerLeg',(0,0,1),4.*polarity*pulse(2)),
                ('Foot',(1,0,0),10.*pulse(2)-5.*pulse(5)),
                ('Foot',(0,1,0),polarity*(8.*pulse(2)-4.*pulse(5))),
                ('ToeBase',(1,0,0),4.*pulse(3))):
            bone='J_Bip_'+side+'_'+joint
            before=tr[bone].copy()
            rotate(sk,tr,bone,axis,amount)
            outside=(f<385)|(f>433)
            tr[bone][outside]=before[outside]
            tracks[bone]=tr[bone]
        pos,_=fk(sk,tr,['J_Bip_'+side+'_ToeBase'])
        z=pos['J_Bip_'+side+'_Foot'][392:423,2]
        print(side,'ankle range cm',round(z.min(),2),round(z.max(),2))
    save('LockNine_DragLegs',tracks)
if __name__=='__main__': build()
