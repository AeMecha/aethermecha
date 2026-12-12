"""Verify the playable cut after reopening the map, including resolved hair and pose tracks."""
import sys,math,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'KilnFoundry'))
from scene import *
p=root+'/AzureGate/'
assert L.load_level(p+'L_OpeningDream_AzureGate')
seq=u.load_asset(p+'LS_OpeningDream_AzureGate')
ed=u.LevelSequenceEditorBlueprintLibrary;ed.open_level_sequence(seq)
actors=A.get_all_level_actors()
assert len(cuttrack(seq).get_sections())==19 and seq.get_playback_end()==1944
assert all(seq.locate_bound_objects(b,world()) for b in seq.get_bindings())
assert all('Kiln Gate' not in a.get_actor_label() for a in actors)
assert all('Kiln Gate' not in str(b.get_display_name()) for b in seq.get_bindings())
by={a.get_actor_label():a for a in actors}
assert by['Azure Gate | blue neon over canopy'].static_mesh_component.static_mesh.get_name()=='SM_Neon_AzureGate'
assert by['Station name over passengers'].static_mesh_component.get_material(1).get_name()=='M_Azure_AzureGate'
car=by['Azure Gate local'].static_mesh_component;assert car.get_material(car.get_material_index('RailDestination')).get_name()=='M_Azure_Blind'
armor=by['Azure Gate local | armour'].static_mesh_component
assert armor.get_material(armor.get_material_index('LED')).get_name()=='MI_KG_LED'
assert car.get_material(car.get_material_index('HeadlampLens')).get_name()=='M_Azure_HeadlightLens'
assert by['Azure Gate local | light scattering in the air'].static_mesh_component.get_material(0).get_name()=='M_Azure_TwinBeams'
assert by['Azure Gate | moving fog over the track bed'].static_mesh_component.get_material(0).get_name()=='M_Azure_Condensate'
assert len([a for a in actors if 'route light on' in a.get_actor_label()])==5
grooms=[a for a in actors if a.get_actor_label().startswith('Azure Gate |') and ' strands ' in a.get_actor_label()]
groom_times=[]
for f in [1082,1112,1155]:
    ed.set_current_time(f)
    for g in grooms:
        c=g.get_component_by_class(u.GroomComponent)
        asset=c.get_editor_property('groom_asset').get_name()
        cache=c.get_editor_property('groom_cache').get_name()
        if g.get_attach_parent_actor()==by['Off shift | Tomas']:
            assert asset=='GR_Jay_CloudLayers' and cache=='Jay_CloudUpdraft_guides_cache'
            assert c.get_material(0).get_name()=='M_CloudFeather' and c.get_is_hair_length_scale_enabled()
            groups=c.get_editor_property('groom_groups_desc')
            assert groups and all(.68<desc.get_editor_property('hair_length_scale')<.70 for desc in groups)
            groom_times.append(c.get_editor_property('elapsed_time'))
        else:
            assert '_Locks' in cache and asset.endswith('_Locks')
        assert g.get_attach_parent_actor() and str(g.get_attach_parent_socket_name()) in ['J_Bip_C_Head','Bip01-Head']
    for a in actors:
        n=a.get_actor_label()
        if n.startswith(('Platform practical','Azure Gate | route light','Azure Gate | hair edge','Boarding pool','Azure Gate local | port headlamp','Azure Gate local | starboard headlamp')):
            col=a.light_component.light_color;assert col.b>col.g>col.r,(n,col)
assert len(set(round(t,2) for t in groom_times))==3,groom_times
# Verify the scalp fit against the mesh reference head and the pockets on the actual outfit.
tomas=by['Off shift | Tomas']
mesh=tomas.skeletal_mesh_component.skeletal_mesh_asset
geometry=u.DynamicMesh()
u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(mesh,geometry,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
_,bones=u.GeometryScript_BoneWeights.get_all_bones_info(geometry)
bind_head=next(b.world_transform for b in bones if str(b.name).replace(' ','-')=='Bip01-Head')
groom=next(g for g in grooms if g.get_attach_parent_actor()==tomas)
fit=u.Transform();fit.translation=u.Vector(0,-.15,5.9)
expected=u.MathLibrary.compose_transforms(fit,u.MathLibrary.invert_transform(bind_head))
shell=by['Azure Gate | Tomas jacket pockets']
assert shell.get_attach_parent_actor()==tomas and str(shell.get_attach_parent_socket_name())=='Bip01-Spine'
assert shell.static_mesh_component.static_mesh.get_name()=='SM_Tomas_JacketPockets'
sc=tomas.skeletal_mesh_component
assert sc.get_material(sc.get_material_index('Anime portrait')).get_name()=='MI_Tomas_StationFace'
target_file=Path(__file__).resolve().parents[2]/'Source/AzureGate/Tomas_JacketPockets.json'
targets=json.loads(target_file.read_text())['targets']
assert (groom.root_component.relative_location-expected.translation).length()<.05
P=u.AnimPoseExtensions
for name in ('Harlan','Tomas','Ivo','Commuter'):
    clip=u.load_asset(p+'Passengers/A_AzureGate_'+name);opt=u.AnimPoseEvaluationOptions()
    b='J_Bip_C_Head' if name=='Commuter' else 'Bip01-Head'
    foot='J_Bip_L_Foot' if name=='Commuter' else 'Bip01-L-Foot'
    opt.evaluation_type=u.AnimDataEvalType.COMPRESSED
    person=by['Waiting for the outer local'] if name=='Commuter' else by['Off shift | '+name]
    opt.optional_skeletal_mesh=person.skeletal_mesh_component.skeletal_mesh_asset
    opt.should_retarget=True
    angles=[];heels=[];wrists=[]
    digits={side+'_'+digit:[] for side in ('L','R') for digit in ('Index','Middle','Ring','Little','Thumb')}
    for f in range(1080,1176):
        pose=P.get_anim_pose_at_time(clip,(f%192)/24.,opt)
        angles.append(P.get_bone_pose(pose,b,u.AnimPoseSpaces.WORLD).rotation.rotator().yaw)
        heels.append(P.get_bone_pose(pose,foot,u.AnimPoseSpaces.WORLD).translation)
        if name=='Commuter':
            hips=P.get_bone_pose(pose,'J_Bip_C_Hips',u.AnimPoseSpaces.WORLD).translation
            for side in ('L','R'):
                wrist=P.get_bone_pose(pose,'J_Bip_'+side+'_Hand',u.AnimPoseSpaces.WORLD).translation
                wrists.append(wrist-hips)
                assert -6.<wrist.z-hips.z<-1.5 and abs(wrist.x-hips.x)>20.,(side,wrist,hips)
            for digit,keys in digits.items():
                keys.append(P.get_bone_pose(pose,'J_Bip_'+digit+'2',u.AnimPoseSpaces.LOCAL).rotation)
        if name=='Tomas':
            for side in ('L','R'):
                goal=u.Vector(*targets[side]['wrist'])
                wrist=P.get_bone_pose(pose,'Bip01-'+side+'-Hand',u.AnimPoseSpaces.WORLD).translation
                tip=P.get_bone_pose(pose,'Bip01-'+side+'-Finger22',u.AnimPoseSpaces.WORLD).translation
                assert (wrist-goal).length()<.1 and wrist.z-tip.z>10.,(side,wrist,tip)
    if wrists:
        assert max(v.z for v in wrists)-min(v.z for v in wrists)<1.6
        # Check articulation independent of the hand moving through space.
        for digit,keys in digits.items():
            excursion=max(math.degrees(q.angular_distance(keys[0])) for q in keys)
            assert excursion>(4 if digit.endswith('Thumb') else 18),(digit,excursion)
            largest_step=max(math.degrees(a.angular_distance(b)) for a,b in zip(keys,keys[1:]))
            assert largest_step<8.,(digit,largest_step)
    base=angles[0];offsets=[(x-base+180)%360-180 for x in angles]
    head=max(offsets)-min(offsets);slide=max((x-heels[0]).length() for x in heels)
    assert head>13 and slide<.15,(name,head,slide)
    print('VERIFIED',name,'head turn degrees',round(head,1),'foot drift cm',round(slide,3))
ivo=by['Off shift | Ivo'];sk=ivo.skeletal_mesh_component
assert sk.get_material(sk.get_material_index('Anime portrait')).get_name()=='MI_Ivo_StationFace'
assert len(grooms)==4 and all(g.get_attach_parent_actor()!=ivo for g in grooms)
ed.close_level_sequence();print('EX47 SUCCESS')
