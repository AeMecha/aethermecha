"""Import the standalone doubles and put the new arm performances on copies of the original takes."""
from pathlib import Path
import gzip,json,os,sys,unreal as u
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from relief_contact_precision import apply as keep_hand_keys
exec((here/'relief_overrun_import.py').read_text().split('tex=imp(')[0])
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
if not os.getenv('LOCK_TAKES_ONLY'):
 for who in ('Wren','Sera'):
  prev=asset('SK_Refuge_'+who)
  mat=make(who+'_HandSkin')
  sample=node(u.MaterialExpressionTextureSample,texture=asset('T_'+who+'_09'))
  out(custom('return C.rgb * float3(.82,.87,.91);',{'C':sample}),'BASE_COLOR')
  out(scalar(.59),'ROUGHNESS');out(scalar(.28),'SPECULAR')
  M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);save(mat)
  op=u.FbxImportUI();op.automated_import_should_detect_type=False;op.mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH;op.import_as_skeletal=True;op.import_materials=False;op.import_textures=False;op.import_animations=False;op.create_physics_asset=False;op.skeleton=prev.skeleton
  sd=op.skeletal_mesh_import_data;sd.set_editor_property('import_morph_targets',True);sd.set_editor_property('vertex_color_import_option',u.VertexColorImportOption.REPLACE);sd.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
  ob=imp('SK_LockNine_'+who,'.fbx',op);assert ob.skeleton==prev.skeleton
  original={str(s.material_slot_name):s.material_interface for s in prev.materials}
  original[who+'_22']=mat
  for i in (23,24):
   mat=make(who+('_LockCuff' if i==24 else '_LockTwill'))
   mat.set_editor_property('two_sided',True)
   uv=node(u.MaterialExpressionTextureCoordinate,u_tiling=4.,v_tiling=5.)
   n=node(u.MaterialExpressionTextureSample,texture=asset('T_WatchHD_WeaveN'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL)
   M.connect_material_expressions(uv,'',n,'Coordinates')
   rgb=(.020,.019,.024) if who=='Sera' else (.115,.014,.025)
   if i==24:rgb=tuple(v*.59 for v in rgb)
   out(custom('return C*(.92+.08*N.g);',{'C':color(rgb),'N':n}),'BASE_COLOR')
   out(custom('return normalize(float3(N.xy*.23,N.z));',{'N':n}),'NORMAL')
   out(custom('return .71+.07*abs(N.x);',{'N':n},1),'ROUGHNESS');out(scalar(.24),'SPECULAR')
   M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH);M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_MORPH_TARGETS);save(mat)
   original[who+f'_{i:02}']=mat
  slots=ob.materials
  for j,s in enumerate(slots):
   key=str(s.material_slot_name);s.material_interface=original[key];slots[j]=s
  ob.materials=slots;assert E.save_loaded_asset(ob,False)
for name,src in [('SoloOpeningListener','A_VR_Resident7'),('SoloFarewell','A_Resident_ShutterHands'),('SoloSleeveContact','A_Refuge_Aftershock'),('SoloThreshold8','A_Threshold8'),('SoloThreshold9','A_Threshold9')]:
 target=dst+'/A_'+name
 an=E.load_asset(target) if E.does_asset_exist(target) else E.duplicate_asset(dst+'/'+src,target)
 c=an.controller;c.open_bracket('Standalone hand performance',False)
 with gzip.open(D/(name+'.json.gz'),'rt') as fp:rows=json.load(fp)
 for bone,vals in rows.items():
  if not ((name.startswith('SoloThreshold') or name=='SoloSleeveContact') and bone.endswith('_Shoulder')) and not (bone.startswith(('J_Bip_L_','J_Bip_R_')) and bone.rsplit('_',1)[-1].startswith(('UpperArm','LowerArm','Hand','Thumb','Index','Middle','Ring','Little'))):continue
  if name.startswith('SoloThreshold') and len(vals)>1:vals=vals[:1]*12+vals
  args=(bone,[u.Vector(*r[:3]) for r in vals],[u.Quat(*r[3:7]) for r in vals],[u.Vector(*r[7:]) for r in vals],False)
  try:ok=c.set_bone_track_keys(*args)
  except RuntimeError:ok=False
  if not ok:c.add_bone_curve(bone,False);assert c.set_bone_track_keys(*args),bone
 if name=='SoloOpeningListener':
  # Open just ahead of the leading edge of the cry, ease through its second
  # stress, then close on the breath before the edit leaves her.
  mesh=asset('SK_Evac_Sample4');names=list(map(str,mesh.get_all_morph_target_names()))
  curves={'MTH_A':[(0,.035),(11,.04),(15,.16),(20,.48),(25,.76),(29,.59),(34,.66),(39,.41),(47,.13),(56,.04),(70,.04)],
          'BRW_Sorrow':[(0,.16),(12,.20),(22,.53),(36,.65),(56,.26),(70,.22)]}
  for suffix,keys in curves.items():
   morph=next(n for n in names if n.endswith(suffix));prop=u.AnimationCurveIdentifier();prop.set_curve_identifier(morph,u.RawCurveTrackTypes.RCT_FLOAT)
   if not u.AnimationLibrary.does_curve_exist(an,morph,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(prop,4,False)
   # Retain the rest of the established crowd acting on this long source.
   if u.AnimationLibrary.does_curve_exist(an,morph,u.RawCurveTrackTypes.RCT_FLOAT):
    times,values=u.AnimationLibrary.get_float_keys(an,morph)
    keys.extend((t*24,v) for t,v in zip(times,values) if t*24>70.01)
   assert c.set_curve_keys(prop,[u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in keys],False)
 c.close_bracket(False)
 keep_hand_keys(an,dst)
 assert E.save_loaded_asset(an,False)
print('EX47 SUCCESS')

