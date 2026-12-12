"""Optional finishing passes on the 24 fps Lock Nine master. Each pass has its own mute."""
import gzip
import json
import math
from pathlib import Path
import unreal as u
from relief_cues import ramp
from relief_traffic import sweep
from relief_standalone_edit import FRAMES

B = '/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape'
EDIT = B+'/Edit'
FOLDER = EDIT+'/VisualRefinements'
D = B+'/Relief/'
E=u.EditorAssetLibrary
A=u.get_editor_subsystem(u.EditorActorSubsystem)
T=u.AssetToolsHelpers.get_asset_tools()
V=u.Vector
PREFIX='Lock Nine finish | '
PASSES=(
    ('Throw','Throw and flooded rail'),
    ('Exchange','Exchange shutter and haze'),
    ('Contact','Stalker water contact'),
    ('Discharges','Plasma seam and reactor pressure'),
    ('Refuge','Emergency light on Sera and Wren'),
    ('Inspection','Inspection grille and gaze'),
    ('Spyder','Spyder at the crossing'),
    ('Aftermath','Blood and impact aftermath'),
    ('Vessels','Orange nanobot veins'),
    ('PhysicalContact','Tin, canopy and Wren'),
)
def asset(path):
    obj=E.load_asset(path)
    assert obj,path
    return obj

def attach(master):
    for tr in list(master.find_tracks_by_type(u.MovieSceneSubTrack)):
        if str(tr.get_display_name()) in [label for _,label in PASSES]:
            master.remove_track(tr)
    for short,label in PASSES:
        tr=master.add_track(u.MovieSceneSubTrack)
        tr.set_display_name(label)
        sec=tr.add_section()
        sec.set_sequence(asset(FOLDER+'/LS_'+short))
        sec.set_range(0,FRAMES)
        params=sec.parameters
        params.hierarchical_bias=1700 if short=='PhysicalContact' else (1600 if short=='Spyder' else 1500)
        sec.parameters=params

def key(channel,frame,value):
    channel.add_key(u.FrameNumber(int(frame)),float(value),interpolation=u.MovieSceneKeyInterpolation.LINEAR)

def section(track,span):
    sec=track.add_section()
    sec.set_range(*span)
    sec.set_completion_mode(u.MovieSceneCompletionMode.RESTORE_STATE)
    return sec

def transform(binding,rows,span):
    track=binding.add_track(u.MovieScene3DTransformTrack)
    channels=section(track,span).get_all_channels()
    for f,row in rows:
        for ch,val in zip(channels,row):
            key(ch,f,val)

def visibility(binding,spans):
    tr=binding.add_track(u.MovieSceneVisibilityTrack)
    for lo,hi in spans:
        ch=section(tr,(lo,hi)).get_all_channels()[0]
        ch.set_default(True)
        ch.add_key(u.FrameNumber(lo),True)

def hide(binding,lo,hi):
    tr=binding.add_track(u.MovieSceneVisibilityTrack)
    ch=section(tr,(lo,hi)).get_all_channels()[0]
    ch.set_default(False)
    ch.add_key(u.FrameNumber(lo),False)

def prop(binding,path,rows,span):
    tr=binding.add_track(u.MovieSceneFloatTrack)
    tr.set_property_name_and_path(path.split('.')[-1],path)
    ch=section(tr,span).get_all_channels()[0]
    for f,val in rows:key(ch,f,val)

def begin(short):
    global seq, bindings
    path=FOLDER+'/LS_'+short
    seq=E.load_asset(path) if E.does_asset_exist(path) else T.create_asset('LS_'+short,FOLDER,u.LevelSequence,u.LevelSequenceFactoryNew())
    for b in list(seq.get_bindings()):
        if b.is_valid():b.remove()
    for tr in list(seq.get_tracks()):seq.remove_track(tr)
    seq.set_display_rate(u.FrameRate(24,1))
    seq.set_playback_start(0);seq.set_playback_end(FRAMES)
    bindings={}
    return seq

def bind(ob):
    if ob not in bindings:bindings[ob]=seq.add_possessable(ob)
    return bindings[ob]

def child(ob,comp):
    b=bind(comp);b.set_parent(bind(ob));return b

def lookup(name):return actors[name]

def new(name,cls,p):
    label=PREFIX+name
    ob=actors.get(label)
    if ob is None:
        ob=A.spawn_actor_from_class(cls,V(*p));actors[label]=ob
    ob.modify();ob.set_actor_label(label);ob.set_folder_path('Lock Nine/Optional visual passes/'+seq.get_name()[3:])
    ob.root_component.set_mobility(u.ComponentMobility.MOVABLE)
    ob.set_actor_location(V(*p),False,False);ob.set_actor_enable_collision(False)
    ob.set_actor_hidden_in_game(True)
    return ob

def geo(name,m,mat,p,d,spans,rot=(0,0,0)):
    ob=new(name,u.StaticMeshActor,p)
    c=ob.static_mesh_component;c.set_static_mesh(asset('/Engine/BasicShapes/'+m));c.set_material(0,asset(mat))
    c.set_lighting_channels(True,True,False);c.set_cast_shadow(m!='Plane')
    ob.set_actor_rotation(u.Rotator(roll=rot[0],pitch=rot[1],yaw=rot[2]),False)
    ob.set_actor_scale3d(V(*(size/100 for size in d)))
    visibility(bind(ob),spans)
    return ob

def facing(heading):
    theta=math.radians(heading)
    r=u.MathLibrary.make_rot_from_xy(V(math.cos(theta),math.sin(theta),0),V(0,0,1))
    return r.roll,r.pitch,r.yaw

def material(name):return FOLDER+'/M_Rail_'+name

def light(name,p,aim,rgb,size,radius,keys,span):
    ob=new(name,u.RectLight,p)
    ob.set_actor_rotation(u.MathLibrary.find_look_at_rotation(V(*p),V(*aim)),False)
    c=ob.light_component;c.set_light_color(u.LinearColor(*rgb,1))
    c.set_attenuation_radius(radius);c.set_editor_property('source_width',size[0]);c.set_editor_property('source_height',size[1])
    c.set_lighting_channels(True,True,False);c.set_intensity(0.)
    c.set_volumetric_scattering_intensity(.13);c.set_cast_shadows(True)
    visibility(bind(ob),[span]);prop(child(ob,c),'Intensity',keys,span)
    return ob

def level(name,keys,span):
    ob=lookup(name);prop(child(ob,ob.light_component),'Intensity',keys,span)

def cache(name,model,p,sz,yaw,lo,hi,mat=None,rate=1.,parent=None):
    ob=new(name,u.GeometryCacheActor,p)
    if parent:
        snap=u.AttachmentRule.SNAP_TO_TARGET
        ob.attach_to_actor(parent,'',snap,snap,snap,False)
        ob.set_actor_relative_location(V(*p),False,False)
    ob.set_actor_relative_rotation(u.Rotator(yaw=yaw),False,False)
    ob.set_actor_relative_scale3d(V(*sz));c=ob.get_geometry_cache_component()
    gc=asset(D+model);c.set_geometry_cache(gc);c.set_cast_shadow(False);c.set_lighting_channels(True,True,False)
    c.set_material(0,asset(mat) if mat else gc.materials[0])
    b=bind(ob);sec=section(b.add_track(u.MovieSceneGeometryCacheTrack),(lo,hi))
    pr=sec.params;pr.geometry_cache_asset=gc;pr.play_rate=rate;sec.params=pr
    visibility(b,[(lo,hi)])
    return ob

def camera(name,span,pose,focus=None):
    ob=lookup('Lock Nine standalone | '+name)
    rows=[]
    for f in range(*span):
        p,at=pose(f)
        r=u.MathLibrary.find_look_at_rotation(V(*p),V(*at))
        rows.append((f,(*p,0,r.pitch,r.yaw,1,1,1)))
    transform(bind(ob),rows,span)
    cc=ob.get_cine_camera_component()
    if focus:prop(child(ob,cc),'FocusSettings.ManualFocusDistance',focus,span)
    return child(ob,cc)

def throw():
    def land(f):
        drop=ramp(f,753,757);kick=math.sin((f-761)*.84)*math.exp(-.33*max(0,f-761))*1.9 if f>=761 else 0.
        return (922-(f-753)*.29,1155+(f-753)*.16,87.-7*drop+kick),(648,1440,127.-60*drop+.40*kick)
    c=camera('impact across the flooded rail',(753,779),land,[(753,400),(760,402),(778,401)])
    prop(c,'PostProcessSettings.MotionBlurAmount',[(753,.24),(778,.24)],(753,779))
    for j in range(31):
        hide(bind(lookup('Lock Nine standalone | impact concrete powder %02d'%j)),761,765+(j%3))
    cache('water pushed down the rail','GC_LockNine_WaterFan',(626,1424,5.4),(1.45,.59,.68),-36,761,779)
    cache('return wave on the rail','GC_LockNine_WaterWake',(625,1424,5.2),(1.65,.59,.81),-36,762,779)
    light('cool edge in the landing water',(782,1312,160),(625,1423,11),(.58,.77,.90),(104,14),330,
          [(753,110),(760,130),(763,460),(768,310),(778,180)],(753,779))

def exchange():
    from math import sin
    def wide(f):
        t=ramp(f,40,109)
        return (754-54*t,1418+63*t,345+9*t),(-276-45*t,95+136*t,111+5*t)
    c=camera('the runners reach the switchboard',(40,110),wide,[(40,1590),(109,1510)])
    prop(c,'CurrentFocalLength',[(40,25),(109,25)],(40,110))
    # The lateral service shutter is seen across the market and in reverse over the defenders.
    spans=[(0,110),(551,630)];x=-838;y=834
    metal=D+'M_Line_Gunmetal';rail=D+'M_Rail_OxideBlack'
    geo('side shutter back', 'Cube',rail,(x-6,y,116),(14,155,232),spans)
    for j in range(13):
        geo('return shutter slat %02d'%j,'Cube',metal,(x+4,y,13+j*16),(4,144,6),spans)
    for side in (-1,1):
        geo('shutter jamb '+str(side),'Cube',metal,(x+6,y+82*side,128),(15,10,256),spans)
    geo('double signal housing','Cube',rail,(x+10,y,246),(19,84,35),spans)
    for j,dy in enumerate((-18,18)):
        geo('evacuation slit '+str(j),'Cube',material('GateLens'),(x+22,y+dy,247),(6,16,22),spans)
    geo('signal visor','Cube',metal,(x+22,y,267),(39,94,4),spans)
    geo('shutter light broken in the water','Plane',material('GateReflection'),(-646,y,5.8),(72,280,1),spans,(0,0,-77))
    for lo,hi in spans:
        light('spill from side gate '+str(lo),(-786,y,240),(-620,y-65,4),(.22,.72,.67),(62,18),530,
              [(lo,540),(hi-1,540)],(lo,hi))
    for j,(px,py,width,height) in enumerate([(-494,-762,830,135),(-671,361,810,106),(-568,1153,480,79)]):
        geo('air behind the crossing '+str(j),'Plane',material('AisleMist'),(px,py,height*.77),(width,height,1),spans,facing(6+15*j))

def contact():
    # Front-feet positions are measured on the lower silhouette of each posed attacker.
    for j,(start,end,p,yaw) in enumerate([(239,258,(305,325,5.4),-46),(249,268,(356,285,5.4),74),
            (261,282,(292,236,5.5),-56),(591,611,(143,837,5.5),29),(610,630,(96,945,5.4),52)]):
        ob=geo('paw pressure ring '+str(j),'Plane',material('RipplingSurface'),p,(10,15,1),[(start,end)],(0,0,yaw))
        rows=[]
        for f in range(start,end):
            t=(f-start)/(end-start)
            size=7+101*(1-math.exp(-2*t))
            rows.append((f,(*p,0,0,yaw,size/100,.66*size/100,1)))
        transform(bind(ob),rows,(start,end))
        cache('knuckle bow wave '+str(j),'GC_LockNine_WaterFan',p,(.20,.14,.12),yaw,start,start+14)
        light('moving water on the knuckles '+str(j),(p[0]+45,p[1]+35,46),(p[0]-5,p[1]-7,15),
              (.48,.65,.75),(34,4),135,[(start,11),(start+3,35),(start+8,24),(end-1,0)],(start,end))

def discharges():
    for j in (0,1,3,4,6,7,8,10,11,13):
        hide(bind(lookup('Burning rail | %02d fire and smoke'%j)),493,551)
    for j,source in enumerate(range(447,478,3)):
        x,y,z=sweep(source/24); x2,y2,_=sweep((source+3)/24)
        f=source+66;angle=math.degrees(math.atan2(y2-y,x2-x))
        zfloor=9 if min(x,x2)<-620 else 5.3
        geo('hot seam %02d'%j,'Plane',material('SeamHeat'),((x+x2)/2,(y+y2)/2,zfloor+j*.013),
            (max(22,math.hypot(x2-x,y2-y)*1.5),31+(j%3)*4,1),[(f,551)],(0,0,angle))
        air=geo('heat along the seam '+str(j),'Plane',D+'M_Rail_ImpactAir',(x,y,41),(115,81,1),[(f,551)],facing(angle))
        c=air.static_mesh_component
        for index,val in enumerate((source/24,2.1*j,.0039,2.4)):c.set_default_custom_primitive_data_float(index,val)
    light('pressure flash behind Unit Two',(561,1820,275),(235,1190,44),(1.,.68,.38),(46,35),2600,
          [(1083,0),(1085,59000),(1087,41000),(1090,11500),(1095,1300),(1100,0)],(1083,1101))
    for j,(px,py,h,reach,wide) in enumerate([(364,1560,142,1030,760),(152,1260,106,690,610),(-42,1038,46,205,330)]):
        lo=1087+j*3;hi=1119
        rot=facing(-20+j*15)
        ob=geo('advancing dust front '+str(j),'Plane',material('PressureDust'),(px,py,h),(wide,h*2,1),[(lo,hi)],rot)
        rows=[]
        for f in range(lo,hi):
            t=(f-lo)/(hi-lo);travel=1-math.exp(-3*t)
            rows.append((f,(px-reach*.40*travel,py-reach*.82*travel,h+(22+j*4)*travel,
                            *rot,wide*(.58+.87*travel)/100,(h*2)*(.43+.86*travel)/100,1)))
        transform(bind(ob),rows,(lo,hi))

def refuge():
    for name,v in [('Refuge | door edge on an open hand',36),('Lock Nine standalone | return from shutter jamb',84),
                   ('Refuge | floor spill',135),('Refuge | the woman listens',77)]:
        level(name,[(1165,v),(1296,v)],(1165,1297))
    light('soft rescue light off the landing',(-105,2813,91),(-50,2853,145),(1,.15,.085),(52,32),208,
          [(1165,13),(1215,18),(1296,12)],(1165,1297))
    light('inspection slit in Wrens eyes',(53,3793,144),(94,3778,125),(1,.14,.09),(17,3.2),115,
          [(1383,4),(1390,9),(1396,13),(1403,6),(1408,5)],(1383,1409))
    light('red floor bounce below Wren',(64,3810,75),(96,3778,125),(1,.095,.054),(46,35),136,
          [(1383,7),(1391,11),(1408,8)],(1383,1409))

def inspection():
    lo,hi=1669,1705
    cam=lookup('Lock Nine standalone | the drop behind the wire')
    cc=child(cam,cam.get_cine_camera_component())
    prop(cc,'FocusSettings.ManualFocusDistance',[(lo,24),(1673,24),(1676,26),(1681,37),(1687,48),(1693,49),(1704,50)],(lo,hi))
    prop(cc,'CurrentAperture',[(lo,4.8),(1704,4.8)],(lo,hi))
    spans=[(lo,hi)];wire=D+'M_Rail_WindowWire'
    geo('horizontal inspection wire','Cylinder',wire,(-16,3869,144.75),(.095,.095,41),spans,(0,88,0))
    geo('vertical inspection wire','Cylinder',wire,(-22.1,3869,149),(.085,.085,30),spans)
    # Thin liquid bridge from the underside of the wire to the weight of the bead.
    x,y,z=-19.2,3868.95,144.94
    bead=geo('droplet gathering below wire','Sphere',D+'M_Rail_WindowSaliva',(x,y,z),(.22,.22,.30),spans)
    thread=geo('neck of the droplet','Cylinder',D+'M_Rail_WindowSaliva',(x,y,z),(.05,.05,.3),[(lo,1698)])
    a=[];b=[]
    for f in range(lo,hi):
        t=ramp(f,lo,1697);fall=max(0,f-1697)/24
        dz=.12+1.04*t+min(20,347*fall*fall)
        a.append((f,(x,y,z-dz,0,0,0,.0025+.0020*t,.0026+.0021*t,.0033+.0039*t)))
        if f<1698:b.append((f,(x,y,z-dz*.5,0,0,0,.00056-.00031*t,.00056-.00031*t,dz/100)))
    transform(bind(bead),a,spans[0]);transform(bind(thread),b,(lo,1698))
    light('glint on the inspection wire',(-20.6,3867.8,145.9),(x,y,z),(.55,.70,.82),(1.7,.35),7,
          [(1669,4),(1674,6),(1684,3),(1698,2),(1704,1)],(lo,hi))
    close=section(seq.add_track(u.MovieSceneFadeTrack),(1700,1705)).get_all_channels()[0]
    for f,value in ((1700,0.),(1701,.12),(1702,.48),(1703,.89),(1704,1.)):
        key(close,f,value)
    for keyname in ('MilkIris','Catchlight'):
        eye=lookup('Lock Nine standalone | inspection subject | '+keyname)
        r=eye.root_component
        origin=r.relative_location.to_tuple();rot=r.relative_rotation;scale=r.relative_scale3d.to_tuple()
        transform(bind(eye),[(f,(origin[0]-shift,origin[1]+shift*.14,origin[2]+shift*.15,
                                  rot.roll,rot.pitch,rot.yaw,*scale)) for f,shift in
                             ((1669,0),(1681,.02),(1685,.12),(1688,.48),(1692,.54),(1704,.50))],(lo,hi))


def runner_reaction(f):
    k=ramp(f,67,104);q=ramp(f,40,109)
    wide_pos=(754-54*q,1418+63*q,345+9*q)
    wide_aim=(-276-45*q,95+136*q,111+5*q)
    approach=(21.,472.,206.)
    center=(-229.+7*q,-1350+f*14.5,209.)
    return tuple(a+(b-a)*k for a,b in zip(wide_pos,approach)),tuple(a+(b-a)*k for a,b in zip(wide_aim,center))

def spyder():
    pilot=lookup('Spyder | first through the exchange')
    mesh=pilot.skeletal_mesh_component.skeletal_mesh_asset
    source=B+'/Performance/A_Spyder_Saddle'
    name=FOLDER+'/A_Spyder_SeesTheHorde'
    anim=asset(name) if E.does_asset_exist(name) else E.duplicate_asset(source,name)
    names=list(map(str,mesh.get_all_morph_target_names()))
    sk=mesh.skeleton;c=anim.controller
    c.open_bracket('Fear at the crossing',False)
    curves={'BRW_Sorrow':(.47,.85,.80),'BRW_Surprised':(.20,.48,.37),'EYE_Surprised':(.57,.98,.91),'EYE_Spread':(.12,.40,.31),'ALL_Surprised':(.08,.21,.18),
            'MTH_A':(.08,.27,.12),'MTH_Down':(.31,.71,.54),'MTH_O':(.05,.22,.14),'MTH_Sorrow':(.13,.39,.32)}
    applied=[]
    for suffix,(base,peak,rest) in curves.items():
        n=next((n for n in names if n.endswith('Fcl_'+suffix)),None)
        if not n:continue
        propid=u.AnimationCurveIdentifier();propid.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
        sk.add_curve_meta_data(n);sk.set_curve_meta_data_morph_target(n,True)
        if not u.AnimationLibrary.does_curve_exist(anim,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(propid,4,False)
        events=[(0,base),(32,base),(43,base*.92),(51,peak),(62,peak*.95),
                (71,rest),(78,peak if 'MTH' in suffix else rest*.96),(92,rest),(103,peak*.96),(134,rest),(169,base)]
        assert c.set_curve_keys(propid,[u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in events],False)
        applied.append(suffix)
    assert any('BRW' in x or 'EYE' in x for x in applied) and 'MTH_A' in applied, (names,applied)
    # Start from the established saddle and turn the head just ahead of the shoulders.
    data=json.load(gzip.open(Path(__file__).resolve().parents[1]/'Source/Saddle.json.gz','rt'))
    for bone,share,lag in [('J_Bip_C_Neck',.48,0),('J_Bip_C_Head',.52,-2),('J_Bip_C_Chest',.18,4)]:
        rows=data['tracks'][bone];r=[]
        for frame,row in enumerate(rows):
            f=frame-lag
            look=ramp(f,36,55)*(1-ramp(f,61,87))+.82*ramp(f,84,99)*(1-ramp(f,111,128))
            recoil=ramp(f,46,53)*(1-ramp(f,60,82))+.83*ramp(f,90,98)*(1-ramp(f,110,128))
            tilt=u.Rotator(yaw=-17*look*share,pitch=(-8*recoil+3*look)*share,roll=1.8*look*share).quaternion()
            r.append(u.Quat(*row[3:7])*tilt)
        assert c.set_bone_track_keys(bone,[V(*row[:3]) for row in rows],r,[V(*row[7:]) for row in rows],False)
    c.close_bracket(False);assert E.save_loaded_asset(anim,False)
    tr=bind(pilot).add_track(u.MovieSceneSkeletalAnimationTrack)
    sec=section(tr,(0,110));pr=sec.params;pr.animation=anim;sec.params=pr
    level('Runner work lamp | key',[(0,0),(31,0),(34,100),(49,125),(71,119),(92,88),(109,83)],(0,110))
    # A moving ensemble crosses the foreground of the same continuous lens move.
    # Land at seated eye height as the walker passes between two fleeing workers.
    cc=camera('the runners reach the switchboard',(66,110),runner_reaction,
              [(66,1568),(75,1520),(84,1210),(93,831),(103,480),(109,373)])
    prop(cc,'CurrentFocalLength',[(66,25),(79,26),(89,33),(99,43),(109,48)],(66,110))
    prop(cc,'PostProcessSettings.MotionBlurAmount',[(66,.27),(88,.23),(101,.12),(109,.12)],(66,110))
    prop(cc,'CurrentAperture',[(66,6.3),(94,8),(109,8)],(66,110))
    print('Fear morphs',applied)

def aftermath():
    from relief_breach_stage import mark
    from relief_cues import fallen_position
    fluid=D+'M_Rail_CabFlecks'
    def stain(name,p,sz,yaw,start,full,end):
        o=geo(name,'Plane',material('BloodOnConcrete'),p,sz,[(start,end)],(0,0,yaw))
        rows=[]
        for f in range(start,full+1):
            t=ramp(f,start,full)
            rows.append((f,(*p,0,0,yaw,(.12+.88*t)*sz[0]/100,(.09+.91*t)*sz[1]/100,1)))
        transform(bind(o),rows,(start,end))
    for j,(x,y,yaw) in enumerate([(271,301,22),(313,253,7),(299,202,-17)]):
        f=242+7*j
        stain('blood collecting behind the drag '+str(j),(x,y,5.38+j*.06),(77+17*j,117,1),yaw,f,f+15,282)
        cache('spray off the feeding pack '+str(j),'GC_LockNine_CabFlecks',(x,y,28+j*6),
              (.74,.83,.72),yaw+62,f,f+17,fluid,1.13)
    x,y,z=mark(1,'eye',609/24)
    cache('fine wet flecks at the keeper visor','GC_LockNine_CabFlecks',(x+8,y+9,z-4),(1.02,1.13,1.16),-75,825,841,fluid,1.1)
    for j in range(4):
        x,y,_=fallen_position(j)
        stain('wetting around fallen armor '+str(j),(x+12-j*6,y-10,5.50+j*.053),
              (93+7*j,137+j*8,1),19+j*37,933+j*4,961+j*4,1118)
    for j,f in enumerate((935,945,954)):
        cache('droplets falling from the feeding jaw '+str(j),'GC_LockNine_CabFlecks',
              (238-j*2,1473+j*3,37+j%2*7),(.76,.70,.68),-54+j*28,f,f+17,fluid)
    stain('widening pool beneath the fallen keeper',(237,1475,5.65),(106,158,1),-19,929,950,968)
    # A thin loaded strand pulls from the feeding jaw and snaps under its own weight.
    for j,(x,y,z,f) in enumerate([(239,1478,39,937),(230,1471,37,949)]):
        end=f+14
        o=geo('viscous thread at the rail '+str(j),'Sphere',fluid,(x,y,z),(1.5,1.4,5),[(f,end)])
        rows=[]
        for k in range(f,end):
            phase=ramp(k,f,f+9);fall=max(0,k-f-9)/24
            width=(1.6-.91*phase)/100;length=(3.1+13*phase)*(1-.78*ramp(k,f+9,end))/100
            rows.append((k,(x+2*phase,y+phase,z-6*phase-430*fall*fall,0,10-3*phase,0,width,width,length)))
        transform(bind(o),rows,(f,end))
    hull=lookup('Unit Two | near shoulder splash').get_attach_parent_actor()
    for j,(x,y,z,angle,f) in enumerate([(7,-25,304,149,1026),(-8,-28,315,-42,1030),(9,-25,303,169,1033)]):
        cache('dark discharge across cab harness '+str(j),'GC_LockNine_CabFlecks',(x,y,z),
              (1.36,1.22,1.16),angle,f,f+23,fluid,1.,hull)

def install():
    global actors
    l=u.get_editor_subsystem(u.LevelEditorSubsystem)
    assert l.load_level(B+'/L_Reflux_PumpExchange')
    master=asset(EDIT+'/LS_LockNine_Standalone')
    old=EDIT+'/Versions/LS_LockNine_BeforeVisualRefinements'
    if not E.does_asset_exist(old):
        E.make_directory(EDIT+'/Versions')
        prior=E.duplicate_asset(EDIT+'/LS_LockNine_Standalone',old)
        assert prior
        for tr in list(prior.find_tracks_by_type(u.MovieSceneSubTrack)):
            if str(tr.get_display_name()) in [label for _,label in PASSES]:prior.remove_track(tr)
        assert E.save_loaded_asset(prior,False)
    E.make_directory(FOLDER)
    from relief_visual_materials import build
    build(FOLDER)
    actors={o.get_actor_label():o for o in A.get_all_level_actors()}
    for (short,label),build_pass in zip(PASSES,(throw,exchange,contact,discharges,refuge,inspection,spyder,aftermath)):
        s=begin(short);build_pass();assert E.save_loaded_asset(s,False);print('STAGED',label)
    from relief_vessels import import_fields,mesh_performances,install_layer
    import_fields();mesh_performances(master)
    vessels=begin('Vessels');install_layer();assert E.save_loaded_asset(vessels,False)
    from relief_contact_edit import install as install_contact
    install_contact(master);assert E.save_loaded_asset(master,False)
    assert l.save_current_level()
    print('LOCK CHECK OK')

