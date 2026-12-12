"""Use the original articulated EX-47E manipulator on the free side of each field conversion."""
import math,json
from pathlib import Path
import unreal as u
from relief_grapple_motion import rig,ramp
from relief_gripper_fit import finger_pose,knuckle_shift
from relief_splash_material import splash_finish

D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/'
MODULE='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Industrial/Modules/SM_EX47E_'
V=u.Vector

def install(body,actors,root,A,cams,key,clear,shot,bounced):
    def component_track(b,kind):
        t=next(iter(b.find_tracks_by_type(kind)),None) or b.add_track(kind)
        return next(iter(t.get_sections()),None) or t.add_section()
    def vis(b,events):
        sec=component_track(b,u.MovieSceneVisibilityTrack);sec.set_range(0,1488)
        ch=sec.get_all_channels()[0];clear(ch)
        for f,v in events:ch.add_key(u.FrameNumber(f),v)
    def actor(label,cls,parent):
        name='Lock Nine standalone | '+label
        o=actors.get(name) or A.spawn_actor_from_class(cls,V());o.set_actor_label(name);o.set_folder_path('Lock Nine/Standalone')
        o.root_component.set_mobility(u.ComponentMobility.MOVABLE);o.set_actor_enable_collision(False)
        how=u.AttachmentRule.SNAP_TO_TARGET;o.attach_to_actor(parent,'',how,how,how,False)
        return o,root.get(name) or body.add_possessable(o)
    def motion(b,rows):
        sec=component_track(b,u.MovieScene3DTransformTrack);sec.set_range(0,1488);cs=sec.get_all_channels()
        for ch in cs:clear(ch)
        for f,row in rows:
            for ch,val in zip(cs,row):key(ch,f,val)
    def finish(c):
        for j,name in enumerate(c.get_material_slot_names()):
            if str(name).split('.')[0] in ('Porcelain','Enamel','Graphite','Carbon'):
                c.set_material(j,u.load_asset(D+'M_Line_Gunmetal'))
        c.set_lighting_channels(True,True,False);c.set_cast_shadow(True)
    for unit in (1,2):
        sign=1 if unit==2 else -1
        side='Starboard' if unit==2 else 'Port'
        original='EX-47E %d | lowered '%unit+('plasma forearm' if unit==2 else 'rotary forearm')
        vis(root[original],[(0,False)])
        if unit==1 and 'EX47 | port rotary bearing' in root:vis(root['EX47 | port rotary bearing'],[(0,False)])
        hull=actors['EX-47E %d | graphite field conversion'%unit]
        skin,b=actor('unit %d | plated arm carriage'%unit,u.StaticMeshActor,hull)
        c=skin.static_mesh_component;c.set_static_mesh(u.load_asset(D+'SM_LockNine_ArmSaddles'));assert c.static_mesh
        for i,slot in enumerate(c.get_material_slot_names()):
            c.set_material(i,u.load_asset(D+('M_Line_Gunmetal' if str(slot).startswith('Plate') else 'M_Rail_OxideBlack')))
        c.set_lighting_channels(True,True,False)
        vis(b,[(0,True),(871,False)])
        frames=sorted({0,340,341,423,424,440,479,524,698,752,868,1487}|set(range(350,425))|set(range(479,568,2))|set(range(703,753,2))|set(range(805,873,2)))
        rows=[(f,rig(unit,f)) for f in frames]
        for name,part in [('forearm','Gauntlet'),('wrist','Hand')]:
            ob,b=actor('unit %d | salvage '%unit+name,u.StaticMeshActor,hull);c=ob.static_mesh_component
            c.set_static_mesh(u.load_asset(MODULE+part+side));assert c.static_mesh,part;finish(c)
            grip_rows=[]
            for f,(el,wr,_,p,y,h,g) in rows:
                # The calibrated grab needs its socket scale only while carrying weight.
                scale=1.+(.18*ramp(f,341,351)*(1-ramp(f,424,440)) if unit==2 else 0.)
                values=(*el,p,0.,y,1.,1.,1.) if part=='Gauntlet' else (*wr,h,0.,y,scale,scale,scale)
                grip_rows.append((f,values))
            motion(b,grip_rows);vis(b,[(0,True),(871,False)])
            if part=='Hand':palm=ob
        # The glove assembly has fifteen native knuckles. Key the local joint
        # rotations directly so the hand performs identically in game and MRQ.
        gr,gb=actor('unit %d | gripping fingers'%unit,u.EX47EHand,palm)
        gr.set_editor_property('starboard',unit==2)
        phalanges=[u.load_asset(MODULE+'Phalanx'+str(i)) for i in range(3)]
        gr.set_editor_property('finger_meshes',phalanges);gr.set_grip(.19)
        vis(gb,[(0,True),(871,False)])
        children={str(c.get_display_name()):c for c in gb.get_child_possessables()}
        for c in gr.get_components_by_class(u.StaticMeshComponent):
            nm=c.get_name();digit=int(nm.split('_')[0][-1]);j=int(nm[-1]);c.set_static_mesh(phalanges[j]);finish(c)
            cb=children.get(nm) or body.add_possessable(c);cb.set_parent(gb)
            position=c.get_relative_location().to_tuple() if hasattr(c,'get_relative_location') else c.relative_location.to_tuple()
            scale=c.relative_scale3d.to_tuple()
            keys=[]
            for f,(_,_,_,p,y,h,g) in rows:
                pitch,yaw=finger_pose(digit,j,f,sign,g)
                catch=ramp(f,358,371)*(1-ramp(f,400,414)) if unit==2 and digit==4 and j==0 else 0.
                pivot=(position[0]-12.6*catch+(knuckle_shift(digit,f,sign) if j==0 else 0.),position[1]+2.8*catch,position[2]-8.*catch)
                keys.append((f,(*pivot,0.,pitch,yaw,*scale)))
            motion(cb,keys)
    from relief_load_stage import install as fit_load
    foundation=fit_load(body,actors,root,A,actor,vis,motion,key,clear,D)
    alloy=splash_finish()
    def fx(label,asset,start,end,pos=(0,0,0),yaw=0.,scale=(1.,1.,1.)):
        o,b=actor(label,u.GeometryCacheActor,foundation)
        o.set_actor_relative_location(V(*pos),False,False)
        o.set_actor_relative_rotation(u.Rotator(roll=0,pitch=0,yaw=yaw),False,False)
        o.set_actor_relative_scale3d(V(*scale));o.set_actor_hidden_in_game(True)
        a=u.load_asset(D+asset);assert a,asset
        c=o.get_geometry_cache_component();c.set_geometry_cache(a);c.set_lighting_channels(True,True,False);c.set_cast_shadow('spray' not in label and 'water' not in label)
        if 'spray' in label:c.set_material(0,alloy)
        t=next(iter(b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)),None) or b.add_track(u.MovieSceneGeometryCacheTrack)
        for sec in t.get_sections():t.remove_section(sec)
        sec=t.add_section();sec.set_range(start,end);p=sec.params;p.geometry_cache_asset=a;sec.params=p
        vis(b,[(0,False),(start,True),(end,False)])
    for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
        fx('caught on the marked gripper | '+layer,'GC_LockNine_Slam'+layer,351,424)
    for j,(x,y,z,az,size) in enumerate([(140,-215,12,-28,2.55),(153,-218,14,61,2.15),(124,-202,11,-145,2.05)]):
        fx('impact spray '+str(j),'GC_LockNine_ImpactSpray',405+(j//2),426,(x,y,z),az,(size,size,size*1.45))
    for k,part in enumerate(('Grit','Metal')):
        fx('spall off the rail '+part,'GC_LockNine_Deck'+part,405,427,(141,-216,0),27+k*110,(.85,.85,.82))
    from relief_impact_powder import install as scatter_powder
    scatter_powder(foundation,actor,motion,vis,fx,D,405,427,(141.,-216.),False)
    # The 76 source frames between the old charging inserts were unused by the
    # master cut. They now show the counterattack after the plasma and its aftermath.
    for sec in list(cams.get_sections()):
        if sec.get_start_frame()==377:cams.remove_section(sec)
    hull_poses=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/LoadBearingPerformance.json').read_text())
    def grip_position(f):
        _,w,_,_,heading,tilt,_=rig(2,f)
        frame=u.Rotator(roll=tilt,pitch=0.,yaw=heading).quaternion()
        x,y,z,r,p,h=hull_poses[str(f)]['Hull']
        carriage=u.Rotator(roll=r,pitch=p,yaw=h).quaternion()
        pt=V(*w)+frame.rotate_vector(V(-12.6,-.6,-35.5))
        return V(486+x,1640+y,4+z)+carriage.rotate_vector(pt)
    framing=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/GripFraming.json').read_text())
    def framed(f):
        a,b=framing[f-351]
        center=V(*[(low+high)*.5 for low,high in zip(a,b)])
        return grip_position(f)*.31+center*.69
    def lift(f,e):
        # Let the hand travel within the frame first, then tilt up into the weight.
        p=sum((framed(max(351,min(396,f+off)))*weight for off,weight in
            ((-4,.10),(-2,.22),(0,.36),(2,.22),(4,.10))),V(0.,0.,0.))
        return ((942-20*e,1082+9*e,170+48*e),(p.x-14,p.y+8,p.z+6))
    shot(351,397,'the free hand takes the weight',30,lift,6.3,
         lambda f,e:grip_position(f).to_tuple(),(-.32,.38,(.90,.84,.79)))
    def floor(f,e):
        drop=ramp(f,398,406);t=max(0.,(f-405)/24.)
        recoil=math.sin(30*t)*math.exp(-8*t)*6.4
        return ((920-18*e,1160+13*e,85.-24.*drop+recoil),(647+30*(1-drop),1430+12*drop,339.-295.*drop+recoil*.5))
    shot(397,427,'impact across the flooded rail',33,floor,5.6,
         lambda f,e:(635,1462,155.-96*ramp(f,398,406)),(-.27,.85,(.92,.81,.77)))
    bounced('broken service window over the gripper',(758,1310,380),(631,1510,190),(.58,.73,.90),(150,68),
            [(0,0),(349,0),(351,1250),(392,1410),(409,1090),(423,0)])
    bounced('red return off the impact water',(454,1490,116),(635,1461,76),(1.,.45,.13),(70,35),
            [(0,0),(350,0),(355,420),(399,430),(405,850),(414,390),(424,0)])


    bounced('white edge across the hooked stalker',(810,1225,378),(631,1468,210),(.79,.75,.71),(112,67),
            [(0,0),(350,0),(352,935),(390,1360),(404,520),(423,0)])
    by={o.get_actor_label():o for o in A.get_all_level_actors()}
    for label,reach in [('broken service window over the gripper',660),('red return off the impact water',390),('white edge across the hooked stalker',610)]:
        by['Lock Nine standalone | '+label].light_component.set_attenuation_radius(reach)

    def first_landing(point):
        for i,(contact,when) in enumerate(zip(point,(551,557))):
            local=(contact[0]-486.,contact[1]-1640.,-2.55)
            size=1. if i==0 else .82
            for suffix in ('Fan','Wake'):
                fx('shoulder landing water '+suffix+str(i),'GC_LockNine_Water'+suffix,when,562,
                   local,-91. if i==0 else -85.,(size,size,size))
        # Old concrete billboards are saved actors. Suppress them on the flooded landing.
        for label,b in root.items():
            if label.startswith('Lock Nine standalone | shoulder landing ' ) and 'water' not in label:
                vis(b,[(0,False)])
        x,y,_=point[0]
        bounced('cool service light skimming the landing',(x-54,y+129,95),(x,y,15),(.61,.72,.79),(126,52),
                [(0,0),(546,0),(551,350),(559,312),(562,0)])
    return first_landing
