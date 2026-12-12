"""Stage the half-human shamble separately from the unaltered four-contact horde."""
import math,json
from pathlib import Path
import unreal as u
from relief_blocking import path_table
from relief_cues import ramp
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/'
def install(body,world,actors,root,A,cams,shot,bounced,key,clear):
    paths=path_table()
    variants={24:True,33:False,15:False,22:True,26:True,31:True,46:False}
    layers=('Cuirass','Bionics','Steel','Wire','Plate','Copper','Gum','Seam','AshHair','Fibres','Portrait','Cranium','Mandible','Axial','Tissue','Dermis','Dentition','FluidCanines','Sclera','Liner','MilkIris','Catchlight','FaceProbes','Mantle','Parting','CutSteel')
    # Sample the original lanes at walking speed. Keep the cinematographic mark of the
    # lead walker at the switchboard and the other six on their own paths.
    def route(who,f):
        source=26 if who==46 else who
        clock=76 if source==26 else 40+source*3
        speed=(.22,.27,.25,.235,.25)[who%5] if variants[who] else (.34,.36,.37,.32,.35)[who%5]
        at=max(0.,min(len(paths)-1.001,clock+(f-clock)*speed));lo=int(at);mix=at-lo
        a,b=paths[lo][source],paths[lo+1][source]
        xyz=[a[k]+mix*(b[k]-a[k]) for k in range(3)]
        if source==26:xyz[0]+=48.
        yaw=a[5]+mix*((b[5]-a[5]+180)%360-180)
        scale=.94*a[6]
        if who==46:
            xyz[0]-=106.;xyz[1]-=124.;yaw+=4.;scale*=.93
        return (*xyz,0.,0.,yaw,scale,scale,scale)
    def prop(label,cls,parent):
        tag='Lock Nine standalone | '+label
        actor=actors.get(tag) or A.spawn_actor_from_class(cls,parent.get_actor_location())
        actor.set_actor_label(tag);actor.set_folder_path('Lock Nine/Standalone')
        actor.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        snap=u.AttachmentRule.SNAP_TO_TARGET;actor.attach_to_actor(parent,'',snap,snap,snap,False)
        actor.set_actor_hidden_in_game(True);actor.set_actor_enable_collision(False)
        return actor,root.get(tag) or body.add_possessable(actor)
    def visibility(b,changes):
        t=next(iter(b.find_tracks_by_type(u.MovieSceneVisibilityTrack)),None) or b.add_track(u.MovieSceneVisibilityTrack)
        s=next(iter(t.get_sections()),None) or t.add_section();s.set_range(0,1488)
        ch=s.get_all_channels()[0];clear(ch)
        for f,on in changes:ch.add_key(u.FrameNumber(f),on)
    for i,hair in variants.items():
        for oldpart in ('Marrow','Ceramic','Porcelain','Hide','Alloy','DarkIris','Eye','ToonEye','LensMount','Scarlet'):
            old=root.get('Lock Nine standalone | crawler %02d | '%i+oldpart)
            if old:visibility(old,[(0,False)])
        label='Hunter %02d | '%i
        if i!=46:
            for p in ('Hide','Marrow','Alloy','Eyes','Feelers'):
                visibility(root[label+p],[(0,False)])
        name='Lock Nine standalone | walker lane %02d'%i
        parent=actors.get(name) or A.spawn_actor_from_class(u.TargetPoint,u.Vector())
        parent.set_actor_label(name);parent.set_folder_path('Lock Nine/Standalone')
        parent.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        b=root.get(name) or body.add_possessable(parent)
        tr=next(iter(b.find_tracks_by_type(u.MovieScene3DTransformTrack)),None) or b.add_track(u.MovieScene3DTransformTrack)
        s=next(iter(tr.get_sections()),None) or tr.add_section()
        start,end=(48,116) if i==46 else (0,698)
        s.set_range(start,end);chs=s.get_all_channels()
        for ch in chs:clear(ch)
        routes=[route(i,f) for f in range(start,end+1)]
        for f,pos in enumerate(routes[:-1],start):
            for ch,val in zip(chs,pos):key(ch,f,val)
        stride=[];phase=(i*7.)%30
        for lo in range(start,end,8):
            hi=min(end,lo+8)
            travel=sum(math.dist(routes[k-start][:2],routes[k-start+1][:2]) for k in range(lo,hi))
            rate=travel*30./((46. if hair else 57.)*routes[lo-start][6]*(hi-lo))
            stride.append((lo,hi,rate,phase));phase=(phase+rate*(hi-lo))%30.
        if i==26:portrait_stride=stride
        for part in layers:
            if (part in ('Fibres','AshHair','Mantle','Parting') and not hair) or (part in ('LensMount','Scarlet') and hair):continue
            gcname=('GC_LockNine_'+('Walk' if hair else 'Crawl')+part) if part in ('FaceProbes','Mantle','Parting','CutSteel') else ('GC_Revenant_' if hair else 'GC_RevenantCrawl_')+part
            gc=u.load_asset(D+gcname);assert gc,gcname
            ob,b=prop('crawler %02d | '%i+part,u.GeometryCacheActor,parent)
            c=ob.get_geometry_cache_component();c.set_geometry_cache(gc);c.set_cast_shadow(True);c.set_lighting_channels(True,True,False)
            visibility(b,[(0,False),(48,True),(116,False)] if i==46 else [(0,True),(263,False),(299,True),(515,False),(563,True),(698,False)])
            tr=next(iter(b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or b.add_track(u.MovieSceneGeometryCacheTrack)
            for old in tr.get_sections():tr.remove_section(old)
            for lo,hi,rate,phase in stride:
                sec=tr.add_section();sec.set_range(lo,hi);p=sec.params
                p.geometry_cache_asset=gc;p.play_rate=rate;p.first_loop_start_frame_offset=u.FrameNumber(round(phase*1000));sec.params=p
    from relief_rail_pack import install as rail_pack
    rail_pack(route,body,actors,root,A,prop,visibility,key,clear)
    # The side of the leader and her passing feet share the frame on the rail.
    for sec in list(cams.get_sections()):
        if sec.get_start_frame() in (53,64,82):cams.remove_section(sec)
    def aim(f,e):
        x,y,z=route(26,f)[:3]
        return (x+142.-16.*e,y+247.-13.*e,48.+6.*e),(x-4.+2.*e,y+3.,72.+4.*e)
    shot(40,55,'beneath the broken switchboard',28,aim,5.6,
         lambda f,e:(route(26,f)[0],route(26,f)[1]+10,110),(-2.92,.39,(.72,.78,.82)))
    eye_cycle=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/WalkingRevenantEye.json').read_text())
    def to_world(f,local):
        x,y,z,_,_,yaw,size,_,_=route(26,f)
        q=math.radians(yaw);co=math.cos(q);si=math.sin(q)
        return (x+size*(co*local[0]-si*local[1]),y+size*(si*local[0]+co*local[1]),z+size*local[2])
    def eye(f):
        lo,hi,rate,phase=next(row for row in portrait_stride if row[0]<=f<row[1])
        frame=(phase+(f-lo)*rate)%30;lo=int(frame);d=frame-lo
        return to_world(f,[a+(b-a)*d for a,b in zip(eye_cycle[lo],eye_cycle[lo+1])])
    def portrait(f,e):
        ex,ey,ez=eye(f)
        # The dolly carries the viewer from the metal neckline to the listening eye.
        # Keep its height on a track so the camera does not bob with the walk cycle.
        return to_world(f,(-36+18*e,134-21*e,151+2*e)),(ex+1.2,ey,ez-5.0+3.*e)
    shot(55,86,'the living eye at the switchboard',60,portrait,4.8,
         lambda f,e:eye(f),(-1.84,.24,(.82,.85,.90)))
    hero=eye(69)
    bounced('borrowed light along the living cheek',(hero[0]-72,hero[1]+77,hero[2]+38),hero,
            (.70,.79,.91),(32,61),[(0,0),(54,0),(55,51),(68,63),(83,47),(86,0)])
    cheek=next(o for o in A.get_all_level_actors() if o.get_actor_label()=='Lock Nine standalone | borrowed light along the living cheek')
    cheek.light_component.set_attenuation_radius(200.)
    # Dim instrument lamps on the fixed valve riser behind her. Their parallax
    # keeps the portrait in the exchange as the lens draws up to the eye.
    center=to_world(69,(0.,-183.,143.))
    facing=route(26,69)[5]
    def riser(label,local,scale,asset,material):
        name='Lock Nine standalone | valve riser '+label
        ob=actors.get(name) or A.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*center))
        ob.set_actor_label(name);ob.set_folder_path('Lock Nine/Standalone')
        comp=ob.static_mesh_component;comp.set_mobility(u.ComponentMobility.MOVABLE)
        comp.set_static_mesh(u.load_asset('/Engine/BasicShapes/'+asset))
        comp.set_material(0,u.load_asset(D+material));comp.set_lighting_channels(True,True,False)
        ob.set_actor_location_and_rotation(u.Vector(*to_world(69,local)),u.Rotator(roll=0.,pitch=0.,yaw=facing),False,False)
        ob.set_actor_scale3d(u.Vector(*scale));ob.set_actor_enable_collision(False)
        visibility(root.get(name) or body.add_possessable(ob),[(0,False),(55,True),(86,False)])
    for j,x in enumerate((-58.,-51.,62.)):
        riser('conduit '+str(j),(x,-193.-j*5,125.),(.052,.052,2.9),'Cylinder','M_Line_Gunmetal')
    riser('box',(-65.,-181.,145.),(.32,.17,.42),'Cube','M_Line_Gunmetal')
    for j,z in enumerate((146.,151.,156.)):
        riser('pilot lamp '+str(j),(-66.+j%2*3,-171.5,z),(.045,.012,.011),'Cube','M_Line_WatchRed')
    at=to_world(69,(5.,-112.,180.))
    bounced('edge of the valve bank',at,center,(.78,.37,.21),(85,14),
            [(0,0),(54,0),(55,90),(73,112),(86,0)])
    def underrail(f,e):
        x,y,z=route(46,f)[:3]
        return (x-15.+5.*e,y+165.-10.*e,z+28.+3.*e),(x+1.,y+46.,z+46.+7.*e)
    shot(86,102,'something under the rail',39,underrail,3.8,
         lambda f,e:(route(46,f)[0]+1.,route(46,f)[1]+57.,route(46,f)[2]+58.),(-2.80,.40,(.75,.77,.82)))
    bounced('rail service light on the lower track',(-776,-1118,81),(-720,-1228,56),(.80,.50,.37),(46,28),[(0,0),(44,0),(52,21),(78,14),(101,19),(104,0)])
    bounced('broken switchboard worklight',(-555,-1008,183),(-611,-1118,125),(.61,.77,.88),(90,49),[(0,0),(45,0),(51,17),(54,115),(57,82),(58,4),(63,4),(65,47),(67,6),(76,8),(79,63),(85,59),(91,7),(100,12),(108,0)])
    by_label={o.get_actor_label():o for o in A.get_all_level_actors()}
    keylight=by_label['Lock Nine standalone | broken switchboard worklight'].light_component
    keylight.set_attenuation_radius(620.)
    bounced('cool reserve above the return pipe',(-779,-1178,176),(-642,-1109,79),(.51,.62,.72),(55,78),[(0,0),(44,0),(53,18),(103,16),(111,0)])
    rim=next(o for o in A.get_all_level_actors() if o.get_actor_label()=='Lock Nine standalone | cool reserve above the return pipe')
    rim.light_component.set_attenuation_radius(640.)
    bounced('crossing light from the cable trench',(-475,-1083,125),(-596,-1208,63),(.61,.70,.76),(97,44),
            [(0,0),(47,0),(52,21),(76,14),(88,29),(101,12),(103,0)])
    flank_light=next(o for o in A.get_all_level_actors() if o.get_actor_label()=='Lock Nine standalone | crossing light from the cable trench')
    flank_light.light_component.set_attenuation_radius(530.)
    head=actors['Inspection bay | cranium']
    for obsolete in ('Porcelain','Eye','DarkIris','ToonEye'):
        old=root.get('Lock Nine standalone | inspection subject | '+obsolete)
        if old:visibility(old,[(0,False)])
    for layer in layers:
        if layer in ('FluidCanines','LensMount','Scarlet','FaceProbes','Mantle','Parting','CutSteel'):continue
        ob,b=prop('inspection subject | '+layer,u.StaticMeshActor,head);c=ob.static_mesh_component
        c.set_static_mesh(u.load_asset(D+'SM_Revenant_'+layer));c.set_cast_shadow(True);c.set_lighting_channels(False,False,True)
        material=u.load_asset(D+'M_Rail_Window'+layer);assert material,layer;c.set_material(0,material)
        visibility(b,[(0,False),(1078,True)])
    # Keep the grille subject in the same small proportions as the live crawlers.
    # Replacement components follow the existing look and head movement.
    for name in ('hinged jaw','shoulder silhouette','Fangs','Gingiva','JawFilm','cranial stitches'):
        old=root.get('Inspection bay | '+name)
        if old:visibility(old,[(0,False)])
    comp=head.static_mesh_component
    parent=root['Inspection bay | cranium']
    cb=next((b for b in parent.get_child_possessables() if comp in body.locate_bound_objects(b,world)),None) or body.add_possessable(comp)
    cb.set_parent(parent)
    for i,n in enumerate(comp.get_material_slot_names()):
        for track in list(cb.find_tracks_by_type(u.MovieScenePrimitiveMaterialTrack)):
            if track.get_material_info().material_slot_index==i:cb.remove_track(track)
        tr=cb.add_track(u.MovieScenePrimitiveMaterialTrack);info=u.ComponentMaterialInfo()
        info.material_type=u.ComponentMaterialType.INDEXED_MATERIAL;info.material_slot_index=i;info.material_slot_name=n;tr.set_material_info(info)
        s=tr.add_section();s.set_range(1078,1488);s.get_all_channels()[0].add_key(u.FrameNumber(1078),u.load_asset(D+'M_Rail_RemovedPane'))
    # Center the eye on the established look through the wire; the skull itself
    # is smaller, so move the camera closer before asking the audience to read it.
    gc=u.load_asset(D+'GC_Revenant_GrilleCanines');ob,b=prop('inspection subject | liquid canines',u.GeometryCacheActor,head)
    c=ob.get_geometry_cache_component();c.set_geometry_cache(gc);c.set_lighting_channels(False,False,True);c.set_material(0,u.load_asset(D+'M_Rail_WindowGrilleCanines'))
    visibility(b,[(0,False),(1078,True)])
    gt=next(iter(b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or b.add_track(u.MovieSceneGeometryCacheTrack)
    for old in gt.get_sections():gt.remove_section(old)
    sec=gt.add_section();sec.set_range(1078,1488);pa=sec.params;pa.geometry_cache_asset=gc;pa.play_rate=.39;sec.params=pa
    probes,pb=prop('inspection subject | cheek feelers',u.GeometryCacheActor,head)
    gc=u.load_asset(D+'GC_LockNine_GrilleFaceProbes');assert gc
    c=probes.get_geometry_cache_component();c.set_geometry_cache(gc);c.set_lighting_channels(False,False,True)
    c.set_cast_shadow(False);visibility(pb,[(0,False),(1078,True)])
    track=next(iter(pb.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or pb.add_track(u.MovieSceneGeometryCacheTrack)
    sec=next(iter(track.get_sections()),None) or track.add_section();sec.set_range(1078,1488)
    p=sec.params;p.geometry_cache_asset=gc;p.play_rate=1.;p.first_loop_start_frame_offset=u.FrameNumber(13000);sec.params=p
    for layer in ('Mantle','Parting','CutSteel'):
        actor,binding=prop('inspection subject | '+layer,u.GeometryCacheActor,head)
        cache=u.load_asset(D+'GC_LockNine_Grille'+layer);assert cache,layer
        comp=actor.get_geometry_cache_component();comp.set_geometry_cache(cache);comp.set_cast_shadow(True);comp.set_lighting_channels(False,False,True)
        visibility(binding,[(0,False),(1078,True)])
        track=next(iter(binding.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or binding.add_track(u.MovieSceneGeometryCacheTrack)
        sec=next(iter(track.get_sections()),None) or track.add_section();sec.set_range(1078,1488)
        p=sec.params;p.geometry_cache_asset=cache;p.play_rate=.65;sec.params=p
    drop,db=prop('inspection subject | saliva from the jaw',u.GeometryCacheActor,head)
    cache=u.load_asset(D+'GC_Revenant_GrilleSaliva');assert cache
    cp=drop.get_geometry_cache_component();cp.set_geometry_cache(cache);cp.set_lighting_channels(False,False,True);cp.set_cast_shadow(False)
    visibility(db,[(0,False),(1078,True)])
    track=next(iter(db.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or db.add_track(u.MovieSceneGeometryCacheTrack)
    sec=next(iter(track.get_sections()),None) or track.add_section();sec.set_range(1078,1488)
    param=sec.params;param.geometry_cache_asset=cache;param.play_rate=1.;param.first_loop_start_frame_offset=u.FrameNumber(17000);sec.params=param
    # Only the aperture and wet mouth receive this grazing slit. No frontal key on the body.
    bounced('service slit on the wet mouth',(-42,3881,162),(-16,3882,149),(.52,.68,.82),(4.5,27),
            [(0,0),(1137,0),(1140,7),(1165,6),(1170,3),(1380,2),(1449,2),(1454,4.6),(1487,2.4)])
    slit=next(o for o in A.get_all_level_actors() if o.get_actor_label()=='Lock Nine standalone | service slit on the wet mouth')
    slit.light_component.set_lighting_channels(False,False,True);slit.light_component.set_attenuation_radius(91.)
    bounced('cold seam above the crown',(-3,3881,184),(-18,3885,164),(.46,.64,.82),(5.,15.),
            [(0,0),(1139,0),(1141,12),(1159,17),(1170,0),(1451,0),(1453,16),(1467,13),(1487,4)])
    crown_light=next(o for o in A.get_all_level_actors() if o.get_actor_label()=='Lock Nine standalone | cold seam above the crown')
    crown_light.light_component.set_lighting_channels(False,False,True);crown_light.light_component.set_attenuation_radius(50.)
    # Answer the survivors' last look with a short wet insert. Hold the room quiet.
    previous=next(s for s in cams.get_sections() if s.get_start_frame()==1384);previous.set_end_frame(1452)
    shot(1452,1488,'the drop behind the wire',45,
         lambda f,e:((-17.2+2.4*e,3843.8+1.9*e,146.6-.65*e),(-18.15,3890.,149.8-2.0*e)),4.2,
         lambda f,e:(-18.2,3888.8-2.3*ramp(f,1464,1481),151.4-5.*e),(-2.15,.30,(.72,.77,.83)))
    replacements={'A_SoloThreshold8':'A_WrenAlarmExit','A_VR_Resident8':'A_WrenAlarmCrowd','A_RefugeShift8':'A_WrenAlarmShelter'}
    for label in ('Night shift 08 | Sample2','Service exit | last runner'):
        for tr in root[label].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
            for sec in tr.get_sections():
                p=sec.params;n=p.animation.get_name()
                if n in replacements:p.animation=u.load_asset(D+replacements[n]);sec.params=p

