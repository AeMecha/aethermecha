"""Lay the four fingers around the rail and oppose the thumb on its near side.
All measurements are in the passenger skeleton's centimetre coordinate system.
"""
CENTER=(-21.55,24.85)
RADIUS=1.48
WRIST=(-24.15,18.85,115.4)
def wrap_hand(ref,fk,replace,tile,unit):
    import numpy as np
    from scipy.spatial.transform import Rotation as Rot
    from scipy.optimize import least_squares
    origin=np.array(CENTER)
    def place(b,ch,d):
        # Swing each already posed joint into position with its inherited finger roll.
        pos,old=fk(b); along=unit(fk(ch)[0][0]-pos[0]); end=unit(d)
        q=Rot.from_quat(unit(np.r_[np.cross(along,end),1+along@end]))
        replace(b,q*old)
    for digit in ('Index','Middle','Ring','Little','Thumb'):
        chain=['J_Bip_R_'+digit+k for k in ('1','2','3','3_end')]
        start=fk(chain[0])[0][0].copy()
        lengths=[np.linalg.norm(fk(b)[0][0]-fk(c)[0][0]) for b,c in zip(chain,chain[1:])]
        thumb=digit=='Thumb'
        if thumb:
            # The thumb comes from the other side of the palm and closes toward the index.
            zdist=np.array([-.30,-.26,-.20])
            seed=np.array([.22,1.12,1.90])
        else:
            zdist=np.array([-.07,-.08,-.05])
            seed=np.array([.98,-.05,-1.03])
        def geometry(angles):
            directions=np.column_stack((np.cos(angles)*np.sqrt(1-zdist*zdist),np.sin(angles)*np.sqrt(1-zdist*zdist),zdist))
            return directions,np.vstack((start,start+np.cumsum(directions*np.array(lengths)[:,None],axis=0)))
        def residual(a):
            _,ps=geometry(a);s=ps[:-1,:2]-origin;d=np.diff(ps[:,:2],axis=0)
            along=np.clip(-np.sum(s*d,axis=1)/np.sum(d*d,axis=1),0,1)
            nearest=np.linalg.norm(s+along[:,None]*d,axis=1)
            desired=RADIUS+np.array([.71,.58,.47])
            # At the thumb base leave more space for the fleshy thenar pad.
            target=origin+([1.55,1.65] if thumb else [1.90,-1.18])
            return np.r_[np.maximum(0,desired-nearest)*14,(nearest-desired)*[1.3,1.25,1.1],(ps[-1,:2]-target)*.63,(a-seed)*.25]
        bounds=([-.7,.25,1.0],[.85,1.9,2.9]) if thumb else ([.25,-.58,-1.74],[1.55,.63,-.37])
        angles=least_squares(residual,seed,bounds=bounds).x
        dirs,ps=geometry(angles)
        for b,c,d in zip(chain,chain[1:],dirs):place(b,c,d)
        print('Rail contact',digit,np.round(ps[:,:2]-origin,2).tolist())

