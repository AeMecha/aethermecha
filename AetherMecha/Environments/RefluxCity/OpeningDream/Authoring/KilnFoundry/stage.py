import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scene import *
from finishes import finishes
def build():
    E.make_directory(dest+'/Materials');materials=finishes()
    prior=root+'/EX47E_TiltServos'
    seq,actors=fork_level(prior+'/L_OpeningDream_EX47E_TiltServos',prior+'/LS_OpeningDream_EX47E_TiltServos',dest+'/L_OpeningDream_KilnFoundry',dest+'/LS_OpeningDream_KilnFoundry')
    car=actors['Kiln Gate local']
    for label in ['Kiln Gate local','Kiln Gate local | left boarding leaves','Kiln Gate local | right boarding leaves','Kiln Gate local | vestibule casings']:
        c=actors[label].static_mesh_component
        for slot,key in [('TrainLivery','Carbon'),('TrainNickel','Edge' if 'leaves' in label else 'Graphite'),('RailRoof','Graphite')]:
            i=c.get_material_index(slot)
            if i>=0:c.set_material(i,materials[key])
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    opts=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opts.set_editor_property(k,v)
    imp=opts.static_mesh_import_data;imp.generate_lightmap_u_vs=False;imp.auto_generate_collision=False;imp.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    snap=u.AttachmentRule.SNAP_TO_TARGET
    for key,cm in [('Armour',0.),('WorksPlate',0.),('Instruments',1617.)]:
        mesh=import_asset(source/('SM_KG_'+key+'.fbx'),dest+'/Train',opts);slots=mesh.static_materials
        for i,s in enumerate(slots):
            s.material_interface=materials[str(s.get_editor_property('imported_material_slot_name'))];slots[i]=s
        mesh.static_materials=slots;save(mesh)
        label='Kiln Gate local | '+key.lower();a=actors.get(label) or A.spawn_actor_from_class(u.StaticMeshActor,car.get_actor_location())
        a.set_actor_label(label);a.set_folder_path('Transit/Foundry refit');c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_static_mesh(mesh);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        a.attach_to_component(car.root_component,'',snap,snap,snap,False);c.set_relative_location(u.Vector(cm,0.,0.),False,False)
    actors['Opening Dream | master sequence'].set_sequence(seq)
    veins(actors['Surface vision | Lhaeira'].skeletal_mesh_component);midnight(actors)
    save(seq);assert L.save_current_level()
    for name,lo,hi in [('Platform',1080,1284),('Approach',966,1080),('Descent',504,696),('Reveal',1440,1776)]:
        configure(name,root+'/PlatformDoors/MRQ_'+name,lo,hi)
    for name,lo,hi in [('CabProof',1262,1266),('PlateProof',1128,1132)]:
        configure(name,root+'/PlatformDoors/MRQ_Platform',lo,hi,(1680,704))
    assert len(cuttrack(seq).get_sections())==19
    print('EX47 SUCCESS 3-car refit, double driving desk, midnight performance')
build()
import gc
gc.collect()
