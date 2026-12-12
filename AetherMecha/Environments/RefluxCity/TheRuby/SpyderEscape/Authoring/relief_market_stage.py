"""Block the evacuation in its own shot sequence and play a power sag down the aisle."""
import math
import unreal as u
from relief_market_run import routes,FRAMES
from relief_cues import CIV,ramp
def install(body,root,actors,take,key,clear):
    for i,path in routes().items():
        b=next(b for name,b in root.items() if name.startswith('Night shift %02d |'%i))
        tr=b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0]
        ch=tr.get_sections()[0].get_all_channels()
        for c in (ch[0],ch[1],ch[5]):
            for k in list(c.get_keys()):
                if k.get_time().frame_number.value<=FRAMES:c.remove_key(k)
        for f,(x,y) in enumerate(path[:-1]):
            nx,ny=path[f+1];angle=-math.degrees(math.atan2(nx-x,max(.002,ny-y)))
            if i==7:angle-=28.*(1.-ramp(f,29,45))
            for c,val in zip((ch[0],ch[1],ch[5]),(x,y,angle)):key(c,f,val)
        # The source skeleton and the clothing stay paired. Sample a long
        # steady-speed passage rather than looping a few poses at every step.
        track=b.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        original=min(track.get_sections(),key=lambda s:s.get_start_frame())
        normal=original.params.animation
        if i==7:normal=take('A_VR_Resident7')
        if i==8:normal=take('A_WrenAlarmCrowd')
        if i==9:normal=take('A_VR_Resident9')
        if i==14:normal=take('A_VR_Resident14')
        for sec in list(track.get_sections()):track.remove_section(sec)
        start=0
        if i==7:
            s=track.add_section();s.set_range(0,40);p=s.params;p.animation=take('A_SoloOpeningListener');s.params=p;start=40
        source=round(24*(CIV[i][3]+1.28))+(i*7)%14
        if i==9:source=191
        last=round(normal.sequence_length*24)
        # Both fallen runners retain their full falling takes in the later ensemble.
        # For a short lead-in use a running take on the same original body.
        if i==16:
            normal=take('A_VR_Resident0');source=110
        sec=track.add_section();sec.set_range(start,FRAMES);p=sec.params;p.animation=normal
        travel=math.dist(path[start],path[-1])*24/(FRAMES-start)
        rate=max(.77,min(1.12,travel/(249. if i==9 else CIV[i][4])))
        p.play_rate=u.MovieSceneTimeWarpExtensions.make_time_warp(rate)
        p.start_frame_offset=u.FrameNumber(source*1000);sec.params=p
        assert source+(FRAMES-start)*rate<last
        if i in (14,16):
            # Stay in view until their exits; the later attack angles own the captures.
            vs=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0]
            clear(vs);vs.set_default(True);vs.add_key(u.FrameNumber(0),True)
    banks=[('Vault reflected light 160',1600,10),('Exchange | escape aisle -381',790,22),('Market pool | (-774, -470)',1020,36),
           ('Market pool | (797, -255)',1020,47),('Exchange | escape aisle 45',820,62),('Market pool | (-780, 10)',1020,77),
           ('Market pool | (842, 395)',1020,92),('Exchange | escape aisle 531',630,100)]
    for n,level,off in banks:
        b=root[n]
        tr=next(tr for child in b.get_child_possessables() for tr in child.find_tracks_by_type(u.MovieSceneFloatTrack) if str(tr.get_property_name())=='Intensity')
        c=tr.get_sections()[0].get_all_channels()[0];clear(c)
        for t,m in [(0,.83),(off-2,.82),(off,.14),(off+3,.34),(off+5,.71),(off+8,.37),(off+13,.57),(off+18,.36),(110,.36)]:
            if t<=FRAMES:key(c,t,level*m)
    for j,off in enumerate((12,38,52,74,93)):
        name='Breaker bank %d'%j
        ch=root[name+' | opal lens'].find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0]
        clear(ch)
        for f,v in ((0,True),(off,False),(off+4,True),(off+11,False)):ch.add_key(u.FrameNumber(f),v)
        tr=next(t for c in root[name+' | local spill'].get_child_possessables() for t in c.find_tracks_by_type(u.MovieSceneFloatTrack) if str(t.get_property_name())=='Intensity')
        ch=tr.get_sections()[0].get_all_channels()[0];clear(ch)
        for f,k in ((0,245),(off-1,245),(off,18),(off+4,172),(off+8,143),(off+11,9)):key(ch,f,k)

