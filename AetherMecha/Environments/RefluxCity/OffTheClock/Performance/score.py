"""Off the Clock. All cuts, dialogue, and contact cues are local to their rehearsal."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.io import wavfile
from scipy.signal import resample_poly
root=Path(__file__).resolve().parent
city=root.parents[1]
sys.path[:0]=[str(city/'NightTransit/Panorama/Authoring/KiKi'),str(root.parent/'Contacts')]
from beats import SOUNDS
from audio import scratch,sound
from blocking import parts,clips,cues,split
def soundfiles():
    sr,original=wavfile.read(sound/'Dinner.wav')
    assert sr==48000
    for key,(_,a,b) in split.items():wavfile.write(sound/(key+'.wav'),sr,original[2000*a:2000*b])
    fans=city/'TheRuby/AlOffice/Source/Arrival/RackFans.wav'
    rate,x=wavfile.read(fans)
    x=resample_poly(x.astype(float),48000,rate,axis=0)
    if x.ndim==1:x=np.c_[x,x]
    for name,count in parts.items():
        # A quiet, continuous room floor across edits. No added score or dialogue.
        room=x[:count*2000].copy()
        room*=.012/np.sqrt((room**2).mean())
        edge=np.minimum(np.linspace(0,count/24,len(room)),np.linspace(count/24,0,len(room)))
        room*=np.clip(edge/.31,0,1)[:,None]
        wavfile.write(sound/('Room'+name+'.wav'),48000,np.int16(room*32767))
        mix=np.zeros_like(room)
        for key,start,vol in cues(name):
            sr,y=wavfile.read(sound/(key+'.wav')); assert sr==48000
            if y.ndim==1:y=np.c_[y,y]
            mix[2000*start:2000*start+len(y)]+=vol*y/32768
        print(name,'peak',abs(mix).max(),'duration',len(mix)/48000)
        assert abs(mix).max()<1.
        wavfile.write(scratch/(name+'.wav'),48000,np.int16(mix*32767))
def smooth(v):
    k=np.clip(v,0,1)
    return k*k*(3-2*k)
def pulse(t,a,b,c,d):return smooth((t-a)/(b-a))*smooth((d-t)/(d-c))
def bell(t,c,w):return np.exp(-((t-c)/w)**2)
phones=json.loads((root/'Phones.json').read_text())
turns={'Work':[2.36,5.05,10.41,14.42,18.53,19.63,22.88,27.78,28.88,32.405],
'Reaction':[2.33],'Dinner':[9.31,10.04,12.59,15.02,19.52,21.69,23.13,25.13]}
labels={s:k for k,g in {'m':'B M P','f':'V F','s':'Z S','sh':'SH CH JH','th':'TH DH','i':'IY Y IH','e':'EY EH','a':'AH HH','ah':'AA AE','ai':'AY AW','er':'ER','r':'R','o':'AO OW OY','w':'W','oo':'UW UH','t':'N T D NG K L G'}.items() for s in g.split()}
def lips(part,jay):
    n=parts[part]+1; stamps=np.arange(n)/24
    grid=np.arange(0,stamps[-1]+.06,.005)
    mouth=np.tile(SOUNDS['_'],(len(grid),1))
    for key,pos,_ in clips[part]:
        src,a,b=split.get(key,(key,0,1e5))
        if src not in phones:continue
        for left,right,ph,level in phones[src]:
            if ph=='[SIL]' or not a<=.12*(left+right)<b:continue
            if (np.searchsorted(turns[src],(left+right)/200)%2==1) != (jay ^ (src=='Reaction')):continue
            x=grid+.025+(a-pos)/24
            soundkey=labels[ph]; lo=left/100;hi=right/100
            if soundkey=='m':lo=min(lo,hi-.059)
            select=(x>=lo)&(x<hi)
            pose=np.array(SOUNDS[soundkey],float)
            if soundkey!='m':pose*=np.clip((level+42)/23,.52,1.04)
            mouth[select]=pose
            if ph in ['OY','AY','AW','OW','EY'] and hi-lo>.064:
                mouth[select&(x>lo+.62*(hi-lo))]=SOUNDS['w' if ph in ['AW','OW'] else 'i']
        for center,length,height in {
            ('Work',False):[(20.1,.26,.12),(20.95,.12,.12)],
            ('Work',True):[(10.60,.09,.08)],
            ('Reaction',False):[(2.78,.18,.15)],
            ('Dinner',True):[(19.76,.08,.19),(20.01,.1,.16),(20.26,.09,.13)],
            ('Dinner',False):[(28.67,.08,.18),(28.89,.09,.22),(29.08,.08,.12)]
        }.get((src,jay),[]):
            if a<=center*24<b:
                beat=bell(grid,center+(pos-a)/24,length)
                mouth[:,0]=np.maximum(mouth[:,0],height*beat)
                mouth[:,5]*=1-beat
    co=gaussian_filter1d(mouth,4.7,axis=0)
    co[:,5]=np.maximum(co[:,5],np.where(mouth[:,5]==1,1,0))
    return np.array([np.interp(stamps,grid,col) for col in co.T])
def face(part,jay,t,smile,brow,blinks):
    a,i,u,e,o,shut,purse,labial=lips(part,jay)
    blink=np.maximum.reduce([pulse(t,x-.09,x,x+.038,x+.18) for x in blinks])
    if part=='Supper' and not jay:
        a+=.32*pulse(t,25.21,25.55,25.81,25.99)
        shut*=1-pulse(t,25.16,25.56,25.75,25.96)
        a+=.068*(bell(t,26.18,.095)+bell(t,26.52,.085))
    left=smile*.89;right=smile*.66
    curves=dict(MTH_A=a,MTH_I=i,MTH_U=u,MTH_E=e,MTH_O=o,MTH_Close=shut,MTH_Up=0*t,
        Act_Purse=purse,Act_Press=shut*.74,Act_Labial=labial,
        Act_Jaw=np.minimum(1,1.62*(a+o)+.67*e+.32*u),
        Act_CornerL=left,Act_CornerR=right,Act_CheekL=left*.74,Act_CheekR=right*.74,
        Act_ArchL=brow,Act_ArchR=.65*brow+.07,BRW_Fun=.13+.29*smile,
        BRW_Sorrow=0*t+(.045 if jay else .09),EYE_Close=.035+.965*blink,EYE_Fun=.56*smile*(1-blink))
    return {k:v.clip(0,1).round(5).tolist() for k,v in curves.items()}
if __name__=='__main__':soundfiles()
