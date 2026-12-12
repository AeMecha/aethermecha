"""Import the exchange, gray service armor and original resident performances."""
import unreal as u,sys,json,gzip
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here))
from relief_cues import CIV
D=here.parent/'Source/Relief';B='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape';dst=B+'/Relief';OC='/Game/AetherMecha/Environments/RefluxCity/OpeningDream';sump='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/M_Sump_'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary;P=u.MaterialProperty
def load(p):
 ob=E.load_asset(p);assert ob,p;return ob
def make(n,cl,f):return load(dst+'/'+n) if E.does_asset_exist(dst+'/'+n) else T.create_asset(n,dst,cl,f)
def imp(f,n,options=None):
 task=u.AssetImportTask();task.filename=str(f);task.destination_path=dst;task.destination_name=n;task.replace_existing=task.automated=task.save=True
 if options:task.options=options
 T.import_asset_tasks([task]);return load(dst+'/'+n)
E.make_directory(dst);gen={}
for n,color,glow in [('Gunmetal',(.26,.29,.32),0),('WatchRed',(1,.009,.004),2.35),('Laser',(.27,.84,1),12),('Flare',(1,.45,.088),18),('Warm',(1,.51,.19),2.8),('Blue',(.065,.49,.62),2.4),('UnitStripe',(.60,.35,.052),0)]:
 mat=make('M_Line_'+n,u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(mat)
 def node(cl,**props):
  ob=M.create_material_expression(mat,cl)
  for key,val in props.items():ob.set_editor_property(key,val)
  return ob
 def con(ob,prop):assert M.connect_material_property(ob,'',prop)
 def col(v):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*v,1))
 if n=='Gunmetal':
  tex=node(u.MaterialExpressionTextureSample,texture=load(OC+'/EX47E_Industrial/Materials/T_EX47E_Wear'))
  lerp=node(u.MaterialExpressionLinearInterpolate);M.connect_material_expressions(col((.022,.026,.033)),'',lerp,'A');M.connect_material_expressions(col((.115,.124,.136)),'',lerp,'B');M.connect_material_expressions(tex,'R',lerp,'Alpha');con(lerp,P.MP_BASE_COLOR)
  normal=node(u.MaterialExpressionTextureSample,texture=load(OC+'/EX47E_Industrial/Materials/T_EX47E_SurfaceNormal'),sampler_type=u.MaterialSamplerType.SAMPLERTYPE_NORMAL);con(normal,P.MP_NORMAL)
 else:con(col(color),P.MP_BASE_COLOR)
 con(node(u.MaterialExpressionConstant,r=.58 if n=='Gunmetal' else .22),P.MP_METALLIC);con(node(u.MaterialExpressionConstant,r=.39 if not glow else .28),P.MP_ROUGHNESS)
 if glow:con(col([v*glow for v in color]),P.MP_EMISSIVE_COLOR)
 M.recompile_material(mat);E.save_loaded_asset(mat,False);gen[n]=mat
old={}
for d in ['EX47E_DeckFit','EX47E_NightCab','EX47E_ShoulderMounts','EX47E_TiltServos','EX47E_Survey','EX47E_Industrial','EX47E_Cockpit','EX47E']:
 for folder in ['Materials']:
  for path in E.list_assets(OC+'/'+d+'/'+folder,recursive=False):
   name=str(path).split('.')[-1]
   if name.startswith(('M_EX47E_','MI_EX47E_')):old.setdefault(name.split('EX47E_')[-1],str(path))
def surface(k,watch=False):
 k=k.split('.')[0]
 if watch and k in ('CabGuide','CabGuideDim','Amber','LampGlass','Coolant','OH_AmberLens','SurveyBeacon'):return gen['WatchRed']
 if k=='Laser':return gen[k]
 if k=='UnitStripe':return gen[k]
 if k in ['Porcelain','Enamel','ExtractorEnamel']:return gen['Gunmetal']
 if k in ['Flood']:return load(B+'/Set/M_Pursuit_Flood')
 if k in ['Concrete','Paving','Ballast','Coal','Cable','Oxide','Iron']:return load(sump+k)
 if k=='RedGlass':return load(B+'/Set/M_Pursuit_RedGlass')
 if k=='Lamp':return gen['Warm']
 if k in ['CautionYellow','CautionBlack'] and k not in old:return gen['UnitStripe'] if k=='CautionYellow' else load(B+'/Set/M_Runner_Seal')
 aliases={'CabAbsorber':'AcousticLiner','CabLining':'AcousticLiner','CabGuideDim':'CabGuideDim','SurveyBeacon':'Amber','RailSkirt':'Steel','TrainNickel':'Steel','JayRef_Skin':'HiddenInsideHelmet','JayRef_FlightTwill':'FlightTwill','JayRef_FlightKnit':'FlightKnit','JayRef_FlightBinding':'FlightBinding','JayRef_FlightHardware':'FlightHardware'}
 k=aliases.get(k,k)
 return load(old[k]) if k in old else load(B+'/Set/M_Runner_'+('Leather' if k.startswith('JayRef') else 'Iron'))
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
op=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_materials=False,import_textures=False).items():op.set_editor_property(k,v)
sd=op.static_mesh_import_data;sd.set_editor_property('combine_meshes',True);sd.set_editor_property('auto_generate_collision',False);sd.generate_lightmap_u_vs=False;sd.set_editor_property('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
for nm in ('WatchHull','PlasmaForearm','RotaryForearm','EX47Hull','EX47Legs','Helmet','Carrier','Cradle','Rotor','Cutter','Carbine','Rotary','Exchange','Spill','Shutter'):
 n='SM_Line_'+nm
 file=Path('/mnt/MECHA/UnrealProjects/AetherMecha/Content')/(dst[6:]+'/'+n+'.uasset')
 if file.exists() and file.stat().st_mtime>(D/(n+'.fbx')).stat().st_mtime:continue
 a=imp(D/(n+'.fbx'),n,op)
 for j,sl in enumerate(a.static_materials):a.set_material(j,surface(str(sl.material_slot_name),nm in ('WatchHull','PlasmaForearm','RotaryForearm')))
 E.save_loaded_asset(a,False);print('MESH',n,a.get_bounds().origin,a.get_bounds().box_extent,flush=True)
for i,(who,*_) in enumerate(CIV):
 d=json.load(gzip.open(D/('Shift%02d.json.gz'%i),'rt'));sk=load('/Game/AetherMecha/Characters/TheRuby/AnimeCast/'+('Miners/SK_Ruby_Miner_' if who in ['Harlan','Ivo'] else 'SK_Ruby_')+who).skeleton
 for loop in [False,True]:
  fac=u.AnimSequenceFactory();fac.target_skeleton=sk;n='A_Exchange_%02d_'%i+('Run' if loop else 'Alarm');an=make(n,u.AnimSequence,fac);c=an.controller;lo=d['cut'] if loop else 0;hi=d['total'] if loop else d['cut']+1
  c.open_bracket('Fit resident motion',False);c.remove_all_bone_tracks(False);c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(hi-lo-1),False)
  for bone,rows in d['tracks'].items():
   r=rows[lo:hi];c.add_bone_curve(bone,False);assert c.set_bone_track_keys(bone,[u.Vector(*v[:3]) for v in r],[u.Quat(*v[3:7]) for v in r],[u.Vector(*v[7:]) for v in r],False),bone
  c.close_bracket(False);E.save_loaded_asset(an,False)
for n in ['Score','Pack','Exchange']:
 a=imp(D/(n+'.wav'),'SW_Line_'+n);a.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);a.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);E.save_loaded_asset(a,False)
print('EX47 SUCCESS')

