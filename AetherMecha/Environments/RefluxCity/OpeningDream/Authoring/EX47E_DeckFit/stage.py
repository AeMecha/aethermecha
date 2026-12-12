"""Fork the approved night cockpit, retaining its lights, masks and frame-accurate rig."""
from pathlib import Path
import sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'KilnFoundry'))
from scene import u,root,E,L,A,T,world,save,duplicate,fork_level,import_asset,cuttrack
old=root+'/EX47E_NightCab';dest=root+'/EX47E_DeckFit'
source=here.parents[1]/'Source/EX47E_DeckFit'
renders=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/EX47E_DeckFit')
def import_module(key,previous,skinned):
    folder='Crew' if skinned else 'Modules'
    ui=u.FbxImportUI()
    kind=u.FBXImportType.FBXIT_SKELETAL_MESH if skinned else u.FBXImportType.FBXIT_STATIC_MESH
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=kind,import_as_skeletal=skinned,import_mesh=True,import_materials=False,import_textures=False,import_animations=False,create_physics_asset=False).items():ui.set_editor_property(k,v)
    if skinned:
        ui.skeleton=previous.skeleton;imp=ui.skeletal_mesh_import_data
        imp.set_editor_property('import_morph_targets',False);imp.set_editor_property('threshold_position',.00001)
    else:
        imp=ui.static_mesh_import_data;imp.generate_lightmap_u_vs=False;imp.auto_generate_collision=False
    imp.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
    mesh=import_asset(source/(key+'.fbx'),dest+'/'+folder,ui)
    prop='materials' if skinned else 'static_materials'
    def slot(s):return str(s.get_editor_property('imported_material_slot_name'))
    by_name={slot(s):s.material_interface for s in previous.get_editor_property(prop)}
    slots=mesh.get_editor_property(prop)
    for i,s in enumerate(slots):s.material_interface=by_name[slot(s)];assert s.material_interface;slots[i]=s
    mesh.set_editor_property(prop,slots);save(mesh)
    return mesh
def build():
    seq,actors=fork_level(old+'/L_OpeningDream_EX47E_NightCab',old+'/LS_OpeningDream_EX47E_NightCab',dest+'/L_OpeningDream_EX47E_DeckFit',dest+'/LS_OpeningDream_EX47E_DeckFit')
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    cab=actors['Lantern loader | Carriage'].static_mesh_component
    override={str(n):cab.get_material(i) for i,n in enumerate(cab.get_material_slot_names()) if i<len(cab.get_editor_property('override_materials')) and cab.get_editor_property('override_materials')[i]}
    skeletal=actors['Lantern loader | Pilot'].skeletal_mesh_component
    shell=import_module('SM_EX47E_Carriage',u.load_asset(old+'/Modules/SM_EX47E_Carriage'),False)
    gear=import_module('SK_EX47E_FlightSuit',u.load_asset(old+'/Crew/SK_EX47E_FlightSuit'),True)
    cab.set_editor_property('override_materials',[]);cab.set_static_mesh(shell)
    for key,mat in override.items():cab.set_material(cab.get_material_index(key),mat)
    skeletal.set_skeletal_mesh_asset(gear);skeletal.set_editor_property('override_materials',[])
    assert skeletal.get_num_bones()==91
    actors['Opening Dream | master sequence'].set_sequence(seq);save(seq);assert L.save_current_level()
    assert len(cuttrack(seq).get_sections())==19 and all(seq.locate_bound_objects(b,world()) for b in seq.get_bindings())
    cfg=duplicate(old+'/MRQ_FinalBay',dest+'/MRQ_CabinFinish');o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting)
    o.output_directory=u.DirectoryPath(str(renders/'CabinFinish'));save(cfg)
    print('EX47 SUCCESS replacement deck seats and workwear',flush=True)
build()
