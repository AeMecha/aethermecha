"""Picture pickups for the crossing, thermal silhouettes and the listening face."""
from pathlib import Path
import json,math
import unreal as u
from relief_cues import fallen_contact,MECH

def crossing(body,root,actors,A,key,clear,take):
    binding=root['Night shift 14 | Sample3']
    for tr in binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
        for sec in tr.get_sections():
            if sec.get_start_frame()==0:
                p=sec.params;p.animation=take('A_LockNine_DragLegs');sec.params=p
    name='Lock Nine standalone | crimson wash down the crossing'
    ob=actors.get(name) or A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(317,231,4.8))
    ob.set_actor_label(name);ob.set_folder_path('Lock Nine/Standalone')
    c=ob.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(u.load_asset('/Engine/BasicShapes/Plane'));c.set_material(0,take('M_Rail_CrossingCrimson'))
    c.set_cast_shadow(False);c.set_lighting_channels(True,True,False)
    ob.set_actor_location(u.Vector(317,231,4.83),False,False);ob.set_actor_scale3d(u.Vector(1.95,3.08,1))
    ob.set_actor_enable_collision(False);ob.set_actor_hidden_in_game(True)
    b=root.get(name) or body.add_possessable(ob)
    t=next(iter(b.find_tracks_by_type(u.MovieSceneVisibilityTrack)),None) or b.add_track(u.MovieSceneVisibilityTrack)
    s=next(iter(t.get_sections()),None) or t.add_section();s.set_range(0,1488)
    ch=s.get_all_channels()[0];clear(ch)
    for f,on in ((0,False),(385,True),(423,False)):ch.add_key(u.FrameNumber(f),on)

def pressure(body,root,actors,key,clear,take):
    data=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/LockNine_BlastTraffic.json').read_text())
    hot=take('M_Rail_BoneIncandescence')
    for i,hit in zip(data['ids'],data['hit']):
        name='Pressure front | %02d | Bone'%i
        c=actors[name].get_geometry_cache_component();c.modify();c.set_material(0,hot);c.set_default_custom_primitive_data_float(0,hit)
        anchor=actors['Swarm ash anchor %02d'%i];point=anchor.get_actor_location()
        dx,dy=point.x-MECH[1][0],point.y-MECH[1][1]
        length=max(1.,math.hypot(dx,dy));dx/=length;dy/=length
        # Move all four layers from the same contact point and in the same direction.
        # The animated anchor uses world coordinates and remains at rest up to contact.
        b=root.get(anchor.get_actor_label()) or body.add_possessable(anchor)
        t=next(iter(b.find_tracks_by_type(u.MovieScene3DTransformTrack)),None) or b.add_track(u.MovieScene3DTransformTrack)
        s=next(iter(t.get_sections()),None) or t.add_section();s.set_range(hit,902);ch=s.get_all_channels()
        angles=anchor.get_actor_rotation();scale=anchor.get_actor_scale3d()
        for c,val in zip(ch,[point.x,point.y,point.z,angles.roll,angles.pitch,angles.yaw,scale.x,scale.y,scale.z]):
            clear(c);c.set_default(val)
        for f in range(hit,902):
            age=(f-hit)/24;dist=(67.+(i%5)*7.)*(1.-math.exp(-2.35*age))**1.34
            rise=(14.+i%7)*min(1.,age*4.)**2*math.exp(-.9*age)
            yaw=(1 if i%2 else -1)*min(1.,dist/84.)*16.
            for j,val in ((0,point.x+dx*dist),(1,point.y+dy*dist),(2,point.z+rise),(5,angles.yaw+yaw)):key(ch[j],f,val)
    for i in range(6):
        c=actors['Fallen keeper %02d | Bone'%i].get_geometry_cache_component()
        c.modify();c.set_material(0,hot);c.set_default_custom_primitive_data_float(0,fallen_contact(i))

def blast_cut(shot,bounced):
    # Looking across the wave from the sheltered side keeps the ribs clear of its luminous core.
    def ground(f,e):
        age=max(0.,(f-880)/24.)
        sway=math.sin(23*age)*math.exp(-6*age)*1.8
        return ((-312+20*e+sway,790+13*e,96-9*e+.5*sway),(-132+3*e,932+9*e,32+29*e))
    shot(877,901,'the wave crosses the fallen',39,ground,4.8,
         lambda f,e:(-133.+4*e,945.+4*e,38+23*e),(-.67,.34,(.98,.88,.78)),
         'Across the grating | the front overtakes the line')
    bounced('orange pressure on the grating',(-143,1011,131),(-133,938,41),(1.,.46,.19),(72,20),
            [(0,0),(876,0),(879,80),(882,282),(887,210),(895,65),(901,0)])
