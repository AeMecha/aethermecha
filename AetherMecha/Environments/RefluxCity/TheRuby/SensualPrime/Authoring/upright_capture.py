"""Pick a grounded footfall in CMU 85_03 and build one accent that rejoins projector 04."""
import gzip
import json
import c3d
import numpy as np
from scipy.ndimage import gaussian_filter1d
from cast_fire_dance import D, fk, mapped, rigs
from house_motion import canon_markers, fit, N, smooth

def capture():
    with (D/'Captures/85_03.c3d').open('rb') as stream:
        reader=c3d.Reader(stream)
        hz=reader.point_rate
        first=reader.first_frame
        labels=[s.strip().split(':')[-1] for s in reader.point_labels]
        points=np.stack([p[:,:4].copy() for _,p,_ in reader.read_frames()])
    times=np.arange(len(points))
    raw={}
    for i,label in enumerate(labels):
        v=points[:,i]
        good=(v[:,3]>=0)&np.any(v[:,:3]!=0,axis=1)
        raw[label]=gaussian_filter1d(np.column_stack([np.interp(times,times[good],v[good,j]) for j in range(3)]),3,axis=0)/10
    p=canon_markers(raw)
    pelvis=np.mean([raw[k] for k in ('LFWT','RFWT','LBWT','RBWT')],axis=0)
    # Look for a descending foot that actually settles, with arm motion around the plant.
    # Skip the standing calibration and the edges of the recording.
    choices=[]
    for side in 'LR':
        h=np.minimum(p[side+'heel'][:,0],p[side+'toe'][:,0])
        for t in np.where((h[:-1]>1.5)&(h[1:]<=1.5))[0]+1:
            if t<250 or t+460>=len(h) or np.max(h[t:t+8])>2.3:continue
            short=slice(t-64,t+450)
            if np.min(pelvis[short,2])<65 or np.min(raw['C7'][short,2])<94:continue
            swing=max(np.linalg.norm(p[s+'hand'][t+4]-p[s+'hand'][t-16]) for s in 'LR')
            hit=h[t-12]-h[t]
            choices.append((swing+1.6*hit,t,side))
    assert choices
    score,t,side=max(choices)
    # Source t corresponds to composite frame 83. Enter the capture 17 frames earlier.
    start=t-68
    stop=start+496
    at=np.linspace(start,stop,N)
    def resample(v):return np.column_stack([np.interp(at,times,c) for c in v.T])
    sample={k:resample(v) for k,v in p.items()}
    # Preserve the actual vertical weight change, including the preparation for contact.
    sample['pelvis_height']=resample(pelvis[:,2:3])
    return sample,dict(take='85_03',rate=float(hz),first_source_frame=int(start+first),
                       plant_source_frame=int(t+first),last_source_frame=int(stop+first),
                       foot=side,plant_clip_frame=83)

class Body:
    def __init__(self,source,rig):
        self.source=source
        head='Bip01-Head' if rig=='House' else 'J_Bip_C_Head'
        self.scale=rigs[rig]['bones'][head][2][2]/154.
        self.shift=source['shift'].copy()*self.scale
        self.shift[:,:2]=np.clip(self.shift[:,:2],-9,9)
        heights=source['pelvis_height'][:,0]
        self.shift[:,2]=np.clip((heights-np.percentile(heights,80))*self.scale,-17,3)-2
        self.feet={};self.lifts={};self.rolls={}
        for s,sign in [('L',1),('R',-1)]:
            ankle=(source[s+'ANK'][:,:2]+self.shift[:,:2])*self.scale
            # Keep left and right on their own side on the tightly packed club floor.
            self.feet[s]=np.c_[sign*np.clip(sign*ankle[:,0],4,32),np.clip(ankle[:,1],-26,29)]
            self.lifts[s]=np.maximum(0,np.minimum(source[s+'toe'][:,0],source[s+'heel'][:,0]))*self.scale
            self.rolls[s]=np.clip(.85*(source[s+'toe'][:,0]-source[s+'heel'][:,0]),-19,15)
    def torso(self,*args):pass
    def wrist(self,s,sign,base):
        v=self.source[s+'hand']*self.scale+self.shift
        return np.c_[sign*np.clip(sign*v[:,0],5,64),np.clip(v[:,1],-22,52),np.clip(v[:,2],-29,67)]

def load_clip(name):
    with gzip.open(D/(name+'.json.gz'),'rt') as stream:return json.load(stream)
def composite(rig,source):
    # Interpolate on the local skeleton, keeping both ends of the 8-second loop exactly native.
    original=load_clip('A_Ruby_Unit04_'+rig)
    raw,_=fit(rig,'Plant','CMU85',source,Body(source,rig))
    captured=load_clip(raw)
    frames=np.arange(original['N'])
    phase=np.clip((frames-66)/124,0,1)*(N-1)
    weight=(smooth(np.clip((frames-63)/19.,0,1))*smooth(np.clip((191-frames)/21.,0,1)))[:,None]
    tracks={}
    for b,rows in original['tracks'].items():
        base=np.broadcast_to(rows,(193,10))
        incoming=np.broadcast_to(captured['tracks'][b],(N,10))
        vals=np.column_stack([np.interp(phase,np.arange(N),c) for c in incoming.T])
        vals[:,3:7]*=np.where((base[:,3:7]*vals[:,3:7]).sum(1)<0,-1,1)[:,None]
        vals=(1-weight)*base+weight*vals
        vals[:,3:7]/=np.linalg.norm(vals[:,3:7],axis=1)[:,None]
        assert np.allclose(vals[[0,-1]],base[[0,-1]],atol=1e-6)
        tracks[b]=(vals[:1] if np.max(abs(vals-vals[0]))<1e-7 else vals).round(8).tolist()
    name='A_Ruby_UprightKick_'+rig
    with gzip.open(D/(name+'.json.gz'),'wt') as stream:
        json.dump(dict(N=193,sk=original['sk'],source='CMU 85_03 and projector 04',tracks=tracks),stream,separators=(',',':'))
    pos,_=fk(rigs[rig]['bones'],tracks)
    pts=np.stack([v for b,v in pos.items() if mapped(b)])
    result=dict(clip=name,front=2+float(np.max(pts[:,:,1]*(1 if rig=='House' else -1))),
                radius=3+float(np.linalg.norm(pts[:,:,:2],axis=2).max()))
    return result

if __name__=='__main__':
    source,selection=capture()
    data={rig:composite(rig,source) for rig in rigs if rig!='Lhaeira'}
    (D/'upright_kick.json').write_text(json.dumps(dict(selection=selection,rigs=data),indent=2)+'\n')
    print(selection,data)

