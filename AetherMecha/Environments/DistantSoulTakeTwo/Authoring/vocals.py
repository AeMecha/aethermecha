"""Fit Lhaeira's sung consonants and wordless vowels to the recorded vocal stem."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
from scipy.ndimage import gaussian_filter1d as blur,median_filter,maximum_filter1d
from scipy.io import wavfile
base=Path(__file__).resolve().parents[1];src=base/'Source';prior=base.parent/'DistantSoulUndergrowth/Source'
sys.path.insert(0,str(base.parent/'RefluxCity/DreamsTunnel/Authoring'))
from sung_mouth import simplify,shapes,diphthongs,voiced,smoothstep as smooth
def read(p):return json.loads(p.read_text())
def run():
    stem=Path('/tmp/distant-soul/vocal.wav');lowered=Path('/tmp/ds-undergrowth/low/vocal.wav')
    models=Path.home()/'.cache/aethermecha/jay-dreams/phones'
    def evidence(path):
        key=hashlib.sha256(path.read_bytes()).hexdigest()[:16]
        return np.load(models/f'posterior_{key}.npy')
    vocab=read(models/'vocab.json')
    prob=.38*evidence(stem)+.62*evidence(lowered)
    hz,x=wavfile.read(stem);x=x.astype(float)/32768.;assert hz==16000
    n=len(prob);t=np.arange(n)*.01
    frames=np.lib.stride_tricks.sliding_window_view(np.pad(x,(512,512)),1024)[::160][:n]
    spectrum=np.abs(np.fft.rfft(frames*np.hanning(1024),n=2048));freq=np.fft.rfftfreq(2048,1/hz)
    db=10*np.log10(1e-11+np.mean(frames**2,axis=1))
    ac=np.fft.irfft(spectrum**2);lags=np.arange(14,176)
    win=np.hanning(1024);acf=np.correlate(win,win,'full')[1023+lags]/np.sum(win*win)
    corr=ac[:,lags]/(ac[:,:1]+1e-9)/acf;peak=(corr[:,1:-1]>=corr[:,:-2])&(corr[:,1:-1]>corr[:,2:])
    periodic=corr[:,1:-1]*peak
    ix=np.argmax(peak&(periodic>=np.maximum(.42,.87*periodic.max(1,keepdims=True))),axis=1)
    confidence=blur(np.clip(periodic[np.arange(n),ix],0,1),3)
    f0=median_filter(hz/lags[1:-1][ix],size=7)
    # Compare the harmonic envelope above the fundamental. Closed, rounded oo
    # has less energy in the upper harmonics than a projected open ah.
    def harmonic(h):
        bins=np.rint(f0*h*2048/hz).astype(int)
        return np.max(spectrum[np.arange(n)[:,None],np.clip(bins[:,None]+np.arange(-2,3),0,1024)],axis=1)
    low=harmonic(1)+.52*harmonic(2)
    high=harmonic(2)+.74*harmonic(3)+.42*harmonic(4)
    brightness=blur(20*np.log10((high+1e-5)/(low+1e-5)),11)
    def weight(labels):return sum(prob[:,vocab[v]] for v in labels)
    open_p=weight(['AH','AA','AE','EH','AY','AW']);round_p=weight(['UW','UH','OW','AO','W'])
    vowel_color=blur((open_p+.085)/(open_p+round_p+.17),8)
    openness=np.clip(.64*smooth((brightness+23)/24)+.36*vowel_color,.03,.97)
    energy=smooth((blur(db,2.2)+53)/25)
    base_voice=energy*smooth((confidence-.25)/.45)
    # Follow recorded endings through melismas, but let breaths and the gaps
    # between notes close the mouth. Stop in Jay's solo bars.
    wordless=np.zeros(n)
    for a,b in [(0.,65.95),(105.53,161.2),(174.65,182.15),(204.45,221.99)]:
        wordless=np.maximum(wordless,smooth((t-a+.04)/.115)*smooth((b-t+.055)/.14))
    high_voice=smooth((blur(f0,6)-275)/125)
    wordless*=np.where((t>204.45)&(t<210.18),high_voice,1.)
    active=blur(base_voice*wordless,2.3)
    vowels=np.zeros((n,6))
    vowels[:,0]=.12+.67*openness;vowels[:,2]=.53*(1.-openness)**1.3
    vowels[:,4]=.15+.34*(1-openness);vowels[:,3]=.075*openness
    vowels*=active[:,None]*(.63+.32*energy[:,None])
    # Refine the phone clock per sung line. Dynamic programming can stretch a
    # sustained vowel and move a release to the local acoustic closure.
    words=read(prior/'word_times.json');ph=read(prior/'sung_phones.json')['phones']
    phrases=read(prior/'phrases.json')
    speech=np.zeros_like(vowels);word_weight=np.zeros(n);closure=np.zeros(n)
    shifts=[];idx=0
    for line in phrases:
        ids=set(range(idx,idx+len(line['text'].split())));idx+=len(ids)
        if line['begin']>222 or line['singer']=='Jay':continue
        parts=[p for p in ph if p[0] in ids]
        if not parts:continue
        lo=round(min(line['begin'],parts[0][2])*100)-27;hi=round(max(line['end'],parts[-1][3])*100)+37
        m=hi-lo;phone=np.zeros(m,int);intent=np.zeros((m,6));occupied=np.zeros(m)
        for _,p,a,b in parts:
            i=max(0,round(a*100)-lo);j=min(m,max(i+1,round(b*100)-lo))
            phone[i:j]=vocab[p];occupied[i:j]=1.
            if p in diphthongs:
                v1,v2=diphthongs[p];u=smooth(np.linspace(-.7,1.,j-i))[:,None]
                intent[i:j]=np.array(shapes[v1])*(1.-u)+np.array(shapes[v2])*u
            else:intent[i:j]=shapes[p]
        paths=np.arange(m);previous=np.full(m,-1e8);previous[0]=0;back=np.empty((m,m),np.int8)
        for k in range(m):
            j=lo+k;rows=np.stack([previous-.13,np.r_[-1e8,previous[:-1]],np.r_[[-1e8,-1e8],previous[:-2]-.15]])
            best=rows.argmax(0);back[k]=best
            obs=prob[j,phone].copy()
            for q in ['AA','AH','UH','UW','AO','OW','ER','IY','IH','AE','EH','EY','AY','AW','OY']:
                same=phone==vocab[q];obs[same]=np.maximum(obs[same],(.07+.18*confidence[j])*energy[j])
            obs[phone==0]=np.maximum(obs[phone==0],.60*(1.-energy[j]))
            previous=rows[best,paths]+np.log(.055+obs)-.004*np.abs(paths-k)-.13*np.maximum(0,np.abs(paths-k)-20)
        end=m-1;warp=np.zeros(m,int)
        for k in range(m-1,-1,-1):warp[k]=end;end=max(0,end-int(back[k,end]))
        shifts.extend(np.abs(warp-paths)[occupied[warp]>0].tolist())
        xx=occupied[warp];face=intent[warp].copy()
        strong=np.clip(.47+.58*smooth((blur(db,2)[lo:hi]+42)/24),.4,1.05)
        face[:,:5]*=strong[:,None]
        face[:,0]+=.12*energy[lo:hi]*xx*(1-face[:,5])*(1-face[:,0])
        # A sung gap inside a word can keep its preceding vowel while it rings.
        voice_local=base_voice[lo:hi]
        for p in range(1,m):
            if xx[p] or xx[p-1]<.03 or voice_local[p]<.24:continue
            if face[p-1,:5].sum()<.22:continue
            xx[p]=xx[p-1]*.939
            face[p,:5]=face[p-1,:5]
        blend=blur(xx,1.8)
        speech[lo:hi]=face
        word_weight[lo:hi]=blend
        closure[lo:hi]=np.maximum(closure[lo:hi],maximum_filter1d(face[:,5],size=5))
    combined=vowels*(1-word_weight[:,None])+speech*word_weight[:,None]
    combined=blur(combined,1.75,axis=0)
    seal=np.clip(blur(closure,.85),0,1)
    combined[:,:5]*=(1.-seal[:,None]);combined[:,5]=np.maximum(combined[:,5],seal)
    combined[:,:5]/=np.maximum(1.,combined[:,:5].sum(1,keepdims=True)/1.08)
    speed=read(prior/'speeds.json')['Lhaeira'];out={}
    old=read(prior/'Lhaeira-mouth.json')
    display=np.arange(0,319.76,1/60)
    for j,v in enumerate(('A','I','U','E','O','Close')):
        k='Fcl_MTH_'+v
        value=np.interp(display+.032,t,combined[:,j])
        original=np.interp(display*speed,*old[k])
        mix=smooth((222.-display)/.22);value=value*mix+original*(1.-mix)
        out[k]=simplify(display*speed,np.clip(value,0,1),.0045)
    (src/'Soprano.json').write_text(json.dumps(out,separators=(',',':')))
    for a,b in [(8,39),(40.8,45.8),(136,158),(218.95,221.7)]:
        use=(t>=a)&(t<b);oldmouth=sum(np.interp(t[use]*speed,*old['Fcl_MTH_'+k]) for k in 'AIUEO')
        print('seconds',a,b,'old/new mean mouth opening',round(oldmouth.mean(),3),round(combined[use,:5].sum(1).mean(),3))
    print('median/p90 phoneme clock adjustment ms',np.percentile(shifts,[50,90])*10)
if __name__=='__main__':run()
