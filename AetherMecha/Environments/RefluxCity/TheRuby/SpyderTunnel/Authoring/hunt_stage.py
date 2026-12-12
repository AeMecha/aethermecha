"""Append the backtrack and creature encounter in the native underworks coordinates."""
REACTION_HOLD = 10  # Let the lips settle on the last word before the jaw insert.

def extend(g):
    import json,math,unreal as u
    from pathlib import Path
    src=Path(__file__).resolve().parents[1]/'Source';start=494;count=900;insert=820;extra=64;end=start+count+extra
    seq,spy,spawn,mesh,load,transform,key,sm,cuts,B,tag=[g[n] for n in ('seq','spy','spawn','mesh','load','transform','key','sm','cuts','B','tag')]
    picture_key=key
    def edit(frame):return frame+(extra if frame>=start+insert else 0)
    def key(channel,frame,value):picture_key(channel,edit(frame),value)
    def resume(track,base,offset):
        # The insert is away from Spyder. Resume the original timed pose and
        # strand caches together when we return to the wide escape shot.
        cut=start+insert
        ticks=seq.get_tick_resolution()
        def tick_at(frame):return u.FrameNumber(round(frame*ticks.numerator/(24*ticks.denominator)))
        def continued(lo,hi,source_frame):
            sec=track.add_section();sec.set_range(lo,hi)
            # Unreal exposes struct properties by reference. Copy into the new
            # section before changing its trim, so the spoken take starts at zero.
            sec.set_editor_property('params',base.get_editor_property('params'))
            params=sec.get_editor_property('params')
            params.set_editor_property('start_frame_offset',tick_at(source_frame))
            return sec
        if isinstance(track,u.MovieSceneGeometryCacheTrack):
            base.set_end_frame(cut)
            held=continued(cut,cut+extra,offset-1)
            held.get_editor_property('params').set_editor_property('play_rate',.001)
            # Setting the cache playback rate in the editor also resizes the section.
            held.set_range(cut,cut+extra)
            assert held.get_end_frame()==cut+extra
        else:
            base.set_end_frame(cut+extra)
        tail=continued(cut+extra,end,offset)
        if isinstance(track,(u.MovieSceneSkeletalAnimationTrack,u.MovieSceneGroomCacheTrack)):
            # The close-up has already played the final syllable. Pick up the
            # escape after it and arrive on the original last pose.
            params=tail.get_editor_property('params')
            params.set_editor_property('start_frame_offset',tick_at(offset+REACTION_HOLD))
            speed=(count-insert-REACTION_HOLD)/(count-insert)
            value=u.MovieSceneTimeWarpExtensions.make_time_warp(speed) if isinstance(track,u.MovieSceneSkeletalAnimationTrack) else speed
            params.set_editor_property('play_rate',value)
            tail.set_range(cut+extra,end)
        assert base.get_editor_property('params').get_editor_property('start_frame_offset').value==0
    V=u.Vector;scene_actors=g['A'].get_all_level_actors()
    def chan(name):return next(b for b in seq.get_bindings() if str(b.get_display_name())==name)
    def sample(f,pairs):
        for (lo,a),(hi,b) in zip(pairs,pairs[1:]):
            if f<hi:return a+(b-a)*sm((f-lo)/(hi-lo))
        return pairs[-1][1]
    def visible(actor,lo,hi,initial=False):
        binding=next((b for b in seq.get_bindings() if str(b.get_display_name())==actor.get_actor_label()),None) or seq.add_possessable(actor)
        sec=binding.add_track(u.MovieSceneVisibilityTrack).add_section();sec.set_range(0,end)
        ch=sec.get_all_channels()[0];ch.set_default(initial)
        ch.add_key(u.FrameNumber(0),initial);ch.add_key(u.FrameNumber(lo),True);ch.add_key(u.FrameNumber(hi),False)
    def attach(child,parent):
        rule=u.AttachmentRule.KEEP_RELATIVE;child.attach_to_actor(parent,'',rule,rule,rule,False)
    def lit(n,position,tint,radius,keys,source=15,target=None,outer=8.):
        a=spawn(u.SpotLight if target else u.PointLight,n,position,'Underworks/Far bore')
        c=a.spot_light_component if target else a.point_light_component
        if target:
            c.set_inner_cone_angle(outer*.42);c.set_outer_cone_angle(outer)
            a.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(*position),V(*target)),False)
        c.set_mobility(u.ComponentMobility.MOVABLE);c.set_editor_property('intensity_units',u.LightUnits.LUMENS)
        c.set_light_color(u.LinearColor(*tint,1));c.set_editor_property('attenuation_radius',radius);c.set_editor_property('source_radius',source);c.set_intensity(0);c.set_cast_shadows(True);c.set_lighting_channels(True,False,False)
        b=seq.add_possessable(a);cb=seq.add_possessable(c);cb.set_parent(b)
        tr=cb.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path('Intensity','Intensity');sec=tr.add_section();sec.set_range(0,end)
        ch=sec.get_all_channels()[0];ch.set_default(0.);key(ch,0,0.);key(ch,start-1,0.)
        for i,v in keys:key(ch,start+i,v)
        return c
    seq.set_playback_end(end);seq.set_work_range_end(end/24)
    mp=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);mp.set_editor_property('mpc',load(B+'/Set/MPC_Crimstalker'));mp.set_display_name('Flood, eyes and weight on the forelimb')
    sec=mp.add_section();sec.set_range(start,end);tick=seq.get_tick_resolution()
    for filmframe,value in ((start,0.),(start+insert,float(insert)),(start+insert+extra,float(insert)),(end,float(count))):
        sec.add_scalar_parameter_key('HuntFrame',u.FrameNumber(round(filmframe*tick.numerator/tick.denominator/24)),value,u.MovieSceneKeyInterpolation.LINEAR)
    routes=json.loads((src/'BacktrackRoute.json').read_text())[:600]+json.loads((src/'RecognitionRoute.json').read_text());sb=chan(spy.get_actor_label())
    # The coat's hem and its stitched border share the same filtered drag, in world centimetres.
    # A constant-velocity stride trails slightly; the lag dies away when his boots settle.
    comp=spy.skeletal_mesh_component
    for part in ('Shell','Lapel'):
        ix=comp.get_material_index('Spyder_'+part);assert ix>=0,part
        comp.set_material(ix,load(B+'/Performance/MI_Spyder_Sump'+part))
    sec.set_range(0,end)
    ix=comp.get_material_index('Spyder_Skin');assert ix>=0
    comp.set_material(ix,load(B+'/Performance/MI_Spyder_PocketLining'))
    ext=u.AnimPoseExtensions;space=u.AnimPoseSpaces.WORLD;opt=u.AnimPoseEvaluationOptions()
    search=load(B+'/Performance/A_Spyder_Search')
    for f in range(192):
        pose=ext.get_anim_pose_at_time(search,f/24.,opt)
        joints=[(ext.get_ref_bone_pose(pose,n,space),ext.get_bone_pose(pose,n,space)) for n in ('J_Bip_C_Hips','J_Bip_C_Spine')]
        for side,sign,start_release in [('L',1,6.62),('R',-1,7.06)]:
            points=[]
            for w in (.116,.195):
                z=.942+.059*(w-.102)/.106
                y=.042+.174*math.sqrt(1.-(w/.224)**2)
                point=V(100*sign*w,100*y,100*z)
                wh=.14*min(1.,max(0.,(z-.88)/.14))
                pp=[cur.transform_location(ref.inverse_transform_location(point)) for ref,cur in joints]
                points.append(pp[0]*(1.-wh)+pp[1]*wh)
            slope=(points[1].z-points[0].z)/(points[1].x-points[0].x)
            clear=sm((f/24.-start_release-.19)/.27)
            height=points[0].z-slope*points[0].x+.20-57.*clear
            tickframe=u.FrameNumber(round(f*tick.numerator/tick.denominator/24))
            for suffix,val in [('Height',height),('Slope',slope)]:
                sec.add_scalar_parameter_key('Pocket'+side+suffix,tickframe,val,u.MovieSceneKeyInterpolation.LINEAR)
    # Keep actor travel, the stride and the beard on the same phase after the cutaway.
    original_routes=list(routes)
    for i in range(insert,count):
        f=i+REACTION_HOLD*(count-i)/(count-insert)
        j=int(f)
        routes[i]=[a+(b-a)*(f-j) for a,b in zip(original_routes[j],original_routes[j+1])]
    path=[[*v[:2],0.] for v in g['route'][:start]]+[[v[0],v[1],v[3]] for v in routes]
    previous=path[0];filtered=[0.,0.,0.]
    for f,point in enumerate(path):
        delta=(point[0]-previous[0],point[1]-previous[1],math.radians(math.remainder(point[2]-previous[2],360)))
        for k,(decay,gain,limit,name) in enumerate([(.84,.93,2.5,'CoatLagX'),(.84,.93,2.5,'CoatLagY'),(.81,.78,.12,'CoatTwist')]):
            filtered[k]=decay*filtered[k]-(1.-decay)*delta[k]*gain
            if f%2==0 or f==end-1:
                value=limit*math.tanh(3.5*filtered[k]/limit)
                sec.add_scalar_parameter_key(name,u.FrameNumber(round(edit(f)*tick.numerator/tick.denominator/24)),value,u.MovieSceneKeyInterpolation.LINEAR)
        previous=point
    oldtrans=sb.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0];oldtrans.set_end_frame(end)
    channels=oldtrans.get_all_channels()
    for i in sorted(set(range(0,count,1))|{count-1}):
        for j,val in zip((0,1,2,5),routes[i]):key(channels[j],start+i,val)
    gt=next(tr for b in seq.get_bindings() for tr in b.find_tracks_by_type(u.MovieSceneGroomCacheTrack))
    for lo,hi,part in [(start,start+600,'Backtrack'),(start+600,end,'Recognition')]:
        sec=sb.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].add_section();sec.set_range(lo,hi)
        params=sec.params;params.animation=load(B+'/Performance/A_Spyder_'+part);sec.params=params
        if part=='Recognition':resume(sb.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0],sec,insert-600)
        sec=gt.add_section();sec.set_range(lo,hi);par=sec.get_editor_property('params');par.set_editor_property('groom_cache',load(B+'/Performance/Spyder_'+part+'Follow_strands_cache'));sec.set_editor_property('params',par)
        if part=='Recognition':resume(gt,sec,insert-600)
    for n,original,slot,material in [('Cast-iron overflow bore','SM_RubySump','RedGlass','LowLamp'),('Flood | rain rings and lamp reflections','SM_SumpWater','Flood','DeepFlood')]:
        before=next(a for a in scene_actors if a.get_actor_label()==n and tag in map(str,a.tags))
        visible(before,0,start,True)
        ob=mesh(original,n+' | failing circuit');c=ob.static_mesh_component;ix=c.get_material_index(slot);assert ix>=0
        c.set_material(ix,load(B+'/Set/M_Stalker_'+material));visible(ob,start,end)
    # The western feed has failed. Preserve practical separation and a small patch of red rim on the shoulders.
    for a in scene_actors:
        if tag not in map(str,a.tags) or not a.get_actor_label().startswith('Utility lamp '):continue
        idx=int(a.get_actor_label().split()[-1])-1;c=a.point_light_component;level=c.get_editor_property('intensity')
        b=seq.add_possessable(a);cb=seq.add_possessable(c);cb.set_parent(b)
        tr=cb.add_track(u.MovieSceneFloatTrack);tr.set_property_name_and_path('Intensity','Intensity');sec=tr.add_section();sec.set_range(0,end);ch=sec.get_all_channels()[0];ch.set_default(level);key(ch,0,level);key(ch,start,level)
        for i,d in [(82,1),(181,.73),(322,.30),(405,.18),(599,.18)]:
            floor={0:.12,1:.04,2:.60,3:.77}.get(idx,.63)
            gain=floor+(1.-floor)*d
            # Let the two dead-end practicals fail before the search reaches the sluice.
            if idx in (0,1):
                gain*=1.-(.97 if idx==0 else .72)*sm((i-82)/165)
            key(ch,start+i,level*gain)
    # Locked low-frequency light cues, with moving surface reflections coming from the water.
    lit('Failing feed | far arch',(-102,-882,159),(.89,.060,.033),360,[(0,0),(239,.12),(318,.65),(376,1.3),(435,.65),(515,4),(580,.8),(790,.3),(820,0)],24)
    skim=lit('Narrow slit across the cheekbone',(-115,-698,145),(1.,.075,.051),130,
             [(0,0),(402,0),(437,.14),(463,.30),(501,.11),(532,.20),(556,.36),(589,.06),(646,.04),(780,.028),(820,.018),(899,.014)],.6,target=(-43,-741,125.7),outer=6.4)
    skim.set_lighting_channels(False,True,False)
    lit('Light off wet iron',(56,-654,159),(.74,.25,.19),239,[(0,0),(451,0),(475,5),(501,20),(553,12),(630,7),(778,2),(818,.15)],20)
    lit('Low water return',(-9,-714,49),(1.,.034,.011),178,[(0,0),(469,0),(508,4),(558,6),(644,2),(797,0)],15)
    lit('Last slit before the turn',(-119,-218,174),(1.,.042,.015),214,[(0,0),(165,0),(211,98),(248,136),(304,0)],12)
    lit('Sluice marker behind the silhouette',(-40,-968,141),(1.,.026,.008),347,[(0,0),(209,0),(277,2.4),(349,1.4),(413,.36),(455,1.5),(590,0)],9)
    lit('Reflection licking the leather',(-48,-453,47),(.9,.08,.045),119,[(0,0),(393,0),(414,47),(436,61),(454,0)],12)
    lit('Red instrument spill | Spyder reaction',(-78,-618,175),(1.,.080,.042),285,[(0,0),(532,0),(570,86),(600,142),(755,149),(819,144),(899,109)],28)
    # A broad reflected practical gives his lower lip separation in the beard.
    sx,sy=routes[600][:2]
    lit('Utility reflection | speaking side',(sx+39,sy-72,154),(1.,.125,.082),129,
        [(0,0),(551,0),(580,10),(622,13),(804,13),(838,6),(891,0)],13,
        target=(sx,sy-2,148),outer=25)
    for n,description,position in [('Bypass','Welded bypass | eight-bolt inspection flange',(30,-665,101)),('SluiceLamp','Far sluice | red marker',(-36,-986,141)),('Mist','Mist crossing the far arch',(-18,-854,109))]:
        piece=mesh('SM_Stalker_'+n,description,position);visible(piece,start+212,end)
        if n=='Mist':piece.static_mesh_component.set_cast_shadow(False)
        if n=='SluiceLamp':
            _,ch=transform(piece,start,end)
            # The caged lamp swings about its ceiling hook as the reflection slips behind the shoulder.
            for i in range(0,count,2):
                swing=-18.+19.*sm((i-269)/96)
                q=u.Rotator(pitch=swing,yaw=0,roll=0).quaternion().rotate_vector(V(0,4,175))
                for c,v in zip(ch,(-36-q.x,-982-q.y,316-q.z,0.,swing,0.)):key(c,start+i,v)
    # Local scattering is confined to the far arch; the open air at Spyder's face stays clear.
    pocket=spawn(u.LocalFogVolume,'Sluice | low mist',(-12,-817,57),'Underworks/Far bore')
    pocket.set_actor_scale3d(V(.61,.61,.61));fc=pocket.get_component_by_class(u.LocalFogVolumeComponent)
    if fc:
        fc.set_editor_property('radial_fog_extinction',.28);fc.set_editor_property('height_fog_extinction',.13)
        fc.set_editor_property('fog_albedo',u.LinearColor(.23,.072,.055,1))
    # No set piece from the new scene appears in either existing insert.
    visible(pocket,start+247,end)
    for index,(frame,ax,ay) in enumerate(json.loads((src/'BacktrackFootfalls.json').read_text())+json.loads((src/'RecognitionFootfalls.json').read_text())):
        ob=mesh('SM_SumpMeniscus','Backtrack | water ring %02d'%index,(ax,ay,7));_,ch=transform(ob,start,end)
        for rel,z,scale in [(0,7,.01),(max(1,frame-2),10.8,.22),(frame+2,11.61,1.05),(frame+10,11.64,2.3),(frame+20,11.41,3.1),(frame+27,9,.01)]:
            key(ch[2],start+rel,z);key(ch[6],start+rel,scale*.87);key(ch[7],start+rel,scale)
    hip=(-26,-800,0)
    hull=mesh('SM_Stalker_Husk','Crimstalker | ribcage',hip);hull.static_mesh_component.set_default_custom_primitive_data_float(0,1.);visible(hull,start+445,end)
    skull=mesh('SM_Stalker_Skull','Crimstalker | cranium',(-9,49,113));attach(skull,hull);_,nc=transform(skull,start,end);visible(skull,start+445,end)
    for side,lo,hi in [(-1,393,433),(1,490,535)]:
        glow=lit('Orbital spill | '+('near' if side<0 else 'scarred'),(side*8.45,16.6,10.55),(1.,.0001,.0003),12,[(0,0),(lo,0),(hi,.062),(765,.055),(819,.027)],1.25)
        glow.set_cast_shadows(False);glow.set_lighting_channels(False,True,False);attach(glow.get_owner(),skull)
    mucosa=lit('Light reflected inside the torn fang socket',(-16.2,18.6,-.20),(.94,.23,.16),15,
               [(0,0),(471,0),(496,.19),(514,.13),(544,0),(669,0),(687,.13),(705,.26),(716,.17),(736,0)],1.1)
    mucosa.set_cast_shadows(False);mucosa.set_lighting_channels(False,True,False);attach(mucosa.get_owner(),skull)
    jaw=mesh('SM_Stalker_Jaw','Crimstalker | jaw');attach(jaw,skull);_,jc=transform(jaw,start,end);visible(jaw,start+445,end)
    # A red bounce catches the cutting edge only after the audience has read
    # the eyes. Attach in jaw space so the growl cannot swing it onto the skull.
    jaw_rim=lit('Red water bounce along the mandible',(-26,44,-11),(1.,.019,.009),66,
                [(0,0),(548,0),(582,.36),(631,.68),(722,.85),(819,.85),(870,.30),(899,.20)],
                2.1,target=(-3,16,-18.6),outer=21)
    jaw_rim.set_lighting_channels(False,True,False);attach(jaw_rim.get_owner(),jaw)
    # Run the metal independently across the jaw cutaway and return to the wide.
    film=spawn(u.GeometryCacheActor,'Crimstalker | running metal at the jaw',(0,0,0),'Underworks/Far bore')
    fc=film.get_geometry_cache_component();fc.set_mobility(u.ComponentMobility.MOVABLE)
    asset=load(B+'/Set/GC_Crimstalker_JawFilm');fc.set_geometry_cache(asset);fc.set_material(0,load(B+'/Set/M_Stalker_JawAlloy'))
    fc.set_cast_shadow(False);fc.set_lighting_channels(False,True,False)
    attach(film,jaw);visible(film,start+445,end);bind=chan(film.get_actor_label())
    sec=bind.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(start,end)
    params=sec.params;params.geometry_cache_asset=asset;sec.params=params
    strands=mesh('SM_Stalker_Spittle','Crimstalker | saliva threads');attach(strands,skull);_,wc=transform(strands,start,end);visible(strands,start+445,end)
    hull.static_mesh_component.set_lighting_channels(False,False,True)
    for ob in (skull,jaw,strands):
        ob.static_mesh_component.set_lighting_channels(False,True,False)
    for asset_name,slot_name,caption in [('Fangs','Quicksilver','extensible mercury fangs'),('Drool','Spit','saliva on extending blades'),('Gingiva','Gingiva','peeling gum at the fang socket')]:
        cache_actor=spawn(u.GeometryCacheActor,'Crimstalker | '+caption,(0,0,0),'Underworks/Far bore')
        co=cache_actor.get_geometry_cache_component();co.set_mobility(u.ComponentMobility.MOVABLE)
        asset=load(B+'/Set/GC_Crimstalker_'+asset_name);co.set_geometry_cache(asset)
        co.set_material(0,load(B+'/Set/'+('M_Stalker_Mercury' if slot_name=='Quicksilver' else 'M_Stalker_'+slot_name)))
        attach(cache_actor,skull);co.set_lighting_channels(False,True,False);visible(cache_actor,start+445,end)
        bind=chan(cache_actor.get_actor_label());sec=bind.add_track(u.MovieSceneGeometryCacheTrack).add_section();sec.set_range(start,end)
        params=sec.params;params.geometry_cache_asset=asset;sec.params=params
        resume(bind.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0],sec,insert)
    for channel in [*jc[:6],*wc[:6]]:channel.set_default(0.)
    amp=json.loads((src/'HuntGrowlEnvelope.json').read_text())
    def snarl(i):return amp[i-452] if 452<=i<452+len(amp) else 0.
    def skullpose(i):
        t=i/24
        turn=sample(i,[(0,-55),(396,-55),(447,-32),(473,-25),(524,5.5),(590,10.4),(652,10.1),(674,10.1),(694,14.8),(805,13.6),(828,13.6),(858,5.3),(899,-12.2)])
        lift=sm((i-371)/77);breath=math.sin(t*1.43)
        return (-9.+.52*math.sin(t*.66),49.+1.1*lift,113.+.36*breath+1.5*lift,
                -5.3+2.6*lift+.70*breath-2.4*snarl(i),1.4*math.sin(t*.48),turn)
    for i in range(0,count):
        t=i/24;gape=snarl(i);pos=skullpose(i)
        if i%2==0 or i==count-1:
            for c,v in zip(nc,pos):key(c,start+i,v)
        key(jc[3],start+i,-3.4+2.0*math.sin(t*1.9)+21.6*gape)
        key(wc[8],start+i,1.+.32*gape+.035*math.sin(t*1.9))
    tips=json.loads((src/'CrimstalkerFangTips.json').read_text())
    for j,(side,at) in enumerate([(-1,709)]):
        x,y,z=tips[at][0 if side<0 else 2]
        # Free falling drops leave the mouth in world space and briefly catch the lamp.
        i=at;sk=skullpose(i);rot=u.Rotator(roll=sk[3],pitch=sk[4],yaw=sk[5])
        origin=V(*hip)+V(*sk[:3])+rot.quaternion().rotate_vector(V(x,y,z))
        d=mesh('SM_Stalker_Drop','Hanging drops | %02d'%j,origin.to_tuple());_,ch=transform(d,start,end);visible(d,start+at-6,start+at+16)
        for n in range(-6,17):
            fall=max(0,n)/24;scale=.99*sm((n+6)/6)
            for c,v in zip(ch,[origin.x+.93*fall,origin.y+2.4*fall,origin.z-490.*fall**2,0,0,0,scale,scale,scale*(1.2+.48*fall)]):key(c,start+at+n,v)
    # The gaze, the crossed shoulder and the valve rim anchor consecutive screen directions.
    shots=[(0,94,'Turning back',36,4.0),(94,203,'Beyond the last light',35,4.8),(203,270,'The last lit cheek',50,3.8),
           (270,415,'Something interrupts the reflection',33,5.6),(415,445,'The water reaches his boot',55,5.6),
           (445,468,'One eye under the brow',79,4.6),(468,547,'Metal at the gumline',58,4.6),
           (547,570,'The damaged lid',76,3.8),(570,686,'Spyder recognizes the Crimstalker',64,4.5),
           (686,715,'The gum holds fast',79,5.2),(715,730,'A glint down the listening fang',48,5.0),(730,820,'Talking his way past',62,4.5),(820,900,'The eyes follow him out',43,5.6)]
    for lo,hi,name,lens,iris in shots:
        cam=spawn(u.CineCameraActor,name,(0,0,0),'Underworks/Cameras')
        cc=cam.get_cine_camera_component();film=cc.filmback;film.sensor_width=36;film.sensor_height=20.25;cc.filmback=film;cc.current_focal_length=lens;cc.current_aperture=iris
        fs=cc.focus_settings;fs.focus_method=u.CameraFocusMethod.MANUAL;cc.focus_settings=fs
        shot_in=edit(start+lo);shot_out=start+hi+(extra if hi>insert else 0)
        if lo==730:shot_out+=REACTION_HOLD
        binding,tr=transform(cam,shot_in,shot_out);cut=cuts.add_section();cut.set_range(shot_in,shot_out);cut.set_camera_binding_id(seq.get_binding_id(binding))
        child=seq.add_possessable(cc);child.set_parent(binding);track=child.add_track(u.MovieSceneFloatTrack);track.set_property_name_and_path('ManualFocusDistance','FocusSettings.ManualFocusDistance')
        sec=track.add_section();sec.set_range(shot_in,shot_out);focus=sec.get_all_channels()[0];prev=None
        for i in sorted(set(range(lo,hi,2))|{hi-1}):
            h=sm((i-lo)/(hi-lo-1));x,y,_,a=routes[i];z=0;d=None
            if lo==0:eye=(143-4*h,421-8*h,129+2*h);aim=(x+1,y,135+3*h)
            elif lo==94:eye=(159-8*h,-144-68*h,84+4*h);aim=(x-11,y-24,104+3*h)
            elif lo==203:eye=(-126+8*h,-278-32*h,150+2*h);aim=(x,y-5,144+2*h)
            elif lo==270:
                eye=(-31,-113,132);aim=(-9,-740,73)
                d=216+(math.dist(eye,aim)-216)*sm((i-289)/53)
            elif lo==415:eye=(-64,-389,28);aim=(9,-486,18)
            elif lo==445:eye=(-44+2*h,-613-5*h,131);aim=(-33,-743,126.0)
            elif lo==468:eye=(-107+3*h,-665-8*h,112+1.6*h);aim=(-43,-732,111.+h)
            elif lo==547:eye=(7,-610,133);aim=(-33,-737,126.8)
            elif lo==570:eye=(x-24+4*h,y-124+3*h,151.);aim=(x,y,149.8)
            elif lo==686:eye=(-113+4*h,-686-5*h,115.4);aim=(-48,-735.4,111.3)
            elif lo==715:eye=(-162,-694,114);aim=(-43,-698,108.4)
            elif lo==730:eye=(x+36-3*h,y-126+4*h,149.8);aim=(x,y,149.)
            else:eye=(-36,-325,143);aim=(-14,-741,129)
            r=u.MathLibrary.find_look_at_rotation(V(*eye),V(*aim));yaw=r.yaw if prev is None else prev+math.remainder(r.yaw-prev,360);prev=yaw
            for c,v in zip(tr,(*eye,0.,r.pitch,yaw)):key(c,start+i,v)
            key(focus,start+i,d or math.dist(eye,aim))
            if i==lo:cam.set_actor_location(V(*eye),False,False);cam.set_actor_rotation(r,False)
        mark=u.MovieSceneMarkedFrame();mark.frame_number=u.FrameNumber(shot_in);mark.label=name;seq.add_marked_frame(mark)
    for name,lo,hi,caption in [('Dread',463,end,'First score | the return'),('Air',start,end,'Wet bore | continuous room tone'),('Outline',start+348,start+348+166,'Second score | the outline'),('Growl',start+452,start+452+134,'Crimstalker | close growl'),('Click',start+709,start+718,'Wet release in the pause'),('Recognition',start+600,None,'Spyder | recognition and plea')]:
        sound=load(B+'/Audio/Hunt_'+name)
        if hi is None:
            rate=seq.get_display_rate()
            hi=lo+math.ceil(sound.duration*rate.numerator/rate.denominator-1e-4)
        tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name(caption);sec=tr.add_section();sec.set_sound(sound);sec.set_range(lo,hi)

    from saliva_insert import stage as stage_saliva
    stage_saliva(locals())
    if g['on_set']:
        tr=seq.add_track(u.MovieSceneAudioTrack);tr.set_display_name('Concert | return through the ceiling')
        sec=tr.add_section();sec.set_sound(load(B+'/Audio/Hunt_ReturnBleed'));sec.set_range(end-9,end)
