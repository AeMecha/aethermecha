import unreal as u
base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert level.load_level(base+'/L_OpeningDream')
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
for person,label,style,count in [('Jay','Jay | before Reflux','CavernWind',10150),('Lhaeira','Surface vision | Lhaeira','ForestWind',21840)]:
    character=actors[label].skeletal_mesh_component
    component=actors[person+' | cinematic strand groom'].get_component_by_class(u.GroomComponent)
    assert component.get_attach_parent()==character
    groom=component.get_editor_property('groom_asset');binding=component.get_editor_property('binding_asset')
    assert groom.get_name()=='GR_'+person+'_'+style
    assert binding.get_editor_property('target_skeletal_mesh')==character.skeletal_mesh_asset
    assert binding.get_editor_property('groom')==groom
    assert component.get_material(0).get_name()=='M_'+person+'_Fibers'
    info=groom.get_editor_property('hair_groups_info')[0]; phys=groom.get_editor_property('hair_groups_physics')[0]
    assert info.get_editor_property('num_curves')==count
    assert phys.get_editor_property('solver_settings').get_editor_property('enable_simulation')
    print('GROOM VERIFIED',person,info.export_text(),phys.get_editor_property('external_forces').export_text(),component.get_attach_parent().get_name())
