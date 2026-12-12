from build_assets import B,E,imp,u,plain,prop,scalar,constant,done,load

def install(actors,subsystem,z):
    mesh=imp('SM_GladeDryLeaves','.fbx')
    label='Pressed leaves | dancer clearing'
    actor=actors.get(label) or subsystem.spawn_actor_from_object(mesh,u.Vector(0,0,z))
    actor.set_actor_label(label);actor.set_folder_path('Forest/Ground')
    comp=actor.static_mesh_component
    for index,slot in enumerate(mesh.static_materials):
        name=str(slot.material_slot_name)
        color={'Peat':(.022,.014,.012),'Beech':(.042,.021,.013),'Russet':(.054,.027,.017)}[name]
        path=B+'/Scenery/M_Fallen'+name
        if not E.does_asset_exist(path):
            material=plain('M_Fallen'+name)
            prop(material,constant(material,color),'BASE_COLOR')
            prop(material,scalar(material,.86),'ROUGHNESS')
            done(material)
        comp.set_material(index,load(path))
    comp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
