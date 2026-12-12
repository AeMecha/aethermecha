"""Two consecutive macro shots at the Crimstalker's lower jaw and the flooded sill."""
def stage(g):
    import unreal as u,math
    seq,skullpose,hip,start,end,load,spawn,visible,chan,transform,cuts,key,sm,B=[g[n] for n in
        ('seq','skullpose','hip','start','end','load','spawn','visible','chan','transform','cuts','picture_key','sm','B')]
    from hunt_stage import REACTION_HOLD
    V=u.Vector;cut=start+820
    pose=skullpose(819)
    q=u.Rotator(roll=pose[3],pitch=pose[4],yaw=pose[5]).quaternion()
    jaw=u.Rotator(roll=-3.4+2*math.sin(819/24*1.9)).quaternion()
    from jaw_film import edge
    ey,ez=edge(-4.4)
    mouth=V(*hip)+V(*pose[:3])+q.rotate_vector(jaw.rotate_vector(V(-4.4,float(ey+.37),float(ez-.42))))
    x,y,z=mouth.to_tuple();floor=14.0
    ob=spawn(u.GeometryCacheActor,'Crimstalker | fresh saliva to the flooded sill',(x,y,z),'Underworks/Far bore')
    ob.set_actor_scale3d(V(1,1,(z-floor)/86.));co=ob.get_geometry_cache_component()
    co.set_mobility(u.ComponentMobility.MOVABLE);co.set_cast_shadow(False);co.set_lighting_channels(False,True,False)
    geom=load(B+'/Set/GC_Crimstalker_FallingSaliva');co.set_geometry_cache(geom);co.set_material(0,load(B+'/Set/M_Stalker_FreshSaliva'))
    visible(ob,cut,cut+64);b=chan(ob.get_actor_label())
    sec=b.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(cut,cut+64);p=sec.params;p.geometry_cache_asset=geom;sec.params=p
    def solid(name,loc,size,mat,kind='Cube'):
        o=spawn(u.StaticMeshActor,name,loc,'Underworks/Far bore');c=o.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_static_mesh(load('/Engine/BasicShapes/'+kind));c.set_material(0,load(B+'/Set/M_Sump_'+mat));o.set_actor_scale3d(V(*[n/100 for n in size]))
        c.set_lighting_channels(False,True,False);visible(o,cut,cut+64);return o
    solid('Sump | worn stone under the jaw',(x,y,floor-2),(87,74,4),'Paving')
    solid('Sump | recessed drain channel',(x-14.5,y+1,floor+.075),(7.7,55,.15),'Coal')
    for i in range(12):
        solid('Sump | grate bridge %02d'%i,(x-14.5,y-24+i*4.5,floor+.21),(7.8,.72,.26),'Iron')
    for i,(dx,dy) in enumerate([(-19,-18),(-10.2,18),(22.4,-13)]):
        solid('Sump | anchor head %d'%i,(x+dx,y+dy,floor+.12),(.9,.9,.26),'Oxide','Cylinder')
    def slit(label,origin,target,flux,radius,outer):
        ob=spawn(u.SpotLight,label,origin,'Underworks/Far bore');c=ob.spot_light_component;c.set_mobility(u.ComponentMobility.MOVABLE)
        ob.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(*origin),V(*target)),False)
        c.set_lighting_channels(False,True,False);c.set_editor_property('intensity_units',u.LightUnits.LUMENS)
        c.set_light_color(u.LinearColor(1,.24,.16,1));c.set_editor_property('attenuation_radius',radius)
        c.set_editor_property('source_radius',2.8);c.set_inner_cone_angle(outer*.54);c.set_outer_cone_angle(outer)
        c.set_intensity(0.);b=seq.add_possessable(ob);child=seq.add_possessable(c);child.set_parent(b);tr=child.add_track(u.MovieSceneFloatTrack)
        tr.set_property_name_and_path('Intensity','Intensity');sec=tr.add_section();sec.set_range(0,end);ch=sec.get_all_channels()[0];ch.set_default(0.)
        for f,v in [(cut-1,0.),(cut,flux),(cut+63,flux),(cut+64,0.)]:key(ch,f,v)
    # The filament carries its own narrow specular reflection. Let the jaw fall
    # into silhouette and keep the only practical low over the stone.
    slit('Reflected lamp across the sump lip',(x-22,y+14,floor+13),(x+2,y,floor),9.2,85,48)
    for lo,hi,label,lens,iris in [(0,35,'Saliva hangs from the lower jaw',64,8.0),(35,64,'The drop strikes wet stone',63,7.1)]:
        cam=spawn(u.CineCameraActor,label,(0,0,0),'Underworks/Cameras');cc=cam.get_cine_camera_component()
        fb=cc.filmback;fb.sensor_width=36;fb.sensor_height=20.25;cc.filmback=fb;cc.current_focal_length=lens;cc.current_aperture=iris
        fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
        binding,channels=transform(cam,cut+lo,cut+hi)
        cut_in=cut+(REACTION_HOLD if lo==0 else lo)
        sec=cuts.add_section();sec.set_range(cut_in,cut+hi);sec.set_camera_binding_id(seq.get_binding_id(binding))
        child=seq.add_possessable(cc);child.set_parent(binding);tr=child.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance')
        sec=tr.add_section();sec.set_range(cut+lo,cut+hi);focus=sec.get_all_channels()[0]
        for f in range(lo,hi):
            v=sm((f-lo)/max(1,hi-lo-1))
            if lo==0:
                eye=(x-48+2*v,y+78-3*v,z+3-2*v);aim=(x+.5,y,z-4.2-8.5*v)
            else:
                eye=(x-44+2*v,y+58-1.2*v,floor+16.3-1.1*v);aim=(x-.6,y+.3,floor+3.1-1.45*v)
            rot=u.MathLibrary.find_look_at_rotation(V(*eye),V(*aim))
            for ch,val in zip(channels,(*eye,0.,rot.pitch,rot.yaw)):key(ch,cut+f,val)
            key(focus,cut+f,math.dist(eye,aim))
            if f==lo:cam.set_actor_location(V(*eye),False,False);cam.set_actor_rotation(rot,False)
        m=u.MovieSceneMarkedFrame();m.frame_number=u.FrameNumber(cut_in);m.label=label;seq.add_marked_frame(m)
    tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('Saliva | supplied wet movement and impact')
    sec=tr.add_section();sec.set_sound(load(B+'/Audio/Hunt_Saliva'));sec.set_range(cut+26,cut+74)
    print('SALIVA STAGE',mouth.to_tuple(),'impact',cut+39)
