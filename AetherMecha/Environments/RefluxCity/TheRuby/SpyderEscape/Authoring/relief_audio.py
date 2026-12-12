"""Mix the Lock Nine edit at 48 kHz. All foreground battle and voice cues are the supplied recordings."""
from pathlib import Path
import subprocess,json
import numpy as np
from scipy.io.wavfile import write,read
from scipy.signal import butter,sosfilt
from relief_cues import REVERSE_REPORTS,WATER_REPORTS
from relief_cues import LAST_COVER, NEAR_COVER, TOTAL as N, WARNING, BLAST, SHELTER,rounds,ROTARY_IN,LASER,CHARGE_FRAME,DISCHARGE_FRAME
D=Path(__file__).resolve().parents[1]/'Source/Relief'
S=D.parent
LIB=Path('/home/jasonr/Music/FX/AetherMecha')
rate=48000
length=N*2000
t=np.arange(length)/rate
layers={name:np.zeros((length,2)) for name in ['Exchange','Pack','Panic','Fire','Rotary','Charge','Discharge','Radio','Distress','Score','Overheat','Reactor']}
def clip(file,start,duration):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(file),'-ss',str(start),'-t',str(duration),'-ar',str(rate),'-ac','2','-f','f32le','-']),'<f4').reshape(-1,2).copy()
def source(pattern):
 matches=list(LIB.glob(pattern));assert len(matches)==1,pattern;return matches[0]
def put(layer,file,at,duration,level,offset=0,pan=0,attack=.016,tail=.17,lowpass=None,echo=0):
 audio=clip(file,offset,duration);n=min(len(audio),length-round(at*rate));assert n>0
 a=audio[:n];axis=np.arange(n)/rate
 if lowpass:a=sosfilt(butter(2,lowpass,fs=rate,output='sos'),a,axis=0)
 a*=level/max(np.max(np.abs(a)),.04)
 a*=(((np.clip(axis/attack,0,1) if attack>0 else 1.)*np.clip((n/rate-axis)/tail,0,1))[:,None]*np.sqrt([1-pan,1+pan]))
 i=round(at*rate);layers[layer][i:i+n]+=a
 if echo:
  delay=round(rate*.098);m=min(n,length-i-delay)
  if m>0:layers[layer][i+delay:i+delay+m]+=echo*a[:m,::-1]
put('Pack',S/'Horde_Approach.mp3',2.10,9.3,.23,3.2,lowpass=2350,attack=1.13,tail=.74)
put('Pack',S/'Horde_Approach.mp3',12.85,13.65,.25,.58,lowpass=2990,attack=.9,tail=.45)
for pat,at,offset,dur,level,pan,lp in [
 ('*monster_slow_exhale*',0,.28,1.58,.30,-.40,1230), 
 ('*vicious_alien_creatu*-2.mp3',1.65,.015,.76,.23,-.58,1470),('*Alien_toad_creature*',2.21,.29,1.23,.23,.39,2300),
 ('*Wet_tendril*',2.97,.386,.12,.34,-.61,6250),('*alien_monster_opens*',3.22,.84,1.20,.17,-.35,2400),
 ('*Alien_chameleon_crea-Elevenlabs.mp3',4.15,.26,1.07,.21,.62,3000),('*creature_lungi*',4.79,.16,.86,.26,-.24,3300),
 ('*Wet_tendril*',6.23,.385,.12,.22,.54,4100),('*monster_slow_exhale*',7.04,1.62,1.06,.20,.30,2100)]:
 put('Pack',source('Stalker/'+pat),at,dur,level,offset,pan,.025,.07,lp,.10)
put('Panic',source('Panic/*large_crowd*'),2.32,7.50,.38,2.4,-.25,.46,1.8,5000,.13)
put('Panic',source('Panic/*frightened_woman_r*'),.74,2.43,.21,.16,-.38,.2,.3)
put('Panic',source('Panic/*Panic-filled*'),6.14,5.2,.24,.6,.42,.27,1.6,3350)
put('Panic',source('Panic/*large_crowd*'),23.2,4.45,.17,12,.43,.65,1.2,2900)
guns=[source('Weapons/Machine Guns/*compact_sub*'),source('Weapons/Machine Guns/*Submachine_gun*')]
mini=D/'GUNAuto-An_extremely_high-sp-Elevenlabs.mp3'
for i in range(6):
 hits=rounds(i);groups=[[hits[0]]]
 for f in hits[1:]:
  if f-groups[-1][-1]>12:groups.append([])
  groups[-1].append(f)
 for j,group in enumerate(groups):
  at=group[0]/24
  if at>8.65:continue
  put('Fire',guns[(i+j)%2],at,(group[-1]-group[0])/24+.22,.23 if i>=2 else .34,.018 if (i+j)%2==0 else 0,(-.35,.36,-.54,.49,.15,-.19)[i],.003,.115,5700 if i>=2 else 8400,.17)
charge=source('Weapons/Plasma Laser/SCIEnrg-Cinematic_Powerful_h-Elevenlabs.mp3')
beam=source('Weapons/Plasma Laser/LASRBeam-Continuous_plasma_la-Elevenlabs-3.mp3')
energy={}
for name,path,f,gain in [('Charge',charge,CHARGE_FRAME,.67),('Discharge',beam,DISCHARGE_FRAME,.79)]:
 raw=clip(path,0,10);dur=len(raw)/rate
 put(name,path,f/24,dur,gain,pan=-.12,attack=.005,tail=.065)
 # Retain the recorded swell even when it drops back before the release.
 e=np.array([np.sqrt((raw[k:k+2000]**2).mean()) for k in range(0,len(raw),2000)]);energy[name]=(np.convolve(e/np.percentile(e,94),[.15,.30,.4,.15],'same').clip(0,1)).round(4).tolist()
(D/'ArcEnvelope.json').write_text(json.dumps(energy))
put('Exchange',charge,481/24,2.53,.39,2.12,-.29,.08,.31,4700,.08)
put('Pack',source('Stalker/*Wet_tendril*'),501/24,.51,.32,.16,-.28,.006,.09,3750,.05)
# Give the sustained rotary its own perspective and keep the close reaction intelligible.
put('Rotary',mini,ROTARY_IN/24,(CHARGE_FRAME-ROTARY_IN)/24,.72,.31,.27,.008,.006,echo=.065)
put('Panic',source('Soldiers/*Group_of_soldiers*'),273.5/24,.68,.63,2.40,-.035,.028,.115,5150,.07)
# After the traverse, the discharge reflects from the masonry and decays under the ash.
ft=np.clip((t-(DISCHARGE_FRAME+25)/24)/.44,0,1);g=1.-ft*ft*(3-2*ft)
dry=layers['Discharge']*g[:,None]
tail=np.zeros_like(dry)
for delay,amt in [(.095,.14),(.208,.094),(.366,.057),(.52,.033)]:
 n=round(delay*rate);tail[n:]+=amt*dry[:-n,::-1]
layers['Discharge']=dry+tail
isolated=source('Weapons/Machine Guns/*Three_slow*')
for frame,offset,lvl in [(204,.176,.38)]+[(n,.176 if i%2==0 else 3.35,v) for i,(n,v) in enumerate(zip(REVERSE_REPORTS,(.47,.33,.51,.44,.36,.39)))]+[(n,.176,.19+(i%2)*.035) for i,n in enumerate(WATER_REPORTS)]:
 put('Fire',isolated,frame/24,.54,lvl,offset,.02,.002,.14,echo=.18)
# Sound perspective switches with the camera on each side of the broken line.
for pat,at,dur,level,offset,pan,hz in [
 ('*monster_slow_exhale*',10.05,1.30,.17,.48,-.30,3500),
 ('*Wet_tendril*',11.43,.85,.23,.12,.25,5800),
 ('*creature_lungi*',21.58,.99,.52,.08,-.42,6950),
 ('*vicious_alien_creatu*-1.mp3',22.67,.94,.34,.3,-.23,4250),
 ('*Aggressive_alien*',23.50,1.13,.49,.15,.41,6300),
 ('*Weird_alien_organic*',24.68,1.06,.32,.1,.31,4950),
 ('*Wet_tendril*',25.44,.83,.33,.21,-.17,6000),
 ('*Sound_of_a_monster_g*',25.81,1.44,.33,.16,-.24,3300),
 ('*vicious_alien_creatu*-2.mp3',27.59,1.36,.18,.12,.48,1820)]:
 put('Pack',source('Stalker/'+pat),at,dur,level,offset,pan,.025,.17,hz,.12)
# Wet footfalls and dropped canteen metal remain quiet beneath the voices.
rng=np.random.default_rng(819);p=layers['Exchange']
def transient(at,hz,amp,pan,wet=False):
 n=int(rate*.56);s=np.arange(n)/rate
 if wet:sig=sosfilt(butter(2,[270,1450],fs=rate,btype='bandpass',output='sos'),rng.normal(size=n))*2.4*np.exp(-s*23)+np.sin(2*np.pi*69*s)*np.exp(-s*33)
 else:sig=sum(np.sin(2*np.pi*hz*k*s)*np.exp(-s*d) for k,d in [(1,12),(1.51,17),(2.71,19)])/2.7
 i=round(at*rate);p[i:i+n]+=amp*(np.minimum(1,s*1350)*sig)[:,None]*np.sqrt([1-pan,1+pan])
for at,hz,amp in [(22.52,188,.08),(27.15,650,.08)]:transient(at,hz,amp,-.33)
for at,amp,pan in [(21.93,.18,-.40),(23.08,.28,-.28),(23.80,.19,.37),(24.98,.31,.42),(25.57,.09,-.2)]:transient(at,68,amp,pan,True)
for at,hz,pan in [(22.14,565,-.38),(22.35,782,-.29),(24.04,635,.46),(25.19,480,.21)]:transient(at,hz,.10,pan)
for i in range(18):transient(4.03+i*.34,68,.036,.26,True)
put('Exchange',source('Mech Sounds/mechsuit_closing_hatch.mp3'),25.21,2.12,.24,.0,-.26)
def smooth(a,b):
 x=np.clip((t-a)/(b-a),0,1);return x*x*(3-2*x)
duck=smooth(8.53,8.85)*(1-smooth(11.96,12.46))
for name,amount in [('Exchange',.55),('Panic',.5)]:layers[name]*=(1-amount*duck)[:,None]
layers['Pack'][:round(rate*12.48)]*=(1-.76*duck[:round(rate*12.48)])[:,None]
# Ventilation, drips, and the crowd carry the change of location as the chase score dies at the edit.
air=sosfilt(butter(2,[55,440],fs=rate,btype='bandpass',output='sos'),rng.normal(size=(length,2)),axis=0)
layers['Exchange']+=.052*air*(.7+.3*np.sin(t*.37)**2)[:,None]
for at,pan in [(8.31,-.55),(18.50,.34),(24.73,-.18)]:
 n=int(.25*rate);v=np.arange(n)/rate;drop=.048*np.sin(2*np.pi*(1430*v+7*(1-np.exp(-v*19))))*np.exp(-v*30)*np.minimum(1,700*v)
 for delay,g in [(0,1),(.109,.27),(.257,.11)]:
  j=round((at+delay)*rate);layers['Exchange'][j:j+n]+=g*drop[:,None]*np.sqrt([1-pan,1+pan])
hold=smooth(13.64,14.16)*(1-smooth(21.19,21.58))
layers['Fire']*=(.90-.62*hold)[:,None];layers['Pack']*=(1-.43*hold)[:,None];layers['Panic']*=(1-.42*hold)[:,None]
layers['Fire']*=((1-smooth(13.56,CHARGE_FRAME/24))[:,None])
# A single drawn claw on the ceiling strap; give the first scrape room before the reveal.
space=smooth(.36,.60)*(1-smooth(1.51,1.77))
for n,amount in [('Panic',.88),('Pack',.91),('Exchange',.34)]:layers[n]*=(1-amount*space)[:,None]
n=int(.69*rate);u=np.arange(n)/rate;env=np.minimum(1,u/.045)*np.minimum(1,(n/rate-u)/.15)
grain=sosfilt(butter(2,[510,2850],fs=rate,btype='bandpass',output='sos'),rng.normal(size=n))
rub=.16*grain*env*(.5+.5*np.interp(u,np.linspace(0,n/rate,23),rng.uniform(.12,1,23)))
for lag,g,pan in [(0,1,.57),(.039,.23,-.24),(.084,.12,-.51)]:
 ix=round((.695+lag)*rate);layers['Exchange'][ix:ix+n]+=rub[:,None]*g*np.sqrt([1-pan,1+pan])
for pat,at,dur,amp,start,pan,hz in [
 ('*Aggressive_alien*',3.76,.48,.21,.32,-.76,1800),('*creature_lungi*',4.44,.70,.33,.28,-.25,5100),
 ('*vicious_alien_creatu*-1.mp3',5.03,.46,.25,.50,.68,3600),
 ('*Alien_chameleon_crea-Elevenlabs-1*',14.53,.63,.17,.36,.64,2200),
 ('*alien_monster_opens*',15.14,.59,.32,.72,.27,4800),
 ('*Aggressive_alien*',15.60,.53,.20,1.39,-.61,3100),('*Wet_tendril*',21.62,.33,.16,.32,-.49,3800)]:
 put('Pack',source('Stalker/'+pat),at,dur,amp,start,pan,.012,.09,hz,.08)
# Take distinct radio phrases from the supplied composite and give them the space of the line.
radio=D/"They're Putting Themselves.mp3"
for at,offset,duration,level in [(7.36,15.63,2.78,.54),(20.07,40.43,1.60,.43)]:
 put('Radio',radio,at,duration,level,offset,-.16,.035,.14,4900)
# The last radio call is absent in the shutter-side edit.
sig=layers['Radio'];mid=sig.mean(axis=1)
mid=sosfilt(butter(2,[280,4200],fs=rate,btype='bandpass',output='sos'),mid)
layers['Radio']=.24*sig+.87*mid[:,None]*np.array([1.07,.91])
call=np.maximum(smooth(7.26,7.59)*(1-smooth(9.78,10.20)),smooth(19.95,20.22)*(1-smooth(21.43,21.75)))
for key,k in [('Fire',.44),('Pack',.37),('Panic',.47)]:layers[key]*=(1-k*call)[:,None]
cry=D/'SCIMisc-A_frightened_sci-fi_-Elevenlabs.mp3'
put('Distress',cry,279/24,.76,.38,.12,-.31,.018,.13,3950,.075)
put('Distress',cry,571/24+.04,.76,.34,.19,.46,.029,.12,3260,.14)
# A hollow, damped lunch tin and its handle make two different contact noises.
for frame,level,hz in [(116,.19,172),(119,.084,134),(122,.058,117),(126,.043,108),(131,.040,96),(135,.029,83)]:
 ix=round(frame*rate/24);z=np.arange(round(.18*rate))/rate
 noise=sosfilt(butter(2,[390,3400],fs=rate,btype='bandpass',output='sos'),rng.normal(size=len(z)))
 impact=(.58*noise*np.exp(-44*z)+.68*np.sin(2*np.pi*hz*z)*np.exp(-40*z)+.26*np.sin(2*np.pi*1.83*hz*z)*np.exp(-60*z))*np.minimum(1,1500*z)
 layers['Exchange'][ix:ix+len(z)]+=level*impact[:,None]*np.array([.86,1.11])
# One cry carries back from the far arcade. Its scattered returns outlast the direct voice.
cry_at=4.14
far=clip(D/'VOXScrm-A_young_woman_scream-Elevenlabs.mp3',.08,1.45).mean(axis=1)
far=sosfilt(butter(3,[320,1880],fs=rate,btype='bandpass',output='sos'),far)
clock=np.arange(len(far))/rate
far*=.077/max(.001,np.abs(far).max())*np.minimum(1,clock/.11)*np.minimum(1,(clock[-1]-clock)/.29)
for delay,gain,pan in [(0,.71,-.54),(.092,.48,-.22),(.181,.34,.31),(.315,.22,-.12),(.452,.13,.24)]:
 j=round((cry_at+delay)*rate);layers['Panic'][j:j+len(far)]+=gain*far[:,None]*np.sqrt([1-pan,1+pan])
# Saliva moves with the reverse to the mouth; the final shutter click has its own space.
put('Pack',D/'LIQMvmt-Short,_wet,_slimy_sq-Elevenlabs.mp3',264/24-.025,.61,.30,.15,.12,.015,.105,5900,.065)
# A close, soft exhale under the glass and a thin, receding hiss along the scorched rail.
fx_rng=np.random.default_rng(4924)
def air_foley(start,duration,band,level,pan):
 z=np.arange(round(duration*rate))/rate
 air=sosfilt(butter(3,band,fs=rate,btype='bandpass',output='sos'),fx_rng.standard_normal(len(z)))
 air*=np.sin(np.pi*z/duration)**1.4*(.72+.28*np.sin(11*z+.5)**2)
 at=round(start*rate);layers['Exchange'][at:at+len(z)]+=level*air[:,None]*np.sqrt([1-pan,1+pan])
air_foley(236/24,.62,[450,2300],.075,.04)
air_foley(448/24,2.47,[960,4920],.046,-.31)
for j in range(43):
 at=round((18.74+fx_rng.uniform(0.,2.68))*rate);z=np.arange(1700)/rate
 snap=sosfilt(butter(2,[1050,5800],fs=rate,btype='bandpass',output='sos'),fx_rng.standard_normal(len(z)))
 snap*=np.exp(-z*fx_rng.uniform(135,370))*np.minimum(1,z*1800)*fx_rng.uniform(.014,.049)
 pan=fx_rng.uniform(-.59,.23);layers['Exchange'][at:at+len(z)]+=snap[:,None]*np.sqrt([1-pan,1+pan])
# The physical shutter kills the high frequencies first. The late click is dry, local and singular.
seal=smooth(26.10,27.19)
for n in ('Pack','Panic'):
 bed=layers[n].copy();behind=sosfilt(butter(3,270,fs=rate,output='sos'),bed,axis=0)
 layers[n][:]=bed*(1-seal[:,None])+behind*(.095*seal[:,None])
layers['Exchange']*=(1-.86*seal)[:,None]
# Keep the rear guard's reports in register with the flashes, including the last exposure.
for j,f in enumerate(LAST_COVER):
 duration=min(.16,(562-f)/24)
 put('Fire',isolated,f/24,duration,.33+.04*(j%3),.176,-.52,.002,min(.047,duration*.24),5460,.045)
for j,f in enumerate(NEAR_COVER):
 put('Fire',isolated,f/24,min(.18,(562-f)/24),.32,.177,-.81,.003,.048,4200,.043)
transient(27.23,71,.17,-.10)
put('Pack',source('Stalker/*Wet_tendril*'),28.96,.115,.285,.386,.56,.004,.030,6150)
# Return to the far side of the door. The seven warning pulses belong to the machine.
put('Pack',S/'Horde_Approach.mp3',WARNING/24,7.10,.29,3.3,-.22,.18,.10,3500,.11)
for j,(pat,at) in enumerate([('*creature_lungi*',29.48),('*Wet_tendril*',30.68),('*Aggressive_alien*',31.81),('*monster_slow_exhale*',33.12),('*Weird_alien_organic*',34.42)]):
 put('Pack',source('Stalker/'+pat),at,.88,.24,.19,(-.44,.29)[j%2],.033,.11,3200+j*340,.11)
put('Overheat',D/'Overheat.mp3',WARNING/24,7.,.47,pan=.095,attack=.018,tail=.032,lowpass=6100,echo=.088)
put('Reactor',D/'Reactor.mp3',BLAST/24,8.,.91,attack=.003,tail=.34)
wave=layers['Reactor'].copy()
wall=smooth(SHELTER/24-.06,SHELTER/24+.14);muffled=sosfilt(butter(3,360,fs=rate,output='sos'),wave,axis=0)
layers['Reactor']=wave*(1-wall[:,None])+muffled*(wall*.82)[:,None]
for delay,lvl in [(.124,.19),(.337,.13),(.63,.08)]:
 n=round(delay*rate);layers['Reactor'][n:]+=lvl*muffled[:-n,::-1]
# Laminated glass breaks on claw contact. Low frame flex, then individual fast fractures.
for f,level in [(783,.44),(784,.17),(786,.12),(801,.31),(805,.11)]:
 j=round(f*rate/24);z=np.arange(round(.31*rate))/rate
 brittle=sosfilt(butter(2,[1250,8400],fs=rate,btype='bandpass',output='sos'),fx_rng.normal(size=len(z)))
 shock=level*(brittle*np.exp(-z*74)+.56*np.sin(2*np.pi*139*z)*np.exp(-z*34)+.17*np.sin(2*np.pi*1387*z)*np.exp(-z*24))*np.minimum(1,z*1800)
 layers['Exchange'][j:j+len(z)]+=shock[:,None]*[.96,1.04]
# Wet pressure and splash reflections from the broken ceiling mains.
water=S.parent.parent/'SpyderTunnel/Source/Sump_Water.wav'
for start,offset,side,amp in [(695,1.1,-.56,.19),(698,5.3,.42,.16)]:
 put('Exchange',water,start/24,(BLAST-start)/24,amp,offset,side,.22,.12,4650,.09)
for side,band,amp in [(-.61,[330,4100],.061),(.42,[880,6500],.048)]:
 spray=sosfilt(butter(3,band,fs=rate,btype='bandpass',output='sos'),fx_rng.normal(size=length))
 envelope=smooth(695/24,702/24)*(1-smooth(864/24,871/24))*(1-.49*smooth(761/24,766/24))
 layers['Exchange']+=amp*(spray*envelope*(.84+.16*np.sin(t*7.5+side)))[:,None]*np.sqrt([1-side,1+side])
transient(801/24,178,.27,-.18)
air_foley(798/24,.41,[450,3510],.19,-.07)
put('Pack',source('Stalker/*Wet_tendril*'),808/24,.30,.26,.30,.12,.014,.061,4250)
# The exterior growl travels with the loaded shoulder. Inside the glass the pilot is close and dry.
put('Pack',source('Stalker/GOREMisc-Sound_of_a_monster_g*'),774/24,1.43,.46,.24,.27,.16,.11,3600,.11)
put('Pack',source('Stalker/*Aggressive_alien_cre*'),795/24,.48,.36,.08,.24,.045,.055,4400,.04)
put('Distress',D/'VOXScrm-A_man_shouting_in_pa-Elevenlabs.mp3',809/24,.975,.53,0,-.06,.012,.068,4400,0)
# Glass fractures spread from one physical impulse at the claw. The chip in the cockpit remains a separate cue.
for fr,hz,level in [(783,75,.30),(801,62,.49)]:
 transient(fr/24,hz,level,.21)
 z=np.arange(round(.245*rate))/rate
 brittle=sosfilt(butter(3,[1400,7900],fs=rate,btype='bandpass',output='sos'),fx_rng.standard_normal(len(z)))
 brittle*=np.exp(-z*26)*(.28+.72*np.cos(51*z+190*z*z)**4)*np.minimum(1,z*4500)
 at=fr*2000;layers['Exchange'][at:at+len(z)]+=level*.55*brittle[:,None]*[.85,1.04]
put('Pack',source('Stalker/*creature_lungi*'),607/24,.46,.41,.12,-.19,.016,.09,5400)
air_foley(607/24,.29,[260,2200],.24,.21)
put('Pack',source('Stalker/*Wet_tendril*'),603/24,.59,.23,.25,-.24,.02,.11,3200,.06)
air_foley(587/24,.36,[280,2800],.22,.37)
transient(591/24,104,.25,.34,True);transient(603/24,235,.14,-.27)
layers['Overheat']*=(1-.52*smooth(33.55,33.71)*(1-smooth(34.70,35.04)))[:,None]
gap=smooth(516/24,524/24)*(1-smooth(551/24,561/24))
layers['Pack']*=(1-.63*gap)[:,None]
put('Pack',source('Stalker/*Wet_tendril*'),541/24,.126,.14,.386,.29,.008,.046,3700)
# A continuous phrase of Subterranean Warfare puts its low attack at 3:20.940 on the reactor flash.
score=clip(D/'Subterranean Warfare.mp3',200.940-BLAST/24,N/24)
assert len(score)>=round(44*rate)
score=np.pad(score,((0,length-len(score)),(0,0)))
score=sosfilt(butter(2,32,fs=rate,btype='highpass',output='sos'),score,axis=0)
dialogue=np.maximum(smooth(7.12,7.39)*(1-smooth(9.69,10.04)),smooth(19.77,20.09)*(1-smooth(21.40,21.79)))
pov=smooth(9.53,9.83)*(1-smooth(11.43,12.07))
burst=smooth(12.17,12.41)*(1-smooth(13.68,14.07))
attack=smooth(21.55,21.95)
gain_curve=(.35+.15*smooth(14.10,17.45))*(1-.55*dialogue)*(1-.78*pov)*(1-.46*burst)*(1-.48*attack)
# The music crosses the shutter twice. Duck precisely for the scrape, wet click,
# spoken calls, and impact, then let the last phrase return under the damaged refuge.
window=(.37+.63*smooth(.10,2.60))*smooth(0,.28)*(1-smooth(42.36,44.93))
window*=1-.64*space


window*=1-.80*smooth(28.54,28.90)*(1-smooth(29.10,29.52))
window*=1-.74*smooth(35.91,36.18)*(1-smooth(37.64,38.83))
gain_curve+=.12*smooth(29.37,31.15)*(1-smooth(35.6,36.3))
gain_curve+=.065*smooth(38.4,40.3)
mid=score.mean(axis=1);speech_band=sosfilt(butter(2,[680,3200],fs=rate,btype='bandpass',output='sos'),mid)
voice=np.maximum(dialogue,smooth(808/24,810/24)*(1-smooth(831/24,837/24)))
layers['Score']=(score-(.52*voice*speech_band)[:,None])*(2.24*gain_curve*window)[:,None]
# Let the wide shot's machinery anticipate the return outside the shutter.
for f,side in [(725,-.34),(746,.29)]:
 air_foley((f-6)/24,.40,[160,1080],.18,side)
 transient(f/24,64,.19,side)
# The near swarm briefly inhales before the cut onto the downed keeper.
suction=smooth(598/24,604.5/24)*(1-smooth(605/24,609/24))
layers['Score']*=(1-.46*suction)[:,None]
# Half a second inside the hull. Perspective closes on the edit, opening again across the tail of the cry.
inside=smooth(804.7/24,805.2/24)*(1-smooth(816.5/24,818.5/24))
for name in ('Pack','Exchange','Overheat','Panic','Radio','Fire','Rotary'):
 layers[name]*=(1-.96*inside)[:,None]
air_foley(805/24,.37,[290,1640],.45,-.08)
air_foley(805.6/24,.29,[970,2900],.17,-.08)
# One small laminated glass chip touches a metal console, close and right of centre.
j=815*2000;z=np.arange(round(.125*rate))/rate
tick=(.18*np.sin(2*np.pi*2691*z)*np.exp(-69*z)+.12*np.sin(2*np.pi*5127*z)*np.exp(-131*z)+.075*np.sin(2*np.pi*1472*z)*np.exp(-112*z))
tick+=.12*fx_rng.normal(size=len(z))*np.exp(-z*850)
layers['Exchange'][j:j+len(z)]+=(tick*np.minimum(1,z*3500))[:,None]*[.72,1.13]
air_foley(915/24,.23,[190,910],.13,-.25)

# Preserve a quiet breath of interior air as the hand finds the sleeve.
quiet=smooth(989/24,1014/24)
for stem in layers.values():stem*=(1-quiet)[:,None]
room=sosfilt(butter(2,[78,460],fs=rate,btype='bandpass',output='sos'),fx_rng.standard_normal((length,2)),axis=0)
layers['Exchange']+=room*(.072*quiet*(.7+.3*smooth(44.8,46.5)))[:,None]
# Pressure travels through the glass before the animal behind it comes into focus.
put('Pack',source('Stalker/*monster_slow_exhale*'),46.40,2.76,.14,.57,.43,.61,.46,1250)
put('Pack',source('Stalker/*alien_monster_opens*'),47.78,1.22,.19,.31,.44,.22,.32,2350)
# The creature recedes behind the glass as the two cross into the service passage.
# A dragged tooth loads the canopy, then the same friction is heard through the
# wired observation glass. It develops under pressure and dies when it releases.
for at,duration,gain,pan in [(790/24,.75,.075,.26),(1141/24,1.38,.094,.41),(1269/24,.64,.025,.35)]:
 z=np.arange(round(duration*rate))/rate;v=z/duration
 freq=126+48*np.sin(np.pi*v)+15*v;phase=np.cumsum(freq)*2*np.pi/rate
 bow=.46*np.sin(phase)+.28*np.sin(phase*2.94)+.11*np.sin(phase*5.08)
 grit=sosfilt(butter(2,[390,2100],fs=rate,btype='bandpass',output='sos'),fx_rng.standard_normal(len(z)))
 wave=(bow+.32*grit)*np.sin(np.pi*v)**1.5*(.77+.23*np.sin(phase*.047))
 j=round(at*rate);layers['Exchange'][j:j+len(z)]+=gain*wave[:,None]*np.sqrt([1-pan,1+pan])
# Boot soles on the dry sill and the fabric of the guiding hand are soft, close sounds.
for frame,side in [(1091,.14),(1106,.11),(1172,-.20),(1191,-.16),(1236,.09),(1248,-.06),(1260,.08),(1273,-.07),(1285,.11),(1298,-.05),(1311,.14)]:
 air_foley(frame/24,.16,[100,560],.041,side)
air_foley(1203/24,.43,[390,1640],.035,-.07)
# Distance past the shutter: weight and cloth travel with two walking cadences.
for n,pan in [(1302,-.17),(1309,.15),(1320,-.16),(1329,.17),(1345,-.13),(1351,.13),(1364,-.10),(1371,.12),(1386,-.13),(1397,.15),(1408,-.12),(1420,.14),(1432,-.10)]:
 air_foley(n/24,.23,[75,510],.048,pan)
for n in (1214,1240,1283,1429):air_foley(n/24,.27,[380,1610],.029,.07)
for n,l in [(584,.13),(594,.17),(600,.22),(1249,.04),(1320,.042),(1447,.036)]:
 air_foley(n/24,.29,[290,2180],l,.09)
# Cloth and shallow breathing take over as the last pair leaves the battle behind.
for n,level,side in [(1222,.027,-.21),(1250,.023,.17),(1294,.019,-.17),(1394,.024,.12),(1436,.032,-.10)]:
 air_foley(n/24,.47,[170,1090],level,side)
air_foley(1444/24,.18,[610,2460],.025,.08)
# A brief pressure loss on the soldier's impact leaves space for the material hit.
shock=smooth(607/24,608.5/24)*(1-smooth(610.8/24,614.5/24))
for stem in ('Exchange','Fire','Pack','Score'):layers[stem]*=(1-.51*shock)[:,None]
transient(608.7/24,81,.68,-.08)
put('Pack',source('Stalker/*Wet_tendril*'),609/24,.35,.47,.18,-.07,.002,.16,3900,.035)
# The dying metal resonance starts behind the listeners and traverses three bays overhead.
startf,stopf=1409,1463;z=np.arange((stopf-startf)*2000)/rate;v=np.linspace(0,1,len(z));env=np.minimum(1,z/.19)*np.clip((z[-1]-z)/.11,0,1)
freq=134+31*np.sin(v*np.pi)+8*np.sin(v*8.6);phase=np.cumsum(freq)*2*np.pi/rate
noise=sosfilt(butter(2,[480,2370],fs=rate,btype='bandpass',output='sos'),fx_rng.standard_normal(len(z)))
wave=(.30*np.sin(phase)+.19*np.sin(2.94*phase)+.066*np.sin(5.06*phase)+.30*noise)*env*(.61+.39*np.sin(v*np.pi*3.3)**2)
# Overhead conduction spreads into the next panel; its last vibration is very short.
wave+=.08*np.exp(-((v-.904)/.025)**2)*np.sin(phase*3.69)
wave*=.145;az=.61-1.02*v+.18*np.sin(np.pi*v)
stereo=np.c_[np.sqrt(1-az)*wave,np.sqrt(1+az)*wave]
offset=round(rate*.012);stereo[offset:,0]+=.16*wave[:-offset];stereo[offset*2:,1]+=.12*wave[:-offset*2]
overhead=np.zeros_like(layers['Exchange']);overhead[startf*2000:stopf*2000]=stereo
# Only a little machinery leaks through in the pause after the panel goes still.
layers['Exchange']*= (1-.57*smooth(1461/24,1474/24))[:,None]
end=(1-smooth((N-16)/24,N/24))[:,None]
for stem in layers.values():stem*=end
# Include the spatial fold-down in the mastered film. In Sequencer this sound has a moving source.
mix=sum(layers.values())+overhead
# Shared, stereo-linked gain keeps the printed mix and the individual stems in phase.
from scipy.ndimage import minimum_filter1d
peak=np.max(np.abs(mix).reshape(-1,240,2),axis=(1,2))
target=np.minimum(1,.86/np.maximum(peak,1e-8))
target=minimum_filter1d(target,9,mode='nearest')
for j in range(1,len(target)):target[j]=min(target[j],1-(1-target[j-1])*.955)
linked=np.interp(np.arange(length),np.arange(len(target))*240+120,target)[:,None]
# Preserve the historical printing level of the production effects.
ref_peak=np.max(np.abs(mix-layers['Score']+layers['Score']/2.24))
gain=min(1,.86/ref_peak)
linked=np.minimum(1,linked/gain)
for stem in layers.values():stem*=linked
mix=sum(layers.values())+overhead*linked
write(D/'OverheadDry.wav',rate,np.rint(wave*linked[startf*2000:stopf*2000,0]*gain*32767).astype('int16'))
for name,stem in {**layers,'Mix':mix}.items():
 if name in ('Charge','Discharge'):
  f=CHARGE_FRAME if name=='Charge' else DISCHARGE_FRAME
  n=len(clip(charge if name=='Charge' else beam,0,10));stem=stem[f*2000:f*2000+n]
 write(D/(name+'.wav'),rate,np.rint(stem*gain*32767).astype('int16'))
sr,first=read(S/'Runner_Mix.wav');assert sr==rate
_,last=read(D/'Mix.wav');write(D/'PerformanceMix.wav',sr,last)
from relief_story_sound import sound,conform
sound();conform()
print('Effects print',len(last)/sr,'s, peak',round(20*np.log10(np.abs(mix).max()*gain),2),'dBFS')
