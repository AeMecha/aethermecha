"""Author the three production benchmark assemblies in an independent Refined B map."""
from pathlib import Path
import sys
import unreal as u
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
import build_looks as b
import materials
from review_views import BASE, FOLDER, fix, make

LABELS={'West lung / atmospheric separator':'SM_DraftSeparator',
        'Condenser 04 / old shell and roof leases':'SM_UpperCondenser',
        'Passenger car / lower line':'SM_NightCar',
        **{'Night local / coach '+str(i):'SM_NightCar' for i in (1,2)},
        **{'Night local / fitted metalwork '+str(i):'SM_NightCarMetalwork' for i in range(3)}}
FINISHES={
 'SM_DraftSeparator':{'Shell':'TankPlate','Panel':'DarkPlate','Edge':'BrushedMetal','Paint':'AgedPaint','Dark':'Gasket','Oxide':'Oxidized','Concrete':'Concrete','JointSteel':'Oxidized','BoltSteel':'BrushedMetal','AccessLid':'AgedPaint'},
 'SM_UpperCondenser':{'Roof':'OldRoof','Paint':'AgedPaint','Oxide':'Oxidized','Shell':'TankPlate','Concrete':'Concrete','Ceramic':'Ceramic','GalleryGlass':'Clerestory','Panel':'AgedPaint','Edge':'BrushedMetal','Dark':'Gasket','BoltSteel':'BrushedMetal','Sill':'Flashing','Sleeve':'Flashing','JointSteel':'Oxidized','WindowReveal':'RailSteel'},
 'SM_NightCar':{'RailSkirt':'RunningGear','TreadSteel':'RunningGear','RailRoof':'RoofCrown','CabLining':'Gasket','RailEnamel':'RailPaint','TrainNickel':'RailSteel','Iron':'RailSteel','RailOxide':'Oxidized','Window':'Laminate','SealTrim':'RailSteel','Chassis':'RunningGear','Brass':'Oxidized','CarGlass':'Laminate'},
 'SM_NightCarMetalwork':{'Edge':'RailSteel','Carbon':'Gasket','Graphite':'RailPaint','Oxide':'Oxidized','DripRail':'RailSteel','SealTrim':'RailSteel','CrownSheet':'RoofCrown','Chassis':'RunningGear'}
}


def import_assembly(name):
    task=u.AssetImportTask();task.filename=str(HERE/'Source'/(name+'_Benchmark.fbx'))
    task.destination_path=FOLDER+'/Meshes';task.destination_name=name+'_Benchmark';task.automated=True;task.replace_existing=True;task.save=True
    opt=u.FbxImportUI()
    for key,val in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(key,val)
    d=opt.static_mesh_import_data;d.combine_meshes=True;d.auto_generate_collision=False;d.set_editor_property('generate_lightmap_u_vs',False)
    d.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    task.options=opt;b.TOOLS.import_asset_tasks([task])
    sm=b.E.load_asset(task.destination_path+'/'+task.destination_name)
    assert sm and sm.get_num_triangles(0)>1000
    return sm


def build():
    assert b.LEVEL.load_level(BASE+'/L_Refined')
    # Capture actual Refined B component-level overrides before swapping the meshes.
    originals={}
    for a in b.ACTORS.get_all_level_actors():
        name=a.get_actor_label()
        if name in LABELS:
            c=a.static_mesh_component
            originals[name]=dict(zip(map(str,c.get_material_slot_names()),c.get_materials()))
    path=FOLDER+'/L_SurfaceBenchmark'
    if not b.E.does_asset_exist(path):assert u.EditorLoadingAndSavingUtils.save_map(b.EDITOR.get_editor_world(),path)
    assert b.LEVEL.load_level(path)
    world=b.EDITOR.get_editor_world()
    assert world.get_path_name().split('.')[0]==path
    mats=materials.build()
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    models={name:import_assembly(name) for name in FINISHES}
    actors=b.ACTORS.get_all_level_actors()
    for a in actors:
        label=a.get_actor_label()
        if label not in LABELS:continue
        name=LABELS[label];sm=models[name]
        c=a.static_mesh_component;c.set_static_mesh(sm)
        for i,k in enumerate(c.get_material_slot_names()):
            slot=str(k);key=FINISHES[name].get(slot,slot)
            mat=mats.get(key) or originals[label].get(slot)
            assert mat,(label,slot,key)
            c.set_material(i,mat)
        # Make the resulting mesh usable from the browser as well as its dressed actor.
        slots=list(sm.static_materials)
        for i,s in enumerate(slots):s.material_interface=c.get_material(i)
        sm.static_materials=slots;b.save(sm)
    for a in actors:
        if a.get_actor_label() in ('Extractor / 1','Extractor / 2'):
            c=a.static_mesh_component
            for i,slot in enumerate(c.get_material_slot_names()):
                c.set_material(i,mats['Oxidized' if str(slot)=='Oxide' else 'BrushedMetal'])
    seq=b.dup(BASE+'/LS_Refined',FOLDER+'/LS_SurfaceBenchmark')
    for a in actors:
        if isinstance(a,u.LevelSequenceActor):a.set_sequence(seq)
    fix(seq);b.save(seq)
    assert b.LEVEL.save_current_level()
    make(FOLDER,'L_SurfaceBenchmark','LS_SurfaceBenchmark','After')
    print('BENCHMARK_READY',len(originals),[(n,o.get_num_triangles(0)) for n,o in models.items()])


if __name__=='__main__':build()
