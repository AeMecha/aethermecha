"""Transfer the saved forest take to the floor using its original 193 samples and bone rotations."""
from pathlib import Path
import json,gzip
import numpy as np
from scipy.spatial.transform import Rotation as R

S=Path(__file__).resolve().parents[1]/'Source'
D=S/'HouseMotion'
rigs=json.loads((S/'partner_rigs.json').read_text())
clip=json.load(gzip.open(S/'A_FireDance.json.gz','rt'))
count=clip['N'];bones=rigs['Lhaeira']['bones']
def fk(bones,tracks):
    pos,rot={},{}
    for n,(p,ref,world) in bones.items():
        v=np.broadcast_to(tracks.get(n,[ref]),(count,10))
        q=R.from_quat(v[:,3:7])
        rot[n]=rot[p]*q if p in rot else q
        pos[n]=pos[p]+rot[p].apply(v[:,:3]*bones[p][2][7:10]) if p in pos else v[:,:3]
    return pos,rot

def safe(v):return v/max(1.e-10,np.linalg.norm(v))
def alignment(before,after):
    a,b=safe(before),safe(after)
    return R.from_quat(np.r_[np.cross(a,b),1+np.dot(a,b)])
def mapped(n):
    if n.startswith('J_Bip_'):return n if n in bones else None
    core={'Bip01-Pelvis':'Hips','Bip01-Spine':'Spine','Bip01-Spine1':'Chest','Bip01-Spine2':'UpperChest','Bip01-Neck':'Neck','Bip01-Head':'Head'}
    if n in core:return 'J_Bip_C_'+core[n]
    parts=n.split('-')
    if len(parts)!=3 or parts[1] not in ('L','R'):return None
    key=parts[2];labels={'Clavicle':'Shoulder','UpperArm':'UpperArm','Forearm':'LowerArm','Hand':'Hand','Thigh':'UpperLeg','Calf':'LowerLeg','Foot':'Foot','Toe0':'ToeBase'}
    if key.startswith('Finger'):
        digit=key[len('Finger'):]
        if digit and digit[0] in '01234':
            labels[key]=['Thumb','Index','Middle','Ring','Little'][int(digit[0])]+str(int(digit[1:] or 0)+1)
    return 'J_Bip_'+parts[1]+'_'+labels[key] if key in labels else None

def transfer(rig, source_key='Lhaeira', source_data=clip, prefix='A_Ruby_FireDance', source_asset='A_FireDance'):
    bones=rigs[source_key]['bones']
    assert source_data['N']==count
    source_pos,source_rot=fk(bones,source_data['tracks'])
    dst=rigs[rig]['bones'];house=rig=='House'
    facing=R.identity() if house==(source_key in ('Lhaeira','House')) else R.from_euler('z',180,degrees=True)
    dest_names={mapped(n):n for n in dst if mapped(n) in bones}
    hip='J_Bip_C_Hips';sole='J_Bip_L_Foot'
    def rest(table,n):return np.array(table[n][2][:3])
    def dof(table,n):return R.from_quat(table[n][2][3:7])
    ratio=(rest(dst,dest_names[hip])[2]-rest(dst,dest_names[sole])[2])/(rest(bones,hip)[2]-rest(bones,sole)[2])
    position,rotation,tracks={},{},{}
    for n,(parent,ref,world) in dst.items():
        m=mapped(n);q=R.from_quat(np.tile(ref[3:7],(count,1)))
        l=np.tile(ref[:3],(count,1))
        par=rotation.get(parent,R.identity())
        if m in bones:
            neutral=dof(dst,n)
            # Normalize each limb's bind direction before transferring rotation. House has an A-pose.
            side=m.split('_')[2];part=m.split('_')[-1]
            child={'UpperArm':'LowerArm','LowerArm':'Hand','Hand':'Middle1','UpperLeg':'LowerLeg','LowerLeg':'Foot'}.get(part)
            if child:
                c='J_Bip_'+side+'_'+child;t=dest_names[c]
                v=rest(dst,t)-rest(dst,n);w=facing.apply(rest(bones,c)-rest(bones,m))
                cal=alignment(v,w)
                if part=='Hand':
                    def palm(table,lookup):
                        knuckles=rest(table,lookup['J_Bip_'+side+'_Index1'])-rest(table,lookup['J_Bip_'+side+'_Little1'])
                        return knuckles
                    axis=safe(w)
                    a=cal.apply(palm(dst,dest_names));b=facing.apply(palm(bones,{x:x for x in bones}))
                    a=safe(a-axis*np.dot(a,axis));b=safe(b-axis*np.dot(b,axis))
                    cal=R.from_rotvec(axis*np.arctan2(np.dot(axis,np.cross(a,b)),np.dot(a,b)))*cal
                neutral=cal*neutral
            moved=facing*source_rot[m]*dof(bones,m).inv()*facing.inv()
            q=par.inv()*moved*neutral
            if m==hip:
                want=rest(dst,n)+facing.apply(source_pos[m]-rest(bones,m))*ratio
                l=par.inv().apply(want-position[parent])/dst[parent][2][7:10]
        rotation[n]=par*q
        position[n]=position[parent]+par.apply(l*dst[parent][2][7:10]) if parent in dst else l
        quat=q.as_quat();quat*=np.r_[1,np.cumprod(np.where((quat[:-1]*quat[1:]).sum(1)<0,-1,1))][:,None]
        values=np.c_[l,quat,np.tile(ref[7:10],(count,1))]
        tracks[n]=(values[:1] if np.max(abs(values-values[0]))<1.e-7 else values).round(8).tolist()
    name=prefix+'_'+rig
    with gzip.open(D/(name+'.json.gz'),'wt') as file:json.dump(dict(N=count,sk=rigs[rig]['sk'],source=source_asset,tracks=tracks),file,separators=(',',':'))
    parts=[n for n in dst if mapped(n) and mapped(n).split('_')[-1]!='end']
    all_points=np.stack([position[n] for n in parts])
    radius=float(np.linalg.norm(all_points[:,:,:2],axis=2).max())
    front=float((all_points[:,:,1]*(1 if house else -1)).max())
    return dict(clip=name,radius=round(radius+3,3),front=round(front+2,3),frames=count,source_bones=len(dest_names))
if __name__=='__main__':
    data={k:transfer(k) for k in rigs if k!='Lhaeira'}
    (D/'cast_fire_dance.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data)
