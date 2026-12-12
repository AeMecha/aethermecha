"""Match the moving pack to the measured travel time of the shock and hand it to the breakup caches."""
import math,json
from pathlib import Path
import unreal as u
def install(body,actors,root,key,clear):
    d=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/LockNine_BlastTraffic.json').read_text())
    start=d['start'];frames=d['frames']
    def visibility(b,a,z):
        c=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0];clear(c)
        for f,val in [(0,False),(a,True),(z,False)]:c.add_key(u.FrameNumber(f),val)
    for j,(i,hit,size) in enumerate(zip(d['ids'],d['hit'],d['size'])):
        name='Unit Two swarm | %02d'%i
        b=root[name];sec=b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0];sec.set_end_frame(hit)
        ch=sec.get_all_channels()
        for c in (ch[0],ch[1],ch[2],ch[5]):
            for k in list(c.get_keys()):
                if k.get_time().frame_number.value>=start:c.remove_key(k)
        for f in range(start,hit):
            x,y,yaw=frames[f-start][j]
            for c,val in zip((ch[0],ch[1],ch[2],ch[5]),(x,y,4.2,yaw)):key(c,f,val)
        anchor=actors['Swarm ash anchor %02d'%i]
        anchor.modify();anchor.set_actor_location_and_rotation(u.Vector(x,y,4.2),u.Rotator(yaw=yaw),False,False)
        # Read the run speed per eight frames and advance the same gait phase for all five render layers.
        for part in ('Hide','Marrow','Alloy','Eyes','Feelers'):
            b=root[name+' | '+part];tr=b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0]
            prev=max(tr.get_sections(),key=lambda s:s.get_end_frame())
            p=prev.params;a=p.geometry_cache_asset
            phase=(p.first_loop_start_frame_offset.value/1000+(start-prev.get_start_frame())*p.play_rate)%16
            prev.set_end_frame(start);visibility(b,698,hit)
            for lo in range(start,hit,8):
                hi=min(hit,lo+8);travel=sum(math.dist(frames[k-start][j][:2],frames[k+1-start][j][:2]) for k in range(lo,hi))
                s=tr.add_section();s.set_range(lo,hi);p=s.params;p.geometry_cache_asset=a
                p.play_rate=max(.10,min(1.36,travel*24/((hi-lo)*168*size)))
                p.first_loop_start_frame_offset=u.FrameNumber(round(phase*1000));phase=(phase+(hi-lo)*p.play_rate)%16;s.params=p
        for part in ('Hull','Bone','Embers','Dust'):
            name2='Pressure front | %02d | '%i+part
            b=root[name2];tr=b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0]
            s=tr.get_sections()[0];s.set_range(hit,min(902,hit+32));visibility(b,hit,min(902,hit+32))
            if part=='Bone':actors[name2].get_geometry_cache_component().set_default_custom_primitive_data_float(0,hit)

