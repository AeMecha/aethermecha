"""Choose fitted takes without changing the approved blocking, and conform the shutdown."""
from pathlib import Path
import json,math,random,subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt
S=Path(__file__).resolve().parents[1]/'Source';D=S/'HouseMotion'
from plan_floor import floor_plan
pairs=floor_plan(S);clips=json.loads((D/'loops.json').read_text())
current={d['actor']:(d['reach_cm'],d['radius']) for pair in pairs for d in pair};assign={}
def xy(d):return d['x'],d['y']
variants=['SalsaClose','SalsaTurn','FireSway'];rng=random.Random(916);order=list(range(len(pairs)));rng.shuffle(order)
for i in order:
    pair=pairs[i];choices=variants.copy();rng.shuffle(choices)
    desired=variants[i%3]
    for style in [desired,*[s for s in choices if s!=desired]]:
        picks=[];bounds=[]
        for d in pair:
            n=f"A_HouseMix_{style}_{d['rig']}_{d['role']}"
            picks.append(None if d['accent'] else n)
            bounds.append(current[d['actor']] if d['accent'] else tuple(clips[n][k]*d['scale'] for k in ('front','radius')))
        if math.dist(xy(pair[0]),xy(pair[1]))-bounds[0][0]-bounds[1][0]<10:continue
        if any(math.dist(xy(d),xy(o))-radius-current[o['actor']][1]<6.5
               for d,(_,radius) in zip(pair,bounds) for j,group in enumerate(pairs) if j!=i for o in group):continue
        for d,n,bound in zip(pair,picks,bounds):
            current[d['actor']]=bound
            if n:assign[d['actor']]=n
        break
assert len(assign)>100 and len(set(assign.values()))>=18
minimum=min(math.dist(xy(a),xy(b))-current[a['actor']][0]-current[b['actor']][0] for a,b in pairs)
adjacent=min(math.dist(xy(d),xy(o))-current[d['actor']][1]-current[o['actor']][1] for j,g in enumerate(pairs) for d in g for k in range(j) for o in pairs[k])
assert minimum>8 and adjacent>6 and max(v['max_step_cm'] for v in clips.values())<10.2 and max(v['seam_cm'] for v in clips.values())<.1
tl=json.loads((S/'timeline.json').read_text());off=tl['outage']
file=Path.home()/'Downloads/DSGNBoom-High-quality_FM_radi-Elevenlabs.mp3'
radio=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2).copy()
radio*=.64/np.abs(radio).max();radio[-480:]*=np.linspace(1,0,480)[:,None]
pcm=np.rint(radio*32767).astype('<i2');wavfile.write(D/'RadioShutdown.wav',48000,pcm)
end=off+math.ceil(len(pcm)/2000)+6
r,original=wavfile.read(S/'Review_Mix_JayTrace.wav');assert r==48000
new=np.zeros((end*2000,2),'<i2');new[:off*2000]=original[:off*2000];new[off*2000:off*2000+len(pcm)]=pcm
# Let the booth cone pick up two low drum pulses before the camera finds Chuck.
hits=[(f,v) for f,v in tl['kicks'] if tl['song']+round(72.89*24)<=f<tl['song']+round(75*24)]
hit=max(hits,key=lambda item:item[1])[0]
start=hit*2000-800
picked=original[start:start+int(.56*r)].astype('float64')/32768.
picked=sosfilt(butter(3,[34,195],btype='bandpass',fs=r,output='sos'),picked,axis=0)
picked=.78*picked.mean(axis=1,keepdims=True)+.22*picked
picked/=max(1e-6,np.abs(picked).max())
picked[:720]*=np.linspace(0,1,720)[:,None]
picked[-4800:]*=np.linspace(1,0,4800)[:,None]
pickup=np.zeros((r*3,2))
for frame,gain in [(12,.16),(38,.19)]:
    begin=frame*2000;pickup[begin:begin+len(picked)]+=gain*picked
pcm_pickup=np.rint(pickup*32767).astype('<i2')
wavfile.write(D/'PAPickup.wav',r,pcm_pickup)
intro=new[:len(pickup)].astype('int32')+pcm_pickup
assert np.abs(intro).max()<32767
new[:len(pickup)]=intro
wavfile.write(D/'HouseMix.wav',r,new)
info={'cast':assign,'pair_clearance_cm':round(minimum,2),'neighbour_clearance_cm':round(adjacent,2),'shutdown_frames':math.ceil(len(pcm)/2000),'end':end}
(D/'edit.json').write_text(json.dumps(info,indent=2));print('Cast',len(assign),'of',sum(map(len,pairs)),'takes used',len(set(assign.values())),minimum,adjacent,'end',end)
