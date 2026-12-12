"""Floodwater and pale chips escape on the camera-facing side of the first cab's ground contact."""
import unreal as u
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/'
def install(body,actors,root,A,key,clear):
    for j,(x,y,angle,width,height) in enumerate([(-714,1078,-79,3.3,4.1),(-632,1093,38,2.8,3.3),(-806,1176,-112,2.9,3.0)]):
        label='Lock Nine standalone | water lifted by the cab '+str(j)
        o=actors.get(label) or A.spawn_actor_from_class(u.GeometryCacheActor,u.Vector())
        o.set_actor_label(label);o.set_folder_path('Lock Nine/Standalone')
        o.set_actor_location_and_rotation(u.Vector(x,y,8.),u.Rotator(yaw=angle),False,False)
        o.set_actor_scale3d(u.Vector(width,width,height));o.set_actor_hidden_in_game(True)
        c=o.get_geometry_cache_component();a=u.load_asset(D+'GC_LockNine_ImpactSpray');c.set_geometry_cache(a)
        c.set_material(0,u.load_asset(D+'M_Rail_FloodSpray'));c.set_lighting_channels(True,True,False);c.set_cast_shadow(False)
        b=root.get(label) or body.add_possessable(o)
        tr=next(iter(b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or b.add_track(u.MovieSceneGeometryCacheTrack)
        s=next(iter(tr.get_sections()),None) or tr.add_section();s.set_range(539+j,571+j);p=s.params;p.geometry_cache_asset=a;p.play_rate=.94;p.first_loop_start_frame_offset=u.FrameNumber(1000);s.params=p
        tr=next(iter(b.find_tracks_by_type(u.MovieSceneVisibilityTrack)),None) or b.add_track(u.MovieSceneVisibilityTrack)
        s=next(iter(tr.get_sections()),None) or tr.add_section();s.set_range(0,1488);ch=s.get_all_channels()[0];clear(ch)
        for f,on in ((0,False),(541+j,True),(569+j,False)):ch.add_key(u.FrameNumber(f),on)
    for j in (0,1,2):
        label='Lock Nine standalone | Unit One displaced rail '+str(j)
        obj=actors.get(label) or next(o for o in A.get_all_level_actors() if o.get_actor_label()==label)
        obj.get_geometry_cache_component().set_material(0,u.load_asset(D+('M_Rail_RevenantSteel' if j==1 else 'M_Rail_Dust')))

