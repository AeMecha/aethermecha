"""Station-only cloth pockets and portrait material for the off-duty miner."""
from pathlib import Path
import hashlib,json
import unreal as u

def fit_pockets(actor, directory, shell_data):
    assets=u.EditorAssetLibrary
    shell=json.loads(Path(shell_data).read_text())
    key=directory+'/SM_Tomas_JacketPockets'
    digest=hashlib.sha256(Path(shell_data).read_bytes()).hexdigest()
    mesh=u.load_asset(key) if assets.does_asset_exist(key) else None
    if mesh is None or assets.get_metadata_tag(mesh,'PocketGeometry')!=digest:
        geom=u.DynamicMesh()
        for mat_id,part in enumerate(shell['panels']):
            data=u.GeometryScriptSimpleMeshBuffers()
            data.vertices=[u.Vector(*p) for p in part['v']]
            data.triangles=[u.IntVector(*indices) for indices in part['f']]
            data.uv0=[u.Vector2D(v[0]/17,v[2]/17) for v in part['v']]
            u.GeometryScript_MeshEdits.append_buffers_to_mesh(geom,data,mat_id)
        if mesh is None:
            opts=u.GeometryScriptCreateNewStaticMeshAssetOptions()
            opts.enable_recompute_normals=True
            opts.enable_recompute_tangents=True
            mesh,result=u.GeometryScript_NewAssetUtils.create_new_static_mesh_asset_from_mesh(geom,key,opts)
        else:
            opts=u.GeometryScriptCopyMeshToAssetOptions()
            opts.enable_recompute_normals=True
            opts.enable_recompute_tangents=True
            _,result=u.GeometryScript_AssetUtils.copy_mesh_to_static_mesh(geom,mesh,opts,u.GeometryScriptMeshWriteLOD())
        assert mesh and result==u.GeometryScriptOutcomePins.SUCCESS,(key,result)
        assets.set_metadata_tag(mesh,'PocketGeometry',digest)
        cloth='/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/Materials/MI_Miner_Web'
        ward='/Game/AetherMecha/Characters/TheRuby/Wardrobe/Materials/'
        mesh.static_materials=[u.StaticMaterial(material_interface=u.load_asset(path),material_slot_name=label)
                               for path,label in [(cloth,'Washed canvas'),(ward+'MI_Ruby_OiledStrap','Pocket binding'),(ward+'MI_Ruby_AntiqueBrass','Edge stitching')]]
        assert assets.save_loaded_asset(mesh,False)
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    label='Azure Gate | Tomas jacket pockets'
    shell_actor=next((a for a in actors.get_all_level_actors() if a.get_actor_label()==label),None)
    if shell_actor is None:
        shell_actor=actors.spawn_actor_from_class(u.StaticMeshActor,actor.get_actor_location())
    shell_actor.set_actor_label(label)
    shell_actor.set_folder_path('Azure Gate / Passengers')
    c=shell_actor.static_mesh_component
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_static_mesh(mesh)
    c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    c.set_editor_property('lighting_channels',actor.skeletal_mesh_component.get_editor_property('lighting_channels'))
    snap=u.AttachmentRule.SNAP_TO_TARGET
    shell_actor.attach_to_component(actor.skeletal_mesh_component,shell['anchor'],snap,snap,snap,False)
    t=shell['anchor_transform'];pose=u.Transform();pose.translation=u.Vector(*t[:3]);pose.rotation=u.Quat(*t[3:7]);pose.scale3d=u.Vector(*t[7:])
    shell_actor.set_actor_relative_transform(u.MathLibrary.invert_transform(pose),False,True)

def expose_scalp(actor,directory,passenger='Tomas'):
    sk=actor.skeletal_mesh_component;slot=sk.get_material_index('Anime portrait')
    assert slot>=0
    source=u.load_asset('/Game/AetherMecha/Characters/TheRuby/AnimeCast/Miners/Materials/MI_Miner_'+passenger+'_Face')
    e=u.EditorAssetLibrary;ml=u.MaterialEditingLibrary
    path=directory+'/M_Tomas_PortraitUnderGroom'
    if not e.does_asset_exist(path):
        mat=e.duplicate_asset(source.parent.get_path_name(),path)
        pin=u.MaterialProperty.MP_OPACITY_MASK
        prev=ml.get_material_property_input_node(mat,pin)
        port=ml.get_material_property_input_node_output_name(mat,pin) if prev else ''
        uv=ml.create_material_expression(mat,u.MaterialExpressionTextureCoordinate)
        mask=ml.create_material_expression(mat,u.MaterialExpressionCustom)
        mask.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT1)
        mask.set_editor_property('code','return (Atlas.x > 0.5 && Atlas.y < 0.5) ? 0.0 : 1.0;')
        param=u.CustomInput();param.set_editor_property('input_name','Atlas');mask.set_editor_property('inputs',[param])
        assert ml.connect_material_expressions(uv,'',mask,'Atlas')
        material_mask=mask
        if prev:
            material_mask=ml.create_material_expression(mat,u.MaterialExpressionMultiply)
            assert ml.connect_material_expressions(prev,port,material_mask,'A') and ml.connect_material_expressions(mask,'',material_mask,'B')
        mat.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
        assert ml.connect_material_property(material_mask,'',pin)
        ml.recompile_material(mat);assert e.save_loaded_asset(mat,False)
    mat=u.load_asset(path)
    path=directory+'/MI_'+passenger+'_StationFace'
    mi=u.load_asset(path) if e.does_asset_exist(path) else e.duplicate_asset(source.get_path_name(),path)
    ml.set_material_instance_parent(mi,mat)
    ml.update_material_instance(mi);assert e.save_loaded_asset(mi,False)
    sk.set_material(slot,mi)
