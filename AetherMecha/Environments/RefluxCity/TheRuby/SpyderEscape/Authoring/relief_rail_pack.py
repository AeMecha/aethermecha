"""Two ground stalkers overtake the walker on opposite sides of the switchboard."""
import math
import unreal as u

def install(route,body,actors,root,A,prop,visibility,key,clear):
    for i,(offset,depth,yaw,scale,phase) in enumerate(((103,-20,-16,.73,3),(-185,-19,17,.79,11))):
        label='Lock Nine standalone | switchboard flank '+str(i+1)
        lane=actors.get(label) or A.spawn_actor_from_class(u.TargetPoint,u.Vector())
        lane.set_actor_label(label);lane.set_folder_path('Lock Nine/Standalone');lane.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        binding=root.get(label) or body.add_possessable(lane)
        tr=next(iter(binding.find_tracks_by_type(u.MovieScene3DTransformTrack)),None) or binding.add_track(u.MovieScene3DTransformTrack)
        sec=next(iter(tr.get_sections()),None) or tr.add_section();sec.set_range(46,105);chs=sec.get_all_channels()
        for ch in chs:clear(ch)
        for f in range(46,105):
            x,y,z=route(26,f)[:3];u0=(f-65)/24.
            side=1 if i==0 else -1
            row=(x+offset+side*(8.*u0+2.4*math.sin(1.9*u0)),y+depth+(34.+8*i)*u0,z,0.,0.,yaw+4.*math.sin(1.2*u0),scale,scale,scale)
            for ch,v in zip(chs,row):key(ch,f,v)
        for part in ('Hide','Marrow','Alloy','Eyes','Feelers'):
            ob,b=prop('switchboard hunter %d | '%(1+i)+part,u.GeometryCacheActor,lane)
            gc=u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Set/GC_Pack_'+part);assert gc
            c=ob.get_geometry_cache_component();c.set_geometry_cache(gc);c.set_lighting_channels(True,True,False);c.set_cast_shadow(True)
            visibility(b,[(0,False),(50,True),(102,False)])
            tr=next(iter(b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or b.add_track(u.MovieSceneGeometryCacheTrack)
            for s in tr.get_sections():tr.remove_section(s)
            s=tr.add_section();s.set_range(46,105);p=s.params;p.geometry_cache_asset=gc;p.play_rate=.68+.13*i
            p.first_loop_start_frame_offset=u.FrameNumber(phase*1000);s.params=p

