"""Create Spyder's chestnut groom and fit its Sequencer cache to his head socket."""
from pathlib import Path
import sys,unreal as u
home=Path(__file__).resolve().parents[1];src=home/'Source'
sys.path.insert(0,str(home.parent/'SensualPrime/Authoring'))
from handoff_cast import groom
from handoff_performance import import_hair
import handoff_performance as importer
B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Performance'
dream='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Grooms/CloudWind/'
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
def build():
    old=(importer.SOURCE,importer.DEST);importer.SOURCE,importer.DEST=src,B
    try:
        gr=import_hair('GR_Spyder_Surveyor')
        pkg=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_content_dir()))/B.removeprefix('/Game/')/'Spyder_SearchFollow_strands_cache.uasset'
        refresh=pkg.exists() and (src/'Spyder_SearchFollow.abc').stat().st_mtime>pkg.stat().st_mtime
        import_hair('Spyder_SearchFollow',gr,refresh=refresh)
    finally:importer.SOURCE,importer.DEST=old
    path=B+'/M_Spyder_Chestnut'
    m=E.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(dream+'M_CloudFeather',path)
    ramp=M.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
    pigments=sorted((n for n in M.get_inputs_for_material_expression(m,ramp) if isinstance(n,u.MaterialExpressionConstant3Vector)),key=lambda n:n.get_editor_property('material_expression_editor_y'))
    assert len(pigments)==2
    for n,col in zip(pigments,[(.024,.009,.005),(.145,.057,.020)]):n.constant=u.LinearColor(*col,1)
    M.get_material_property_input_node(m,u.MaterialProperty.MP_SPECULAR).r=.038
    M.recompile_material(m);assert E.save_loaded_asset(m,False)
    slots=list(gr.hair_groups_materials);sl=slots[0] if slots else u.HairGroupsMaterial();sl.set_editor_property('material',m);gr.set_editor_property('hair_groups_materials',[sl]);assert E.save_loaded_asset(gr,False)
def fit(actor,sequence,tag):
    sk=actor.skeletal_mesh_component;mask=E.load_asset(dream+'M_CloudCardMask')
    for suffix in ['Chestnut','CopperLocks','DeepLocks','Beard','Whisker']:
        index=sk.get_material_index('Spyder_'+suffix);assert index>=0;sk.set_material(index,mask)
    gc=groom(actor,sequence,'Spyder | hair and beard fibers',B+'/GR_Spyder_Surveyor',E.load_asset(B+'/M_Spyder_Chestnut'),E.load_asset(B+'/Spyder_SearchFollow_strands_cache'),u.Transform(),[(0,sequence.get_playback_end(),1.,0)])
    gc.get_owner().tags=[tag];gc.get_owner().set_folder_path('Underworks/Performance')

