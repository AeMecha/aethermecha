"""Give the native fire choreography clearance while moving each existing couple as little as possible."""
import json, random
from pathlib import Path
import numpy as np
from plan_floor import floor_plan
S=Path(__file__).resolve().parents[1]/'Source';D=S/'HouseMotion'
takes=json.loads((D/'projection_cast.json').read_text())
kicks=json.loads((D/'upright_kick.json').read_text())['rigs']
accent_pairs={0,9,13,19,27,33,38,45,50,54,65,70}
assign={j:'04' for j in accent_pairs}
assign.update({14:'03',42:'03',34:'01',73:'02'})
slots=[unit for unit,total in [('01',10),('02',10),('03',36),('04',22)] for _ in range(total-list(assign.values()).count(unit))]
random.Random(4382).shuffle(slots)
for j in range(78):
    if j not in assign:assign[j]=slots.pop()
groups=floor_plan(S);points=[];radii=[]
for j,pair in enumerate(groups):
    a,b=pair
    direction=np.array([b['x']-a['x'],b['y']-a['y']]);direction/=np.linalg.norm(direction)
    for i,d in enumerate(pair):
        point=np.array([d['x'],d['y']])
        if j in (14,42):point+=direction*(1-2*i)*(5 if j==14 else 7)
        unit=assign[j];motion=takes[unit][d['rig']];accent=kicks[d['rig']] if j in accent_pairs else None
        motions=[motion,accent] if accent else [motion]
        d.update(unit=unit,clip=motion['clip'],accent=bool(accent),kick_clip=accent['clip'] if accent else None,
                 phase_beats=0 if accent or j in (14,42) else (j%4)*2,
                 reach_cm=round(max(t['front'] for t in motions)*d['scale'],3),
                 radius=round(max(t['radius'] for t in motions)*d['scale'],3))
        points.append(point);radii.append(d['radius'])
    extra=max(0,a['reach_cm']+b['reach_cm']+13.5-np.linalg.norm(points[-1]-points[-2]))/2
    points[-2]-=extra*direction;points[-1]+=extra*direction
xy=np.asarray(points);base=xy.copy();r=np.asarray(radii)
i,j=np.triu_indices(len(xy),1)
close=(i//2!=j//2)&(np.linalg.norm(xy[i]-xy[j],axis=1)<230)
i,j=i[close],j[close]
lower=np.array([2490,-964]);upper=np.array([5208,908])
posts=[(x,y,87) for x in (2995,4825) for y in (-616,616)]+[(3290,-140,59),(3480,388,55)]
for iteration in range(1000):
    shift=np.zeros((len(groups),2));delta=xy[i]-xy[j];dist=np.linalg.norm(delta,axis=1)
    over=np.maximum(0,r[i]+r[j]+8.-dist)
    push=.29*over[:,None]*delta/dist[:,None]
    np.add.at(shift,i//2,push);np.add.at(shift,j//2,-push)
    outside=np.maximum(0,lower+r[:,None]+1-xy)-np.maximum(0,xy-upper+r[:,None]+1)
    np.add.at(shift,np.arange(len(xy))//2,.45*outside)
    for x,y,rad in posts:
        v=xy-[x,y];n=np.linalg.norm(v,axis=1);pen=np.maximum(0,rad+r+7.5-n)
        np.add.at(shift,np.arange(len(xy))//2,.48*pen[:,None]*v/n[:,None])
    for x0,x1,y0,y1 in [(2640,2910,472,756),(4960,5235,-657,-373)]:
        v=xy-np.clip(xy,[x0,y0],[x1,y1]);n=np.linalg.norm(v,axis=1);pen=np.maximum(0,r+7.5-n)
        np.add.at(shift,np.arange(len(xy))//2,.48*pen[:,None]*v/np.maximum(n[:,None],.001))
    xy+=np.repeat(shift,2,axis=0)
    if max(np.linalg.norm(shift,axis=1))<.001:break
gap=min(np.linalg.norm(xy[i]-xy[j],axis=1)-r[i]-r[j]);assert gap>7.,gap
for k,d in enumerate(d for pair in groups for d in pair):
    x,y=xy[k];d.update(x=float(x),y=float(y),z=4.5 if 2875<x<4945 and abs(y)<740 else .5)
(D/'cast_fire_layout.json').write_text(json.dumps(groups,indent=2)+'\n')
print('Nearest separate couples',gap,'largest couple relocation',np.linalg.norm(xy-base,axis=1).max())
