"""Key the hull, gun mount and individual leg castings against two floor contacts."""
from pathlib import Path
import json,math
import unreal as u

def install(body,actors,root,A,actor,vis,motion,key,clear,D):
    rows=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/LoadBearingPerformance.json').read_text())
    def channels(binding):
        return binding.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
    hull_name='EX-47E 2 | graphite field conversion'
    gun='EX-47E 2 | integral rotary forearm'
    oldlegs='EX-47E 2 | planted work legs'
    leg_binding=root.get(oldlegs) or body.add_possessable(actors[oldlegs])
    vis(leg_binding,[(0,True),(351,False),(424,True)])
    # An unmoving bay origin keeps the foot soles, splash and released load independent of cab recoil.
    label='Lock Nine standalone | foundation of Unit Two'
    foundation=actors.get(label) or A.spawn_actor_from_class(u.TargetPoint,u.Vector(486,1640,4))
    foundation.set_actor_label(label);foundation.set_folder_path('Lock Nine/Standalone')
    foundation.root_component.set_mobility(u.ComponentMobility.MOVABLE)
    foundation.set_actor_location(u.Vector(486,1640,4),False,False)
    for part in list(next(iter(rows.values()))):
        if part=='Hull':continue
        o,b=actor('loaded joint | '+part,u.StaticMeshActor,foundation)
        c=o.static_mesh_component;c.set_static_mesh(u.load_asset(D+'SM_LockNine_Load'+part));assert c.static_mesh
        c.set_lighting_channels(True,True,False);c.set_cast_shadow(True)
        o.set_actor_hidden_in_game(True)
        motion(b,[(int(f),[*v[part],1.,1.,1.]) for f,v in rows.items()])
        vis(b,[(0,False),(351,True),(424,False)])
    hull_channels=channels(root[hull_name]);gun_channels=channels(root[gun])
    # Replace only keys within the counterattack; the original gun pose outside
    # the insert, and its separate drum spin, remain driven by the authored tracks.
    for cs in (hull_channels,gun_channels):
        for c in cs[:6]:
            for k in list(c.get_keys()):
                if 351<=k.get_time().frame_number.value<=423:c.remove_key(k)
    for fs,data in rows.items():
        f=int(fs)
        if f<351 or f>423:continue
        x,y,z,roll,pitch,yaw=data['Hull'];at=u.Vector(486+x,1640+y,4+z)
        orientation=u.Rotator(roll=roll,pitch=pitch,yaw=yaw).quaternion()
        for ch,val in zip(hull_channels,(*at.to_tuple(),roll,pitch,yaw)):key(ch,f,val)
        # Keep the opposite load balanced and the trunnion seated on the moved elbow.
        t=f/24;at=at+orientation.rotate_vector(u.Vector(-152,-90,245))
        direction=u.Vector(145*math.sin(t*1.19),-1400,-145+16*math.sin(t*.90))
        rot=u.MathLibrary.make_rot_from_yz(orientation.rotate_vector(direction),orientation.rotate_vector(u.Vector(0,0,1)))
        for ch,val in zip(gun_channels,(*at.to_tuple(),rot.roll,rot.pitch,rot.yaw)):key(ch,f,val)
    # At the last exterior the barrel used to point across the palm in projection.
    # Re-index the rotary trunnion away from the cab, about its own elbow axis.
    # The attached drum follows it. Keep the same shoulder, camera and swarm.
    src=u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Edit/LS_Reflux_HoldLine_Performance')
    ref={str(b.get_display_name()):b for b in src.get_bindings() if not b.get_parent().is_valid()}
    def samples(binding):
        return [{k.get_time().frame_number.value:k.get_value() for k in ch.get_keys()} for ch in channels(binding)[:6]]
    gun_ref=samples(ref[gun]);hull_ref=samples(ref[hull_name])
    from relief_grapple_motion import ramp
    previous=None
    for f in range(817,881):
        vals=[ch[f] for ch in gun_ref];roll,pitch,yaw=[ch[f] for ch in hull_ref[3:]]
        mount=u.Rotator(roll=roll,pitch=pitch,yaw=yaw).quaternion()
        original=u.Rotator(roll=vals[3],pitch=vals[4],yaw=vals[5]).quaternion()
        w=ramp(f,817,834)*(1-ramp(f,867,880))
        vec=original.rotate_vector(u.Vector(0,1,0))*(1.-w)+mount.rotate_vector(u.Vector(-.94,-.21,-.27))*w
        rot=u.MathLibrary.make_rot_from_yz(vec,mount.rotate_vector(u.Vector(0,0,1)))
        angles=[rot.roll,rot.pitch,rot.yaw];prior=previous or vals[3:]
        angles=[a+((b-a+180.)%360.-180.) for a,b in zip(prior,angles)]
        for ch,v in zip(gun_channels[3:6],angles):key(ch,f,v)
        previous=angles
    return foundation

