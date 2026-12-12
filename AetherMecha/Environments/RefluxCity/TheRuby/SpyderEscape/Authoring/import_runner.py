from pathlib import Path
import json,gzip,unreal as u
S=Path(__file__).resolve().parents[1]/'Source';C='/Game/AetherMecha/Cinematics/RefluxCity';B=C+'/SpyderEscape'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();M=u.MaterialEditingLibrary;P=u.MaterialProperty
def load(path):
 a=E.load_asset(path);assert a,path;return a
def make(n,d,k,fac):
 path=B+'/'+d+'/'+n
 return load(path) if E.does_asset_exist(path) else T.create_asset(n,B+'/'+d,k,fac)
def imp(path,n,d,opt=None):
 t=u.AssetImportTask();t.filename=str(path);t.destination_name=n;t.destination_path=B+'/'+d;t.replace_existing=t.automated=t.save=True
 if opt:t.options=opt
 T.import_asset_tasks([t]);return load(B+'/'+d+'/'+n)
for d in ('Set','Edit','Performance','Audio'):E.make_directory(B+'/'+d)
pal={'Coal':(.048,.054,.060),'Iron':(.14,.17,.18),'Alloy':(.35,.38,.36),'Oxide':(.33,.052,.026),'Leather':(.063,.039,.023),'Seal':(.019,.018,.023),'Amber':(1,.28,.036),'Ivory':(.63,.58,.43),'Glass':(.016,.12,.14),'Phosphor':(.04,.72,.61),'Lamp':(1,.69,.33)}
mills={}
for k,color in pal.items():
 m=mills[k]=make('M_Runner_'+k,'Set',u.Material,u.MaterialFactoryNew());M.delete_all_material_expressions(m)
 def node(cl,**kw):
    a=M.create_material_expression(m,cl)
    for k,v in kw.items():a.set_editor_property(k,v)
    return a
 def out(n,prop):assert M.connect_material_property(n,'',prop)
 def col(c):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*c,1))
 def num(n):return node(u.MaterialExpressionConstant,r=n)
 if k in ['Amber','Lamp','Phosphor']:
    out(col(color),P.MP_BASE_COLOR);out(col([v*(5 if k=='Lamp' else 2.6) for v in color]),P.MP_EMISSIVE_COLOR)
 else:
    tex=node(u.MaterialExpressionTextureSample,texture=load('/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_IronColor'))
    lerp=node(u.MaterialExpressionLinearInterpolate,const_alpha=.44);M.connect_material_expressions(col((.67,.67,.67)),'',lerp,'A');M.connect_material_expressions(tex,'RGB',lerp,'B')
    mul=node(u.MaterialExpressionMultiply);M.connect_material_expressions(lerp,'',mul,'A');M.connect_material_expressions(col(color),'',mul,'B');out(mul,P.MP_BASE_COLOR)
 out(num(.46 if k in ('Leather','Seal','Oxide') else .28),P.MP_ROUGHNESS);out(num(.05 if k in ('Leather','Seal','Amber','Lamp') else .62),P.MP_METALLIC)
 M.recompile_material(m);assert E.save_loaded_asset(m,False)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from pump_cabin_stage import glass
mills['Canopy']=glass()
op=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_materials=False,import_textures=False).items():op.set_editor_property(k,v)
op.static_mesh_import_data.set_editor_property('combine_meshes',True);op.static_mesh_import_data.set_editor_property('auto_generate_collision',False)
for f in S.glob('SM_Runner_*.fbx'):
 a=imp(f,f.stem,'Set',op)
 for j,sl in enumerate(a.static_materials):
    k=str(sl.material_slot_name);mat=load(C+'/SpyderTunnel/Set/M_Sump_'+k) if f.stem.endswith(('Gallery','Bore')) else mills[k];a.set_material(j,mat)
 assert E.save_loaded_asset(a,False)
for k in ['Runner_Music','Runner_Footfalls','Runner_Horde']:
 a=imp(S/(k+'.wav'),'SW_'+k,'Audio');a.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);a.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);E.save_loaded_asset(a,False)
sk=load('/Game/AetherMecha/Characters/Spyder/SK_Spyder');fac=u.AnimSequenceFactory();fac.target_skeleton=sk.skeleton
a=make('A_Spyder_Saddle','Performance',u.AnimSequence,fac);c=a.controller;d=json.load(gzip.open(S/'Saddle.json.gz','rt'))
c.open_bracket('Pump runner saddle',False);c.remove_all_bone_tracks(False)
c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(d['N']-1),False)
for n,r in d['tracks'].items():
 c.add_bone_curve(n,False);assert c.set_bone_track_keys(n,[u.Vector(*v[:3]) for v in r],[u.Quat(*v[3:7]) for v in r],[u.Vector(*v[7:]) for v in r],False),n
n=next(n for n in sk.get_all_morph_target_names() if str(n).endswith('Fcl_EYE_Close'));i=u.AnimationCurveIdentifier();i.set_curve_identifier(n,u.RawCurveTrackTypes.RCT_FLOAT)
if not u.AnimationLibrary.does_curve_exist(a,n,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(i,4,False)
c.set_curve_keys(i,[u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in enumerate(d['blink'])],False)
c.close_bracket(False);assert E.save_loaded_asset(a,False)
print('EX47 SUCCESS')
