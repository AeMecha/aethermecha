from pathlib import Path
import json,math
import unreal as u
from relief_cues import TOTAL
def install(root,body,clear,key,assets):
    folder=Path(__file__).resolve().parents[1]/'Source/Relief'
    rows=json.loads((folder/'LockNine_WarningBlocking.json').read_text())
    ids=rows['ids'];contacts=set(rows['feeding']);frames=rows['frames']
    assert rows['clearance']>3
    for i in range(62):
        name='Unit Two swarm | %02d'%i
        if i not in ids:
            for label,parts in [(name,('Hide','Marrow','Alloy','Eyes','Feelers')),('Pressure front | %02d'%i,('Bone','Hull','Embers','Dust'))]:
                for part in parts:
                    c=root[label+' | '+part].find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0]
                    clear(c);c.add_key(u.FrameNumber(0),False)
            continue
        # Restore the keyed visibility for any animal that moved back into a lane on a reblock.
        for label,parts in [(name,('Hide','Marrow','Alloy','Eyes','Feelers')),('Pressure front | %02d'%i,('Bone','Hull','Embers','Dust'))]:
            for part in parts:
                b=root[label+' | '+part]
                sections=b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()
                start=min(s.get_start_frame() for s in sections);stop=max(s.get_end_frame() for s in sections)
                c=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0];clear(c)
                for f,v in ((0,False),(start,True),(stop,False)):c.add_key(u.FrameNumber(f),v)
        j=ids.index(i);feeds=i in contacts
        tr=root[name].find_tracks_by_type(u.MovieScene3DTransformTrack)[0];s=tr.get_sections()[0];ch=s.get_all_channels()
        # Bounded geometry caches contain their own limb, jaw, and lash performance.
        for k in (0,1,2,5):clear(ch[k])
        end=min(len(frames),s.get_end_frame()-698)
        for t in range(end):
            x,y,z,yaw=frames[t][j]
            for k,v in zip((0,1,2,5),(x,y,z,yaw)):key(ch[k],t+698,v)
        pace=sum(math.dist(frames[f][j][:2],frames[f+1][j][:2]) for f in range(66))/66*24
        rate=min(1.22,max(.28,pace/(150*.8)))
        for part in ('Hide','Marrow','Alloy','Eyes','Feelers'):
            b=root[name+' | '+part];track=b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0]
            secs=track.get_sections();hi=max(sec.get_end_frame() for sec in secs)
            for sec in secs:track.remove_section(sec)
            intervals=[(698,798,True),(798,hi,False)] if feeds else [(698,hi,False)]
            for lo,stop,feeding in intervals:
                s=track.add_section();s.set_range(lo,stop);p=s.params;p.geometry_cache_asset=assets[part,feeding]
                p.play_rate=(.77+.075*(j%6)) if feeding else rate
                p.first_loop_start_frame_offset=u.FrameNumber((41+(j*17)%43 if feeding else (5*i)%16)*1000);s.params=p
