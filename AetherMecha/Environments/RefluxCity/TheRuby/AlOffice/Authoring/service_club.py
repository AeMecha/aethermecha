"""Dress the office, fit the sound-lock leaves, and bind the house cast to this cut."""
import bisect,math,json
from pathlib import Path
from office_picture_edit import retained_spans
import unreal as u

def stage_room(ctx):
    spawn,load,point,found=ctx
    V=u.Vector;cube='/Engine/BasicShapes/Cube'
    iron='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Materials/MI_Q_'
    club='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Booth/MI_Deck_'
    def model(label,asset,pos,scale,group,material=None,yaw=0,parent=None):
        a=spawn(u.StaticMeshActor,label,pos,group);c=a.static_mesh_component
        c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(load(asset));a.set_actor_scale3d(V(*scale))
        a.set_actor_rotation(u.Rotator(yaw=yaw),False)
        if material:c.set_material(0,load(material))
        if parent:
            keep=u.AttachmentRule.KEEP_WORLD
            a.attach_to_component(parent.root_component,'',keep,keep,keep,False);a.set_actor_enable_collision(False)
        return a
    def panel(label,pos,size,mat,group='Doors',parent=None):
        return model(label,cube,pos,[v/100 for v in size],group,mat,parent=parent)
    # A small edition of the bent glass lettering from the dance hall, on ceramic stand-offs.
    sign=(1518,427,144)
    panel('Bench 02 | sign pan',(sign[0],430.5,sign[2]),(120,3,37),iron+'MachineLacquer','Office')
    for color in ('Ruby','Ice','Orchid'):
        model('Bench 02 | '+color+' glass','/Game/AetherMecha/Environments/RefluxCity/TheRuby/Modules/SM_RefluxCity_WallNeon'+color,sign,(.194,.20,.194),'Office',yaw=180)
    for name,cd,color in [
        ('Amber | gooseneck desk practical',22,(1,.50,.24)),('Amber | bounce from desk',8,(.91,.61,.45)),
        ('CRT | twin screens',21,(.25,.72,.92)),('Club corridor | filtered spill',17,(.34,.20,.71)),
        ('Amber | spares cage',7,(.68,.30,.21)),('Blue | wall reflection',5,(.20,.42,.75))]:
        light=found[name].light_component;light.set_intensity(cd);light.set_light_color(u.LinearColor(*color,1))
    point('Sign | violet on enamel',(1527,398,156),(1514,438,144),1.3,(.63,.065,.30),103,68)
    point('Sign | reflected rim',(1539,390,159),(1530,332,114),10,(.66,.11,.36),158,57)
    point('CRT | soft desk key',(1496,279,148),(1531,333,112),12,(.45,.72,.83),156,50)
    # Each split leaf has a real vision slot, its own meeting stile, and a recessed pull.
    xx=2205; half=80.;open_offset=157.
    panel('Lock 3 | overhead runner',(xx,0,274),(25,648,17),iron+'Iron')
    filament=found['Intake filament'].light_component
    filament.set_intensity(24);filament.set_light_color(u.LinearColor(.38,.20,.54,1))
    point('Door | smoked violet wash',(2090,118,216),(2205,25,145),32,(.45,.21,.63),375,72)
    point('Door | worn steel return',(2093,-121,185),(2205,-47,118),25,(.22,.63,.79),340,72)
    for side,sg in [('port',-1),('starboard',1)]:
        y=sg*half
        def part(n,dx,dy,z,dim,mat):
            return panel('Lock 3 | '+side+' '+n,(xx+dx,sg*(half+dy),z),dim,mat,parent=root)
        root=panel('Lock 3 | '+side+' leaf',(xx,y,76),(11,159.5,151),iron+'GreyEnamel')
        part('header',0,0,228,(11,159.5,72),iron+'GreyEnamel')
        for dy,w in [(-67,25),(62,36)]:
            part('window stile',0,dy,172,(11,w,43),iron+'GreyEnamel')
        for dz in (154,190):
            part('window return',0,-4,dz,(14,109,5),iron+'Iron')
        for j in range(5):
            part('anti-spall bar',0,-46+j*20,173,(3,2.4,34),'/Game/AetherMecha/Materials/TheRuby/Unit04/MI_Unit04_Steel')
        part('meeting stile',-1,-76,131,(13,6,261),iron+'Iron')
        part('wayfinding light',-6.2,-65,92,(1.1,1.8,80),club+'Amber')
        part('recessed access plate',-6,18,64,(1.8,71,87),iron+'MachineLacquer')
        for z in (36,44,52,60):
            part('service louvre',-7.4,21,z,(2,37,2),'/Game/AetherMecha/Materials/TheRuby/Unit04/MI_Unit04_Steel')
        for z in (95,124):part('pull stand-off',-8,-36,z,(7,4,4),'/Game/AetherMecha/Materials/TheRuby/Unit04/MI_Unit04_Steel')
        part('grab rail',-11,-36,109.5,(3.6,3.6,32),'/Game/AetherMecha/Materials/TheRuby/Unit04/MI_Unit04_Steel')
        for z in (8,248):part('scuff rail',-6.2,1,z,(2,135,3),iron+'Iron')
        # The split ruby on the upper armour separates with the two leaves.
        for (y1,z1),(y2,z2) in [((0,244),(19,244)),((19,244),(28,232)),((28,232),(0,207)),((0,232),(28,232)),((12,244),(7,232)),((7,232),(0,207))]:
            mid=(xx-7.1,sg*(y1+y2)*.5,(z1+z2)*.5)
            line=panel('Lock 3 | split ruby inlay',mid,(1.1,1.45,math.hypot(y2-y1,z2-z1)),'/Game/AetherMecha/Materials/TheRuby/M_TheRuby_WallNeonRuby')
            line.set_actor_rotation(u.MathLibrary.make_rot_from_z(V(0,sg*(y2-y1),z2-z1)),False)
            keep=u.AttachmentRule.KEEP_WORLD
            line.attach_to_component(root.root_component,'',keep,keep,keep,False);line.set_actor_enable_collision(False)
        label=spawn(u.TextRenderActor,'Lock 3 | '+side+' stencil',(xx-6.4,sg*87,229),'Doors')
        label.root_component.set_mobility(u.ComponentMobility.MOVABLE);label.set_actor_rotation(u.Rotator(yaw=180),False)
        text=label.text_render;text.set_text('THE RUBY' if sg<0 else 'LOCK   03');text.set_world_size(12.8)
        text.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER);text.set_text_render_color(u.Color(161,170,162,255))
        keep=u.AttachmentRule.KEEP_WORLD;label.attach_to_component(root.root_component,'',keep,keep,keep,False)
        pos=V(xx,sg*(half+open_offset),76)
        root.set_actor_location(pos,False,True)
    for sg in (-1,1):
        panel('Lock 3 | pocket facing',(xx+3,sg*284,128),(21,67,256),iron+'Iron')
        panel('Lock 3 | brass clearance strip',(xx-8,sg*163,123),(4,3.2,246),club+'Bronze')
    for letter in 'ABC':
        c=found['House image screen '+letter].static_mesh_component
        c.set_material(2,load('/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/SignalWall/MI_SensualPrime_'+letter))

def stage_dancing(context,route,end):
    found,spawn,load,bind,sec=context
    clips='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/'
    src=Path(__file__).resolve().parents[2]/'SensualPrime/Source'
    pairs=json.loads((src/'couples.json').read_text())
    conductor=found['House choreography - soundtrack beat grid']
    beats=list(conductor.get_editor_property('beat_times'))
    house={}
    for part in conductor.get_editor_property('cast'):
        actor=part.get_editor_property('performer')
        clip=part.get_editor_property('loop')
        if actor and clip:
            house[actor.get_actor_label()]=(clip,part.get_editor_property('beat_offset'))

    def house_time(frame):
        # The music stem begins 43 seconds into the recording. The conductor
        # plays half a second of source animation for each detected beat.
        seconds=43.+frame/24.
        i=bisect.bisect_right(beats,seconds)-1
        return .5*(i+(seconds-beats[i])/(beats[i+1]-beats[i]))

    spans=[]
    for lo,hi in [(0,780),(780,end)]:
        source_time=house_time(lo)
        speed=(house_time(hi)-source_time)*24/(hi-lo)
        spans.append((lo,hi,source_time,speed))
    doubles={}
    cast={}
    fits=json.loads((src/'blink_shapes.json').read_text())
    boots={name:load(clips+'Eyelids/'+name) for name,fit in fits.items() if 'boots' in fit}
    def dance(a,clip,phase,rate,sections):
        c=a.skeletal_mesh_component
        fitted=boots.get(c.skeletal_mesh_asset.get_name())
        if fitted:
            # Use the same fitted shafts, foot weights and render LOD as Sensual Prime.
            original=c.skeletal_mesh_asset
            if original!=fitted:
                assert original.skeleton==fitted.skeleton and len(original.materials)==len(fitted.materials)
                costume=list(c.get_materials())
                c.set_skeletal_mesh_asset(fitted)
                for slot,material in enumerate(costume):
                    if material:c.set_material(slot,material)
            c.set_forced_lod(1)
        assert c.skeletal_mesh_asset.skeleton==clip.get_editor_property('skeleton'),a.get_actor_label()
        c.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
        d=c.get_editor_property('animation_data');d.anim_to_play=clip;d.saved_position=phase;d.saved_play_rate=rate;d.saved_looping=True;d.saved_playing=True;c.set_editor_property('animation_data',d)
        c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        tr=bind(a).add_track(u.MovieSceneSkeletalAnimationTrack)
        for lo,hi,offset,speed in sections:
            for first,last in retained_spans(lo,hi):
                section=sec(tr,first,last)
                params=section.params
                params.animation=clip
                params.first_loop_start_frame_offset=u.FrameNumber(round(((offset+(first-lo)*speed/24.)%clip.get_play_length())*48000))
                params.play_rate=u.MovieSceneTimeWarpExtensions.make_time_warp(speed)
                section.params=params
        cast[a.get_actor_label()]=clip.get_name()

    def stage_house_part(actor,source):
        clip,beat_offset=house[source]
        if actor.get_actor_label()!=source:
            doubles[source]=doubles.get(source,0)+1
            beat_offset+=3*doubles[source]
        duration=clip.get_play_length()
        sections=[(lo,hi,(time+.5*beat_offset)%duration,speed) for lo,hi,time,speed in spans]
        lo,_,offset,speed=sections[-1]
        dance(actor,clip,(offset-lo/24.*speed)%duration,speed,sections)

    for pair in pairs:
        # Leave the service path through the partners clear to Unit 04.
        if any(min(math.hypot(d['x']-p[0],d['y']-p[1]) for p in route[880::3]) < 34+d['radius'] for d in pair):continue
        for d in pair:
            name=d['actor'];xyz=(d['x'],d['y'],d['z']);yaw=d['yaw'];scale=d['scale']
            if name in found:a=found[name]
            else:
                original=found[d['source_actor']].skeletal_mesh_component
                a=spawn(u.SkeletalMeshActor,name,xyz,'Dancers');c=a.skeletal_mesh_component;c.set_skeletal_mesh_asset(original.skeletal_mesh_asset)
                for slot,mat in enumerate(original.get_materials()):
                    if mat:c.set_material(slot,mat)
            a.set_actor_location_and_rotation(u.Vector(*xyz),u.Rotator(yaw=yaw),False,True);a.set_actor_scale3d(u.Vector(scale,scale,scale))
            stage_house_part(a,d['source_actor'])
    for label,a in found.items():
        if label in cast or not isinstance(a,u.SkeletalMeshActor):continue
        if label.startswith(('Floor dancer','Hologram - Unit','Gallery patron')):
            stage_house_part(a,label)
        elif label.startswith(('Bar patron','DJ - house resident','Miner')):
            data=a.skeletal_mesh_component.get_editor_property('animation_data')
            if data.anim_to_play:
                dance(a,data.anim_to_play,data.saved_position,data.saved_play_rate,
                      [(0,end,data.saved_position,data.saved_play_rate)])
    return cast
