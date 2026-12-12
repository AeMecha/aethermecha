"""Place couples in the casting hall with clearance for the full reach of their assigned dances."""
import json,math,random
from pathlib import Path

def floor_plan(source):
    def read(name):return json.loads((source/name).read_text())
    original=read('ApprovedBookends/pairs.json');cast=read('floor_cast.json')
    grooves=read('duet_envelopes.json');reach=read('reach.json');kicks=read('kick_reach.json');radii=read('original_dance_radii.json')
    existing=[k for k in sorted(cast) if k.startswith('Floor dancer')]
    women=[k for k in existing if cast[k]['key']!='House'];men=[k for k in existing if cast[k]['key']=='House']
    rng=random.Random(12546)
    people={k:dict(cast[k],source_actor=k) for k in existing}
    def double(label,k,scale):
        people[label]=dict(cast[k],scale=scale,source_actor=k)
        return label
    for i,src in enumerate([2,4,6,9,11,12,16,18,22,24]):
        k=women[src];double('Floor dancer '+str(i+65),k,cast[k]['scale'])
    partners=[[p['actor'] for p in group] for group in original]
    rng.shuffle(women);rng.shuffle(men);women_i=men_i=0
    for j in range(41):
        group=[]
        for i in range(2):
            if i==0 and j<35:
                k=men[men_i%len(men)];men_i+=1
            else:
                k=women[women_i%len(women)];women_i+=1
            group.append(double('Floor dancer '+str(len(people)+1),k,cast[k]['scale']*rng.uniform(.961,1.037)))
        partners.append(group)
    steps=(['FigureEight','BodyWave','ArmVeil','SideRock']*20)[:len(partners)]
    rng.shuffle(steps)
    for j,pair in enumerate(partners):
        # Keep the arm-throw phrases on a subset of the original dancers at the recorded drum attacks.
        if j in (0,3,6,9,12,15,18,21,24,25,27,30,33,36,45,54,60):steps[j]='CallResponse'
    groups=[]
    for j,pair in enumerate(partners):
        group=[]
        for i,k in enumerate(pair):
            p=people[k];rig=p['key'];role=('Call','Echo')[i];style=steps[j];sc=p['scale']
            suffix=rig+'_'+role;baseline='A_Partner_'+suffix;accent='A_KickThrow_'+suffix
            use=style=='CallResponse' and accent in kicks
            name=baseline if style=='CallResponse' else 'A_Partner_'+style+'_'+suffix
            front=max(reach[baseline],kicks.get(accent,0) if use else 0) if style=='CallResponse' else grooves[name]['front']
            radius=max(radii[baseline],radii[accent] if use else 0) if style=='CallResponse' else grooves[name]['radius']
            group.append(dict(actor=k,rig=rig,role=role,style=style,clip=name,accent=use,scale=sc,source_actor=p['source_actor'],reach_cm=round(front*sc,3),radius=round(radius*sc,3)))
        groups.append(group)
    # Sample continuously across the slab and its adjacent aisles. Four loose pockets favour the
    # busier centre of the music, with sparser traffic near the bar, repair station and stage steps.
    rng=random.Random(77401);occupied=[]
    obstacles=[(x,y,87) for x in (2995,4825) for y in (-616,616)]+[(3290,-140,59),(3480,388,55)]
    boxes=[(2640,2910,472,756),(4960,5235,-657,-373)]
    def clear(x,y,r):
        if not (2490+r<x<5208-r and -964+r<y<908-r):return False
        for xa,xb,ya,yb in boxes:
            if math.hypot(max(xa-x,0,x-xb),max(ya-y,0,y-yb))<r+7:return False
        return all((x-u)**2+(y-v)**2>=(r+s+7.)**2 for u,v,s in occupied+obstacles)
    # Pack the longest arm phrases first. The first couple shares the foreground of the handoff.
    order=[12]+sorted((j for j in range(len(groups)) if j!=12),key=lambda j:-sum(d['radius'] for d in groups[j]))
    pockets=[(3280,-315),(3970,-250),(4290,315),(3790,425)]
    for j in order:
        group=groups[j]
        for attempt in range(30000):
            if j==12 and attempt==0:cx,cy,deg=3578,-247,7.
            else:
                if rng.random()<.62 and attempt<2300:
                    mx,my=rng.choice(pockets);cx=rng.gauss(mx,630);cy=rng.gauss(my,380)
                else:cx=rng.uniform(2540,5150);cy=rng.uniform(-913,860)
                # A range of partner eyelines, including oblique views from the bar.
                deg=rng.uniform(-73,73)+rng.choice((0,180))
            rad=math.radians(deg);ex,ey=math.cos(rad),math.sin(rad);pts=[]
            for i,d in enumerate(group):
                side=2*i-1;sep=15.1+d['reach_cm'];pts.append((cx+side*ex*sep,cy+side*ey*sep,d['radius']))
            if all(clear(*p) for p in pts):break
        else:raise RuntimeError('No clean footprint for partnership '+str(j))
        for i,(d,(x,y,r)) in enumerate(zip(group,pts)):
            z=4.5 if 2875<x<4945 and abs(y)<740 else .5
            yaw=deg+180*i+(90 if d['rig']!='House' else -90)
            d.update(x=x,y=y,z=z,yaw=yaw)
        occupied.extend(pts)
    return groups

if __name__=='__main__':
    s=Path(__file__).resolve().parents[1]/'Source'
    layout=floor_plan(s);print('PAIRS',len(layout),'DANCERS',sum(map(len,layout)))
