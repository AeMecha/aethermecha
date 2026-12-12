"""Two opposing trusses answer the measured kick with crossing ruby and copper fans."""
drop=song+round(72.89*24);double=song+round(180.58*24)
first_hit=tl['kicks'][0][0];hits=[(f,v) for f,v in tl['kicks'] if v>=.31]
fire_shots=json.loads((S/'ApprovedFire/shots.json').read_text())
# Let the red desk key carry Jay's dialogue without moving patterns across his eyes.
def camera_gate(frame):
    for b,e in [trace_cue['scene'],trace_cue['setup'],*[(s['start'],s['end']) for s in fire_shots]]:
        if b<=frame<e:return 0.
        if b-12<frame<b:return (b-frame)/12.
        if e<=frame<e+12:return (frame-e)/12.
    return 1.
for i in range(6):
    bank=i%2;lane=i//2;side=1 if bank else -1
    start=V(3010+lane*795,side*760,613+lane*21)
    warm=(i in (1,2,5));tint=(1,.26,.10) if warm else (1,.014,.032)
    fixture=lamp('House truss | '+str(i+1),start.to_tuple(),(start.x+230,side*190,6),0,tint,1470,20.)
    lc=fixture.light_component;lc.set_editor_property('inner_cone_angle',5.);lc.set_editor_property('outer_cone_angle',13.);lc.set_editor_property('source_radius',8.)
    body=mesh('Moving shaft | '+str(i+1),'/Engine/BasicShapes/Cube',start.to_tuple(),material=B+'/Light/MI_PrimeBeam'+('Copper' if warm else 'Garnet'))
    body.set_actor_enable_collision(False);body.static_mesh_component.set_cast_shadow(False)
    body.attach_to_component(fixture.root_component,'',u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,u.AttachmentRule.SNAP_TO_TARGET,False)
    body.root_component.set_relative_location(V(520,0,0),False,False);body.root_component.set_relative_rotation(R(pitch=-90),False,False);body.root_component.set_relative_scale3d(V(2.42,2.42,10.40))
    pose=sec(bind(fixture).add_track(u.MovieScene3DTransformTrack),0,end).get_all_channels()
    for ch,val in zip(pose,[*start.to_tuple(),0.,0.,0.,1.,1.,1.]):ch.set_default(val)
    strength={0:0.,song-1:0.};gel={0:0.,song-1:0.}
    active_hits={f:v for j,(f,v) in enumerate(hits) if (j+lane*2+bank)%4!=3 or v>.85}
    for f in range(song,off):
        if f%4==0 or f in active_hits or f in (song,first_hit,drop,double,off-1):
            section=math.floor((f-drop)/52)
            ph=2*math.pi*((f-drop)/208.+lane*.16)
            aim=V(start.x+side*240*math.sin(ph)+165*math.cos(.5*ph+i),side*(90-390*math.sin(ph*.5+lane*.67)),45.+60*(.5+.5*math.cos(ph)))
            angle=u.MathLibrary.find_look_at_rotation(start,aim)
            key(pose[4],f,angle.pitch);key(pose[5],f,angle.yaw)
        if f%2==0 or f in active_hits:
            tap=max((active_hits.get(f-j,0.)*v for j,v in [(0,1.),(1,.96),(2,.88),(3,.75),(4,.61),(5,.45),(6,.32),(7,.22),(8,.12)]),default=0.)
            pickup=max(0.,1.-abs(f-song-12)/36.)*.30
            early=(.06+.38*tap) if f>=first_hit else .0
            release=min(1.,max(0.,(f-(drop-15))/16.))
            phrase=(.28+.16*math.cos((f-drop)/52.*math.pi+lane+2.2*bank))
            power=(1.-release)*early+release*(phrase+tap*(1.10 if f>=double else .88))+pickup
            power*=camera_gate(f)*min(1.,(off-f)/43.)
            val=round(max(0.,power),3);strength[f]=round(2150*val,1);gel[f]=round(.62*val,3)
    strength[off]=gel[off]=0.
    float_track(lc,'Intensity','Intensity',strength,fixture);material_scalar(body,0,'Drive',gel)
# Motivate the blue-to-red cut with grazing practicals on an actual speaker cabinet.
for name,power,rgb,curve in [
 ('cold pickup',80,(.10,.38,.95),{0:1.,13:.9,34:.34,56:0.}),
 ('garnet pickup',82,(1.,.056,.03),{0:0.,12:.09,29:.52,50:1.,67:.9,73:0.})]:
    a=lamp('PA cabinet | '+name,(5188,647,331),(5266,693,306),0,rgb,192.,38.)
    float_track(a.light_component,'Intensity','Intensity',{f:v*power for f,v in curve.items()},a)

driver=mesh('House speaker | ribbed 28-inch woofer',B+'/Booth/SM_HousePADriver',(5256,693,306))
driver.set_actor_rotation(R(pitch=90),False)
driver.set_actor_enable_collision(False)
visible(driver,[(0,True),(72,False)])
cone_pose=sec(bind(driver).add_track(u.MovieScene3DTransformTrack),0,72).get_all_channels()
for channel,value in zip(cone_pose,[5256,693,306,0.,90.,0.,1.,1.,1.]):channel.set_default(value)
for f,x in [(0,0.),(11,0.),(13,-.38),(16,.12),(20,0.),(37,0.),(39,-.53),(42,.16),(46,0.),(71,0.)]:
    key(cone_pose[0],f,5256+x)
