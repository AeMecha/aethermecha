"""Audit the actual saved actor bindings, contact animation, cab lighting, and foot plants."""
from pathlib import Path
import gzip,json,math,unreal as u
from walker_cues import HEEL1,HEEL2,LOAD1,LOAD2
from departure_stage import B,E,A,levels
assert levels.load_level(B+'/L_OpeningDream')
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
source=Path(__file__).resolve().parents[1]/'Source/Walker'
with gzip.open(source/'Loader_motion.json.gz','rt') as fp:samples=json.load(fp)
for name in ('Carriage','ControlSticks','Canopy','FootPort','FootStarboard','ShinGuard','Telemetry','Stairs','CloseSwitch','SwitchHousing','HatchRodPort','HatchCylinderStarboard','BeamPort','BeamStarboard'):
    c=actors['Lantern loader | '+name].static_mesh_component
    assert c.static_mesh and all(m and m.get_name() not in ('WorldGridMaterial','DefaultMaterial') for m in c.get_materials()),name
stairs=actors['Lantern loader | Stairs']
stair_component=stairs.static_mesh_component
hulls=stair_component.static_mesh.get_editor_property('body_setup').get_editor_property('agg_geom').get_editor_property('convex_elems')
assert len(hulls)==16 and stairs.get_actor_enable_collision() and str(stair_component.get_collision_profile_name())=='BlockAll'
for name in ['eroded lintels','maintenance landing','runoff sump']:assert actors['Lantern bay | '+name].static_mesh_component.static_mesh
pilot=actors['Lantern loader | Pilot'];helmet=actors['Lantern loader | operator visor'];assert helmet.get_attach_parent_actor()==pilot
clip=E.load_asset(B+'/Performance/A_LanternSeatedControls');grips=[];contact=[]
options=u.AnimPoseEvaluationOptions();options.optional_skeletal_mesh=pilot.skeletal_mesh_component.skeletal_mesh_asset
options.evaluation_type=u.AnimDataEvalType.COMPRESSED
for i in range(337):
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(clip,i/24,options)
    for side,sign in [('L',1),('R',-1)]:
        wrist=u.AnimPoseExtensions.get_bone_pose(pose,'Bip01-'+side+'-Hand',u.AnimPoseSpaces.WORLD).translation
        grips.append(math.dist(wrist.to_tuple(),(sign*29.,28.,105.)))
    if 764<=i+648<=768:
        # A point measured on the distal thumb pad of Tomas's skinned LOD0 mesh.
        thumb=u.AnimPoseExtensions.get_bone_pose(pose,'Bip01-R-Finger02',u.AnimPoseSpaces.WORLD)
        pad=thumb.transform_location(u.Vector(1.29912,-.76858,-.31185))
        cap=samples[str(648+i)]['CloseSwitch']
        actual=(-5480.-pad.x,9300.-10.5-pad.y,-2902.+158.-43.+pad.z)
        contact.append(math.dist(actual,cap[:3]))
assert max(contact)<.28,contact
angles=[samples[str(f)]['Canopy'][3] for f in range(648,802)]
assert max(angles[:115])-min(angles[:115])<.01 and angles[0]>96. and abs(angles[-1])<.01
assert all(b<=a+.0001 for a,b in zip(angles,angles[1:]))
# Wrists stay planted on the fitted grips as the shoulders breathe.
assert max(grips)<.18,max(grips)
for frame,values in samples.items():
    for side in ('Port','Starboard'):
        for name,length in [('UpperArm',.70),('Gauntlet',.66),('Thigh',.91),('Shin',.91)]:
            assert abs(values[name+side][8]-length)<.00001,(frame,name,side)
# Verify the saved per-frame transforms of the lens, visible fog beam and actual spot all agree.
fog=actors['Lantern bay | cross-draft over the lane'].static_mesh_component
assert fog.get_material(0).get_name()=='M_BayMist'
def rotation(x):
    return u.Rotator(roll=x[3],pitch=x[4],yaw=x[5])
def footprint(values,side):
    spot=values['Spot'+side];direction=u.MathLibrary.get_forward_vector(rotation(spot))
    beam=u.MathLibrary.get_up_vector(rotation(values['Beam'+side]))
    face=-u.MathLibrary.get_right_vector(rotation(values['Lamp'+side]))
    assert min(direction.dot(beam),direction.dot(face))>.99995,(direction,beam,face)
    st=values['Carriage'];heading=math.radians(st[5])
    assert direction.z<-.40 and math.sin(heading)*direction.x-math.cos(heading)*direction.y>.55
    distance=(-2902.+1.8-spot[2])/direction.z
    x,y=spot[0]+distance*direction.x,spot[1]+distance*direction.y
    assert abs(x+5480.)<501 and -610.<y-9300.<-280.,(side,x,y)
    return math.cos(heading)*(x-st[0])+math.sin(heading)*(y-st[1])
sweep={}
for side in ('Port','Starboard'):
    hits=[footprint(v,side) for v in samples.values()]
    assert hits[-1]-hits[0]>380 and min(b-a for a,b in zip(hits,hits[1:]))>-.005
    sweep[side]={'left_to_right_cm':round(hits[-1]-hits[0],1)}
for name in ('LS_OpeningDream','LS_OpeningDream_Clean'):
    seq=E.load_asset(B+'/Edit/'+name);binding={str(b.get_display_name()):b for b in seq.get_bindings()}
    def xf(n):return next(tr for tr in binding['Lantern loader | '+n].get_tracks() if isinstance(tr,u.MovieScene3DTransformTrack)).get_sections()[0].get_all_channels()
    for part,start,end in [('FootPort',34.45,LOAD1),('FootStarboard',36.48,LOAD2)]:
        chan=xf(part)[2];keys=chan.get_keys()
        authored=[s[part][2] for s in samples.values()]
        height=max(k.get_value() for k in keys)-min(k.get_value() for k in keys)
        assert 24.<height<30. and abs(height-(max(authored)-min(authored)))<.01,(part,height)
        stance=[k.get_value() for k in keys if k.get_time().frame_number.value/24.<start-.09 or k.get_time().frame_number.value/24.>end+.09]
        assert all(abs(z-(-2902.+14.))<.005 for z in stance),stance
    for n in ['CabLight','SpotPort','SpotStarboard']:
        sub=binding['Lantern loader | '+n].get_child_possessables()[0]
        tr=sub.get_tracks()[0];ch=tr.get_sections()[0].get_all_channels()[0];assert ch.get_keys()[0].get_value()==0 and ch.get_keys()[-1].get_value()>1
    tr=next(tr for tr in binding['Lantern loader | Pilot'].get_tracks() if isinstance(tr,u.MovieSceneSkeletalAnimationTrack))
    assert sorted((s.get_start_frame(),s.get_end_frame(),s.params.animation.get_name()) for s in tr.get_sections())==[(0,648,'A_PlatformWait_Operator'),(648,984,'A_LanternSeatedControls'),(984,1992,'A_PlatformWait_Operator')]
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/BoardingBay')
(out/'Loader_Check.json').write_text(json.dumps({'forward_deck_sweep':sweep,'tracked_assemblies':len(next(iter(samples.values()))),'worst_seated_hand_displacement_cm':max(grips),'max_thumb_pad_to_cap_center_cm':max(contact),'operator_clip_seconds':clip.get_play_length(),'edited_sequences':2},indent=2))
print('LANTERN_LOADER_VERIFIED',max(grips))
