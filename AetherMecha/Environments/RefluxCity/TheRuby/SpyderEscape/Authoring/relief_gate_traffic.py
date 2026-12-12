"""Carry the runners' actual planted run cycles through the shutter and along the refuge landing."""
import math
import unreal as u
from relief_cues import citizen,CIV,ramp
def install(body,actors,root,key,clear):
    for i in (1,6,8,9,11,15,17,20):
        b=next(v for k,v in root.items() if k.startswith('Night shift %02d |'%i))
        t=b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0];s=t.get_sections()[0];chs=s.get_all_channels()
        first=next(f for f in range(720) if citizen(i,f/24)[1]>=2670)
        x,y,z=citizen(i,first/24);v=249 if i==9 else CIV[i][4];cycle=(165+i%4*5.9)/v*24
        gate_t=first+(2793-y)/v*24
        def pos(f):
            dt=(f-first)/24;d=v*dt
            side=(1 if x>=0 else -1)
            if i==9:
                # Clear the stream, then notice the keeper and circle back along the left jamb.
                depart=ramp(f,first+46,first+106)
                outward=min(d,568.)
                if d>476:outward=476+92*(1-math.exp(-(d-476)/92))
                ret=ramp(f,532,606)
                return (x-136*depart*(1-ret),y+outward*(1-ret)+(2870-y)*ret,4.)
            lane=(i%3-1)*37 if i!=8 else 24
            return (x+lane*ramp(d,165,779),y+d,4.)
        # Remove only the original slowdown. Refuge reaction coverage resumes on the far side of an exterior cut.
        end=703 if i==8 else 652 if i==9 else int(gate_t+24*7.0)
        for c in (chs[0],chs[1],chs[2],chs[5]):
            for k in list(c.get_keys()):
                if first<=k.get_time().frame_number.value< (end if i in (8,9) else 898):c.remove_key(k)
        for f in range(first,end):
            px,py,pz=pos(f);nx,ny,_=pos(f+1)
            if i==9 and f>510:yaw=-165*ramp(f,510,554)
            else:yaw=-math.degrees(math.atan2(nx-px,max(.01,ny-py)))
            if i==9 and f>=606:yaw=-157
            for c,val in zip((chs[0],chs[1],chs[2],chs[5]),(px,py,pz,yaw)):key(c,f,val)
        if i not in (8,9):
            for f,point in [(897,pos(end-1)),(898,citizen(i,898/24))]:
                for c,v0 in zip(chs[:3],point):key(c,f,v0)
        if i==8:
            # She has already cleared the shot as the shutter comes down.
            for f in range(end,721):
                for c,val in zip(chs[:3],pos(f)):key(c,f,val)
        track=b.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0]
        sections=track.get_sections()
        original=next(s for s in sections if s.get_start_frame()==0)
        params=original.params;asset=params.animation
        # Use an entire stride sampled from this performer's own approach at full speed.
        # Subsections avoid resampling the pose at a different skeleton or foot length.
        for j in list(sections):
            if j!=original and i==9 and first<=j.get_start_frame()<720:
                track.remove_section(j);continue
            if j!=original and j.get_start_frame()>=first and j.get_start_frame()<end:
                if j.get_end_frame()>end:j.set_start_frame(end)
                else:track.remove_section(j)
        original.set_end_frame(first)
        cycles_end=min(end,first+55) if i==9 else end
        run=track.add_section();run.set_range(first,cycles_end);p=run.params;p.animation=asset
        stride_tick=round(1000*cycle);p.start_frame_offset=u.FrameNumber(first*1000-3*stride_tick)
        length=round(asset.sequence_length*24000)
        p.end_frame_offset=u.FrameNumber(max(0,length-(first*1000-2*stride_tick)));run.params=p
        if i==9:
            # Settle into the existing performance inside the room; bring the farewell forward at its original time.
            settle=track.add_section();settle.set_range(cycles_end,720);p=settle.params;p.animation=asset
            p.start_frame_offset=u.FrameNumber(cycles_end*1000);settle.params=p
        print('GATE RUN',i,first,round(gate_t),cycles_end)

