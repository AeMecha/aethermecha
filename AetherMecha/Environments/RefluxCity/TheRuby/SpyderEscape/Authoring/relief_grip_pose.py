"""Articulate the refuge handhold in each character's own unscaled wrist space."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from relief_survivor_motion import unit,rig
DIGITS=('Index','Middle','Ring','Little','Thumb')
class Hand:
    def __init__(self,who):
        self.sk=rig('Sample3' if who=='Sera' else 'Sample2')
        self.side='R' if who=='Sera' else 'L'
        k='J_Bip_'+self.side+'_';self.names=[[k+d+str(i) for i in (1,2,3)] for d in DIGITS]
        self.wrist=np.asarray(self.sk[k+'Hand'][2][:3])
        self.joints=np.array([[self.sk[b][2][:3] for b in row] for row in self.names])-self.wrist
        self.bind=R.from_quat([self.sk[b][2][3:7] for row in self.names for b in row])
        delta=unit(self.joints[:,1]-self.joints[:,0]);self.flex=unit(np.cross(delta,[0,0,-1.]))
        # Thumb opposition brings the pad across the web. Abduction and flexion remain separate.
        self.flex[4]=unit(np.cross(delta[4],unit(.44*unit(self.joints[1,0]-self.joints[4,0])+[0,0,-.86])))
        self.tips=self.joints[:,2]+(self.joints[:,2]-self.joints[:,1])*.94
    def solve(self,angles):
        a=np.asarray(angles).reshape(5,4);rest=self.joints
        mat=np.broadcast_to(np.eye(3),(5,3,3));pos=[];mats=[];local=[]
        for seg in range(3):
            p=rest[:,0] if seg==0 else p+np.einsum('nij,nj->ni',mat,rest[:,seg]-rest[:,seg-1])
            d=R.from_rotvec(self.flex*np.deg2rad(a[:,seg:seg+1]))
            if seg==0:d=R.from_rotvec(np.column_stack((a[:,3]*0,a[:,3]*0,np.deg2rad(a[:,3]))))*d
            mat=mat@d.as_matrix();pos.append(p);mats.append(mat);local.append(d.as_matrix())
        tip=p+np.einsum('nij,nj->ni',mat,self.tips-rest[:,2]);pos.append(tip)
        return np.stack(pos,axis=1),np.stack(mats,axis=1),np.stack(local,axis=1)
    def pose_tracks(self,angles):
        _,_,local=self.solve(angles);turn=self.bind.inv()*R.from_matrix(local.reshape(15,3,3))*self.bind
        rest=R.from_quat([self.sk[b][1][3:7] for row in self.names for b in row])
        return dict(zip([b for row in self.names for b in row],(rest*turn).as_quat()))
class Surface:
    def __init__(self,model,src):
        d=np.load(src);self.model=model
        fs=d['faces'][d['mat']==22];owner=d['names'][d['idx'][:,0]]
        k='J_Bip_'+model.side+'_'
        fs=fs[np.array([n.startswith(k) and n.split('_')[-1].startswith(('Hand','Thumb','Index','Middle','Ring','Little','LowerArm')) for n in owner])[fs].all(1)]
        v=(d['v']-model.wrist)
        fs=fs[(np.sign(model.joints[1,0,0])*v[fs,0]>-11).all(1)]
        ids=np.unique(fs);mp=np.zeros(len(v),int);mp[ids]=np.arange(len(ids));self.faces=mp[fs];self.points=v[ids]
        self.names=np.array([n.removeprefix(k) for n in owner[ids]])
        self.inf=[];idx=d['idx'][ids];weights=d['weights'][ids];ns=list(d['names'])
        for j,group in enumerate(model.names):
            for l,n in enumerate(group):
                indices,slots=np.where(idx==ns.index(n))
                if len(indices):self.inf.append((indices,weights[indices,slots,None],j,l,self.points[indices]-model.joints[j,l]))
        self.base=self.points.copy()
        for ids,wt,j,l,_ in self.inf:self.base[ids]-=wt*self.points[ids]
    def pose(self,angles):
        pts,mat,_=self.model.solve(angles);v=self.base.copy()
        for ids,w,j,l,local in self.inf:v[ids]+=w*(local@mat[j,l].T+pts[j,l])
        return v
def relative_rotation(values):
    # Parallel palms with the child's fingers crossing the adult's fingers from the ulnar side.
    base=R.from_rotvec(unit(np.array([.731,.682,0.]))*np.pi)
    return R.from_rotvec(np.deg2rad(values))*base

