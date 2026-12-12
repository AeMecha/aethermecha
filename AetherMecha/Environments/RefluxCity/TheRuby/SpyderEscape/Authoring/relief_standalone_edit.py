"""Picture and sound edit for Lock_Nine.mp4, in the original performance's 24 fps frames."""
from pathlib import Path

# Frame ranges are half-open source frames at 24 fps. Keep the approved edit as a subsequence.
CUTS=(
    ('market',0,40,'The exchange'),('market',40,110,'The market empties'),('body',40,140,'The cable trench'),
    ('insert',351,423,'The second crossing'),('body',140,351,'The keeper'),
    ('body',427,485,'The discharge'),('insert',179,213,'Crossfire at the exchange'),
    ('insert',517,562,'Holding the broken line'),('body',485,562,'Throwing the shoulder clear'),
    ('body',351,423,'The counterattack'),('body',562,805,'The breach'),('body',805,880,'The reactor'),
    ('body',880,1488,'The refuge'))
RANGES=tuple((lo,hi) for _,lo,hi,_ in CUTS)
def picture_frame(source):
    elapsed=0
    for kind,lo,hi,_ in CUTS:
        if kind=='body' and lo<=source<hi:return elapsed+source-lo
        elapsed+=hi-lo
    raise ValueError(source)

FRAMES=sum(end-start for start,end in RANGES)


def audio():
    import numpy as np
    from scipy.io.wavfile import read,write
    from scipy.signal import butter,sosfilt,resample_poly
    from relief_story_sound import sample
    d=Path(__file__).resolve().parents[1]/'Source/Relief'
    sr,m=read(d/'PerformanceMix.wav');rs,s=read(d/'Score.wav')
    assert sr==rs==48000 and m.shape==s.shape
    frame=sr//24
    fx=(m.astype(float)-s)/32768.
    _,room=read(d/'Exchange.wav')
    def smooth(t):
        t=np.clip(t,0.,1.);return t*t*(3.-2*t)
    t=np.arange(len(fx))/sr
    # Keep the original dialogue, environment and action around the edit.
    chip=smooth((t-815/24+.006)/.006)*(1-smooth((t-815/24-.089)/.060))
    fx-=chip[:,None]*room/32768.
    # The old overhead oscillator was added outside the stems. The last hall
    # contains only Exchange, so its clean stem recovers the uncluttered room.
    fx[1384*frame:]=room[1384*frame:]/32768.
    def place(stereo,start):
        size=min(len(stereo),len(fx)-start)
        fx[start:start+size]+=stereo[:size]
    def band(signal,low,high):
        return sosfilt(butter(2,[low,high],fs=sr,btype='bandpass',output='sos'),signal)
    def moving_source(path,offset,duration,stretch,low,high,level,first,last,attack,tail):
        a=sample(path,offset,duration).mean(1)
        a=band(resample_poly(a,stretch,100),low,high)
        t=np.arange(len(a))/sr;pan=first+(last-first)*smooth(t/t[-1])
        a*=level/max(.001,np.max(np.abs(a)))*smooth(t/attack)*smooth((t[-1]-t)/tail)
        return np.column_stack([a*np.sqrt(1-pan),a*np.sqrt(1+pan)])
    lib=Path('/home/jasonr/Music/FX/AetherMecha/Creatures/Stalker')
    # Keep the full attack of her original recording in the opening shot. Early
    # reflections move the much quieter tail across the concrete exchange.
    shriek=moving_source(d/'VOXScrm-A_young_woman_scream-Elevenlabs.mp3',.08,1.47,100,180,5350,.45,-.16,-.07,.030,.18)
    cry_start=round(.58*sr)
    close=moving_source(next(lib.glob('*alien_monster_opens*')),.57,1.50,104,90,2100,.11,.10,.07,.12,.27)
    place(close,714*frame)
    # A low exhale crosses over the listeners. A quieter answer returns off
    # the far wall after the direct presence has started to pass.
    breath=moving_source(next(lib.glob('monster_slow_exhale*')),.36,2.65,124,55,1650,.19,.61,-.48,.33,.59)
    place(breath,1400*frame);place(breath[:,::-1]*.27,1400*frame+round(.38*sr))
    grit=moving_source(next(lib.glob('*Wet_tendril*')),.16,.95,155,420,2100,.071,.27,-.39,.15,.32)
    place(grit,1424*frame)
    # The insert repurposes source frames. Rebuild their surround from the exchange,
    # rather than carrying the old offscreen rifle and charging cues across the cut.
    # A shadow crosses the tin before the audience sees the next runner.
    # Pan the scrape ahead of the reflected light falling away.
    pass_by=moving_source(d/'OverheadDry.wav',.69,.55,118,320,2350,.135,-.73,.38,.06,.13)
    place(pass_by,125*frame)
    original=fx.copy()
    section=slice(351*frame,423*frame)
    fx[section]=room[section]/32768.*.55
    # Rebuild the shoulder struggle against the room before bringing the pilot forward.
    reload=slice(485*frame,562*frame)
    blend=smooth(np.arange(77*frame)/(4*frame))[:,None]
    fx[reload]=(1-blend)*fx[reload]+blend*room[reload]/32768.*.65
    pilot=moving_source(d/'HMNBrth-Man_struggling_to_ca-Elevenlabs.mp3',0.,2.48,100,85,6700,.46,-.09,.04,.008,.06)
    place(pilot,488*frame)
    place(.10*pilot[:,::-1],488*frame+round(.047*sr))
    scrape=moving_source(d/'OverheadDry.wav',.32,.72,93,360,4300,.13,.04,.34,.08,.12)
    place(scrape,522*frame)
    # The pilot remains in the centre; the expelled animal sweeps out past the camera.
    from relief_rider_cues import RELEASE,TOUCHDOWN
    # A voiced snarl on the first extension, followed by a lower rasp on
    # the way down. Leave a short breath of space before the concrete hit.
    yowl=moving_source(next(lib.glob('*vicious_alien_creatu-Elevenlabs-2*')),0,1.0,88,92,6800,.62,-.12,.46,.009,.085)
    place(yowl,RELEASE[0]*frame);place(.11*yowl[:,::-1],RELEASE[0]*frame+round(.056*sr))
    rasp=moving_source(next(lib.glob('GOREMisc-Sound_of_a_monster_g*')),1.36,.54,92,75,3200,.24,.19,.52,.026,.11)
    place(rasp,(TOUCHDOWN[0]-13)*frame)
    grip=moving_source(next(lib.glob('*vicious_alien_creatu-Elevenlabs-1*')),0,1.0,109,80,5000,.48,-.23,-.02,.014,.12)
    place(grip,370*frame);place(.12*grip[:,::-1],372*frame)
    # First object stress and then the exterior voice on the compromised canopy.
    glass=moving_source(d/'GLASBrk-glass_cracks-Elevenlabs.mp3',.22,2.18,100,260,12600,.61,-.22,.16,.008,.15)
    shell=moving_source(d/'CREAInsc-MON_GLB_DEATH_Creatu-Elevenlabs.mp3',0.,1.84,100,110,5500,.35,.43,.14,.024,.14)
    place(glass,783*frame-round(.58*sr));place(shell,779*frame)
    # One prominent brittle transient as the stressed laminate finally gives.
    snap=moving_source(d/'GLASBrk-glass_cracks-Elevenlabs.mp3',.77,.39,88,510,11300,.54,-.11,-.06,.003,.08)
    place(snap,801*frame-round(.026*sr))
    pieces=[]
    last_tail=None
    for kind,lo,hi,_ in CUTS:
        source=fx if kind=='body' else original
        clip=source[lo*frame:hi*frame].copy()
        if kind=='insert' and lo in (179,517):
            # These cuts change vantage within the exchange. The reports follow the
            # actual muzzle frames at each position, including the far side of the line.
            from relief_cues import rounds
            clip=room[lo*frame:hi*frame].astype(float)/32768.*.73
            path=next(Path('/home/jasonr/Music/FX/AetherMecha/Weapons/Machine Guns').glob('*Three_slow*'))
            for i,pan in enumerate((-.34,.18,-.63,.58,.26,-.44)):
                report=moving_source(path,.176,.39,96+i*2,95,5200+190*i,.18 if i in (1,5) else .13,pan,pan,.002,.095)
                for tick in rounds(i):
                    if lo<=tick<hi:
                        at=(tick-lo)*frame;n=min(len(report),len(clip)-at)
                        clip[at:at+n]+=report[:n]
        if kind=='insert' and lo==351:
            # Stay at floor level with the second woman. Let the sound drift
            # away toward the gutter in the same direction as her boots.
            begin=(377-lo)*frame
            clip[begin:]=room[377*frame:hi*frame].astype(float)/32768.*.65
            for marker,path,off,dur,stretch,low,high,level,left,right in (
                (379,d/'OverheadDry.wav',.74,.41,134,290,2600,.11,.03,-.08),
                (392,next(lib.glob('*Wet_tendril*')),.18,.72,121,110,2600,.19,.10,-.27),
                (404,d/'OverheadDry.wav',.29,.60,122,210,3000,.17,-.09,-.46)):
                drag=moving_source(path,off,dur,stretch,low,high,level,left,right,.025,.12)
                for delay,gain in ((0,1.),(.086,.16)):
                    at=(marker-lo)*frame+round(delay*sr);size=min(len(drag),len(clip)-at)
                    clip[at:at+size]+=gain*drag[:size]
        if kind=='market' and lo==40:
            # The rider and his lamp keep the previous wide shot's time.
            clip=original[32*frame:102*frame].copy()
            from runner_exchange_sound import exchange_footfalls
            walker=exchange_footfalls(lo,hi)
            clip+=walker*.31
        if last_tail is not None:
            fade=smooth(np.linspace(0.,1.,720))[:,None]
            clip[:720]=clip[:720]*fade+last_tail*(1-fade)
        end=hi*frame
        end=102*frame if kind=='market' and lo==40 else end
        last_tail=source[end:end+720]
        pieces.append(clip)
    effects=np.concatenate(pieces)
    # Keep the listener's cry continuous across the change of camera and source time.
    for delay,level,voice in ((0,1.,shriek),(.084,.12,shriek[:,::-1]),(.201,.06,shriek)):
        at=cry_start+round(delay*sr)
        effects[at:at+len(voice)]+=level*voice
    # The master jumps from source 350 to 427. Lay the real pressure swell across
    # this join in master time and hand its crest directly to the sustained beam.
    # Start with the motor catching, then let its upper harmonics arrive.
    ignition=picture_frame(445)*frame
    cue=picture_frame(328)*frame
    charge=sample(d/'Charge.wav',.10,2.70)
    charge=resample_poly(charge,ignition-cue,len(charge),axis=0)
    charge=charge[:ignition-cue]
    progress=np.linspace(0.,1.,len(charge))
    charge*=((.65+.35*progress)*smooth(progress/.065)*smooth((1-progress)/.024))[:,None]
    charge*=.51/max(.001,np.abs(charge).max())
    effects[cue:ignition]+=charge
    # Carry the full supplied recording across the edit. Its initial hard transient
    # precedes the longer low-frequency bloom by two frames.
    slam=sample(d/'CREAMnstr-SLAM_tentacle_a_gian-Elevenlabs.mp3',0,1.48)
    anchor=round(.071*sr);start=picture_frame(405)*frame-anchor
    slam=slam.copy();slam*=.62/max(.001,np.max(abs(slam)))
    slam*=smooth(np.arange(len(slam))/(.004*sr))[:,None]
    effects[start:start+len(slam)]+=slam
    delay=round(.094*sr);effects[start+delay:start+delay+len(slam)]+=.12*slam[:,::-1]
    # The shoulder rider lands in an earlier master shot. Place the attached
    # recording after the edit so its decay can cross the cut into the grab.
    landing=picture_frame(TOUCHDOWN[0])*frame-anchor
    floor_hit=sosfilt(butter(2,7300,fs=sr,btype='lowpass',output='sos'),slam,axis=0)*[.69,.87]
    effects[landing:landing+len(slam)]+=floor_hit
    # The suit's low impact remains under a short, wider return from the flooded deck.
    rng=np.random.default_rng(557)
    ts=np.arange(round(.66*sr))/sr
    water=np.zeros((len(ts),2))
    for j in range(3):
        noise=rng.standard_normal(len(ts))
        air=band(noise,(260,710,1500)[j],(1650,3400,6100)[j])
        env=(1.-np.exp(-ts*(115.-28*j)))*np.exp(-ts*(8.+2*j))
        at=np.maximum(0.,ts-.14)
        env+=.26*(1.-np.exp(-at*42.))*np.exp(-at*8.7)
        swash=air*env
        water+=np.outer(swash,np.sqrt([.74+j*.06,1.26-j*.06]))
    water*=.18/max(.001,abs(water).max())
    contact=picture_frame(TOUCHDOWN[0])*frame
    effects[contact:contact+len(water)]+=water
    echo=round(.069*sr)
    effects[landing+echo:landing+echo+len(slam)]+=.11*floor_hit[:,::-1]
    # The reactor accent belongs to the battle. Across the door cut the supplied
    # shelter cue takes over, while the aftershock and room effects continue independently.
    from relief_cues import SHELTER
    start=78.05-picture_frame(868)/24
    song=sample(d/'Biomechanical Collapse.mp3',start,FRAMES/24+.05)[:len(effects)]
    assert len(song)==len(effects)==FRAMES*frame
    music=.50*sosfilt(butter(2,30,fs=sr,btype='highpass',output='sos'),song,axis=0)
    entrance=picture_frame(SHELTER)*frame
    onset=entrance-round(.20*sr)
    handover=round(1.30*sr)
    phase=smooth(np.arange(len(music)-onset)/handover)
    shelter=sample(d/'GOREMisc-Dark_horror_backgrou-Elevenlabs.mp3',.55,(len(music)-onset)/sr+.03)[:len(phase)]
    assert len(shelter)==len(phase)
    music[onset:]*=np.cos(phase*np.pi/2)[:,None]
    music[onset:]+=.47*shelter*np.sin(phase*np.pi/2)[:,None]
    # A short release leaves the final breath audible in the dark.
    edge=np.linspace(0.,1.,288)[:,None];music[:288]*=edge;music[-round(.62*sr):]*=smooth(np.linspace(1.,0.,round(.62*sr)))[:,None]
    mix=effects+music
    trim=min(1.,.94/np.abs(mix).max())
    write(d/'LockNine_Standalone.wav',sr,np.rint(mix*trim*32767).astype('<i2'))
    print('Battle score gain %.2f dB, programme peak %.2f dBFS, %d samples'%(20*np.log10(.50*trim),20*np.log10(abs(mix).max()*trim),len(mix)))

if __name__=='__main__':
    audio()
    from relief_contact_sound import build
    build()

