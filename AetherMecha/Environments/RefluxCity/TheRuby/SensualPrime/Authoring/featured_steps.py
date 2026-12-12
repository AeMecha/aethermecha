"""Weight transfers, foot contacts and partner cues for The Ruby's two foreground duets."""
from pathlib import Path
import json
import numpy as np
from scipy.interpolate import CubicSpline

FRAMES_PER_BEAT = 13
BEATS = np.arange(209)/FRAMES_PER_BEAT
CAST = [('Floor dancer 85', 'DrawCloser','House','Call'),
        ('Floor dancer 86', 'DrawCloser','Sample3','Echo'),
        ('Floor dancer 11', 'SwayAnswer','House','Call'),
        ('Floor dancer 17', 'SwayAnswer','Sample1','Echo')]

def periodic(values, beat=BEATS):
    x=np.linspace(0,16,len(values)+1)
    return CubicSpline(x,[*values,values[0]],bc_type='periodic')(np.mod(beat,16))

def pulse(start, crest, finish, beat=BEATS):
    u=np.clip((beat-start)/(crest-start),0,1)
    v=np.clip((finish-beat)/(finish-crest),0,1)
    return u*u*(3-2*u)*v*v*(3-2*v)

class PartnerPhrase:
    def __init__(self, style, role):
        self.style=style
        self.background=style in ('VelvetArc','Undertow')
        self.sway = style in ('SwayAnswer','VelvetArc')
        self.lead = role=='Call'
        # In the second couple she initiates the invitation; his answer occupies the space she leaves.
        self.invites = (not self.lead) if self.sway else self.lead
        self.stride = 4 if style=='Undertow' else 2
        self.feet = {}
        self.plants = {}
        self.rolls = {}
        self.lifts = {}
        distance = ([4,13,22,24,8,2,-3,1] if self.invites else [0,-2,-6,1,13,11,4,-3])
        if self.sway:
            distance = ([3,6,13,18,9,2,-2,0] if self.invites else [0,-2,-4,-1,8,13,6,1])
        lateral=[-3,1,5,7,4,-2,-7,-5] if self.invites else [3,-2,-6,-4,2,6,7,4]
        if self.background:
            distance=([0,2.5,3,5,1,-2,-2,0] if self.invites else [0,-2,-1,1,4,3,2,0])
            lateral=[v*.45 for v in lateral]
        for index,(side,sign) in enumerate([('L',1),('R',-1)]):
            offset=(index if self.invites else 1-index)*self.stride
            period=2*self.stride
            last=np.floor((BEATS-offset)/period)*period+offset
            following=last+period
            elapsed=BEATS-last
            swing=np.clip((elapsed-(period-.82*self.stride))/(.82*self.stride),0,1)
            blend=swing**3*(10-15*swing+6*swing*swing)
            def mark(b):
                width=(10.4 if self.background else 12.2 if self.sway else 13.0)+2.3*np.sin(2*np.pi*b/8+.5)
                return np.column_stack((sign*width+periodic(lateral,b),periodic(distance,b)+sign*2.4))
            foot=mark(last)*(1-blend[:,None])+mark(following)*blend[:,None]
            self.feet[side]=foot
            self.plants[side]=swing==0.
            self.lifts[side]=(1.65 if self.background else 2.5 if self.sway else 3.4)*np.sin(np.pi*swing)**1.8
            self.rolls[side]=-9.*np.sin(2*np.pi*swing)*np.sin(np.pi*swing)
        # The receiving knee softens before touchdown; the pelvis settles over that shoe on the count.
        cycle=BEATS/self.stride
        weight=.5+(.29 if self.sway else .32)*np.cos(np.pi*cycle)*(1 if self.invites else -1)
        center=self.feet['L']*weight[:,None]+self.feet['R']*(1-weight[:,None])
        sag=-6.7-2.65*np.cos(2*np.pi*(cycle-.045))
        phase=np.pi*BEATS/4.+(.5 if not self.invites else 0.)
        center[:,0]+=2.4*np.sin(phase)
        center[:,1]+=1.8*np.sin(2*phase-.6)
        sag+=1.4*np.sin(phase-.8)
        self.shift=np.column_stack((center,sag))
        self.breath=np.sin(phase)
        self.ripple=np.sin(phase-.84)
        self.hold=pulse(4.5,5.4,7.6) if self.invites else pulse(6.4,7.1,9.7)
        self.open=pulse(1,4,8) if self.invites else pulse(4.2,7.7,12.5)
        self.reply=pulse(6.5,9.6,13) if self.invites else pulse(7.2,10.5,14.3)
        self.cross=np.sin(np.pi*(cycle-.12))*(1 if self.invites else -1)
        self.turn=periodic([-7,1,8,13,4,-4,-9,-10])*(1 if self.invites else -1)

    def torso(self, original, hip, spine, chest, neck, head):
        # Preserve the captured upper-body phrasing while separating the rise of the hip, ribs and gaze.
        original[hip] += np.c_[4.*self.breath, 2.8*self.breath, 6.*self.ripple]
        original[spine] += np.c_[4.4*self.ripple, -3.0*self.breath, -2.8*self.ripple]
        original[chest] += np.c_[3.5*np.sin(np.pi*BEATS/4.-1.4),-3.2*self.ripple,-3.4*self.ripple]
        original[head] *= (1.-.72*self.hold[:,None])
        original[hip] += np.c_[2.4*self.open, 4.3*self.cross, .40*self.turn]
        original[spine] += np.c_[-2.5*self.reply,-2.6*self.cross,.25*self.turn]
        original[chest] += np.c_[-3.3*self.open, -2.1*self.cross,-.35*self.turn]
        original[neck] += np.c_[-2.0*self.reply,.8*self.cross,-.36*self.turn]
        original[head] += np.c_[-3.5*self.open,1.4*self.reply,-.34*self.turn]

    def wrist(self, side, sign, captured):
        # Keep the live elbow timing; offer one open hand and let the other counterbalance at the hip.
        offering=side==('R' if self.invites else 'L')
        shape=self.open if offering else self.reply
        delay=2 if self.invites else 4
        gesture=np.roll(shape[:-1],delay)[np.arange(len(shape))%(len(shape)-1)]
        reach=self.open if offering else self.reply
        # Follow the ribcage upward, pause at the collar, and open the palm toward the partner.
        if self.style=='VelvetArc':
            height=periodic([3,10,29,47,51,42,21,6],BEATS-(0 if offering else 6))
            xy=sign*(22.-9.*gesture+2.*self.ripple)
            front=14.+6.*gesture+4.*self.breath
        elif self.style=='Undertow':
            height=periodic([0,4,10,13,7,0,-3,-2],BEATS-(0 if offering else 5))
            xy=sign*(20.+4.*self.breath-2.*gesture)
            front=13.+5.*gesture+2.*self.ripple
        else:
            caress=periodic([0,.05,.50,1,.72,.18,0,0],BEATS-(0 if offering else 6))
            xy=sign*(22.-11.*gesture+3.*self.ripple)
            front=(15.+24.*gesture) if offering else 10.+7.*gesture
            height=(7.+22.*caress+8.*gesture) if offering else 3.+18.*caress
        target=np.column_stack((xy,front,height))+self.shift
        if self.sway and self.invites and not self.background:return .60*captured+.40*target
        if self.background:return .28*captured+.72*target
        return .36*captured+.64*target if self.invites else .26*captured+.74*target

def fire_phrase(source,style,role):
    # Let the captured shoulders and elbows hang for part of a phrase, then flow into the next one.
    offset={'DrawCloser':.7,'SwayAnswer':2.2,'VelvetArc':3.4,'Undertow':8.1}[style]+(1.9 if role=='Echo' else 0.)
    phase=BEATS+offset+.88*np.sin(2*np.pi*(BEATS-.8)/8)
    point=(phase*13)%208
    return {n:np.column_stack([np.interp(point,np.arange(209),np.r_[v[:-1,i],v[0,i]]) for i in range(v.shape[1])]) for n,v in source.items()}

if __name__=='__main__':
    from house_motion import fire_source, fit, out
    fire=fire_source()
    from plan_floor import floor_plan
    layout=floor_plan(out.parent)
    manifest={}
    for actor,style,rig,role in CAST:
        source=fire_phrase(fire,style,role)
        clip,metrics=fit(rig,role,style,source,PartnerPhrase(style,role))
        pair=next(pair for pair in layout if any(d['actor']==actor for d in pair))
        dancer,partner=sorted(pair,key=lambda d:d['actor']!=actor)
        point=np.array([dancer['x'],dancer['y']])
        direction=np.array([partner['x'],partner['y']])-point
        point+=direction/np.linalg.norm(direction)*(8. if style=='DrawCloser' else 5.)
        manifest[actor]=dict(clip=clip,x=float(point[0]),y=float(point[1]),**metrics)
    (out/'featured.json').write_text(json.dumps(manifest,indent=2)+'\n')
    # Replace the two retired capture families on each actual rig and preserve the roles within a pair.
    retired=json.loads((out/'edit.json').read_text())['cast']
    nightclub={}
    for actor,old in retired.items():
        if 'Salsa' not in old or actor in manifest:continue
        _,_,family,rig,role=old.split('_')
        style='VelvetArc' if family=='SalsaTurn' else 'Undertow'
        name=f'A_HouseMix_{style}_{rig}_{role}'
        if name not in nightclub:
            _,metrics=fit(rig,role,style,fire_phrase(fire,style,role),PartnerPhrase(style,role))
            nightclub[name]=metrics
    (out/'nightclub.json').write_text(json.dumps(nightclub,indent=2)+'\n')
    print(len(manifest),'featured performances and',len(nightclub),'ensemble rig/role variations')
