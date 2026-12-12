from pathlib import Path
import sys,json,gzip,struct,os,unreal as u
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p/'Authoring'))
from assets import B,dream,tools,E,M,load,save,new
nm='/Game/AetherMecha/Characters/Neoma';mesh=load(nm+'/SK_Neoma')
for name,tint,rough in [('Linen',(.029,.034,.043),.70),('Crochet',(.051,.057,.066),.62),('Ivory',(.064,.068,.071),.59),('Face',(.68,.64,.60),.71),('Body',(.68,.64,.60),.72)]:
    original=load(nm+'/Materials/MI_NM_'+name);path=B+'/MI_Transit_'+name
    mi=load(path) if E.does_asset_exist(path) else E.duplicate_asset(original.get_path_name(),path)
    M.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(*tint,1))
    M.set_material_instance_scalar_parameter_value(mi,'Roughness',rough);M.update_material_instance(mi);save(mi)
factory=u.AnimSequenceFactory();factory.target_skeleton=mesh.skeleton
take=new('A_Neoma_Local',u.AnimSequence,factory);c=take.controller;c.open_bracket('The lower line shifts underfoot',False)
c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(720),False)
with gzip.open(p/'Source/Neoma_Transit.motion.gz','rb') as fd:
    h=json.loads(fd.read(struct.unpack('<I',fd.read(4))[0]))
    for n in h['bones']:
        rows=list(struct.iter_unpack('<7f',fd.read(28*h['frames'])));c.add_bone_curve(n,False)
        assert c.set_bone_track_keys(n,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(1,1,1)]*len(rows),False)
name=next(str(n) for n in mesh.get_all_morph_target_names() if str(n).endswith('Fcl_EYE_Close'))
ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
if not u.AnimationLibrary.does_curve_exist(take,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in h['blink']],False)
c.close_bracket(False);save(take)
conv=u.GroomConversionSettings();conv.set_editor_property('rotation',u.Vector());conv.set_editor_property('scale',u.Vector(1,1,1))
def hair(name,opt):
    t=u.AssetImportTask();t.filename=str(p/'Source'/(name+'.abc'));t.destination_path=B;t.destination_name=name;t.automated=t.save=t.replace_existing=True;t.factory=u.HairStrandsFactory();t.options=opt;tools.import_asset_tasks([t]);print('HAIR',t.imported_object_paths)
if os.getenv('NIGHT_REBUILD_GROOM') or not E.does_asset_exist(B+'/GR_Neoma_Transit'):
    o=u.GroomImportOptions();o.set_editor_property('conversion_settings',conv);hair('GR_Neoma_Transit',o)
g=load(B+'/GR_Neoma_Transit');path=B+'/M_Transit_Flax'
mat=load(path) if E.does_asset_exist(path) else E.duplicate_asset(dream+'/Grooms/M_Jay_Fibers',path)
lerp=M.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
colors=[n for n in M.get_inputs_for_material_expression(mat,lerp) if isinstance(n,u.MaterialExpressionConstant3Vector)]
for n,tint in zip(sorted(colors,key=lambda n:n.constant.r),[(.082,.047,.022),(.42,.265,.115)]):n.constant=u.LinearColor(*tint,1)
M.get_material_property_input_node(mat,u.MaterialProperty.MP_ROUGHNESS).r=.40;M.get_material_property_input_node(mat,u.MaterialProperty.MP_SPECULAR).r=.31
M.recompile_material(mat);save(mat)
slots=g.get_editor_property('hair_groups_materials');slot=slots[0] if slots else u.HairGroupsMaterial();slot.set_editor_property('material',mat);g.set_editor_property('hair_groups_materials',[slot]);save(g)
if not E.does_asset_exist(B+'/Neoma_RailBreeze_strands_cache'):
    o=u.GroomCacheImportOptions();s=o.get_editor_property('import_settings')
    for k,v in dict(groom_asset=u.SoftObjectPath(g.get_path_name()),import_groom_cache=True,import_groom_asset=False,import_type=u.GroomCacheImportType.STRANDS,override_conversion_settings=True,conversion_settings=conv).items():s.set_editor_property(k,v)
    o.set_editor_property('import_settings',s);hair('Neoma_RailBreeze',o)
load(B+'/Neoma_RailBreeze_strands_cache')
print('TRANSIT PASSENGER READY',g.get_editor_property('hair_groups_info')[0].export_text())

