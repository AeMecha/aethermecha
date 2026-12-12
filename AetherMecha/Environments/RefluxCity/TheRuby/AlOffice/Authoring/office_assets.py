"""Import the office set and native performances into a dedicated cinematic package."""
from pathlib import Path
import json,gzip,unreal as u
S=Path(__file__).resolve().parents[1]/'Source';B='/Game/AetherMecha/Cinematics/RefluxCity/AlOffice'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.MaterialEditingLibrary
def load(path):
 a=E.load_asset(path);assert a,path;return a
def make(n,d,c,f):
 path=B+'/'+d+'/'+n
 return load(path) if E.does_asset_exist(path) else T.create_asset(n,B+'/'+d,c,f())
def save(a):assert E.save_loaded_asset(a,False)
def imp(p,n,d,opts=None):
 task=u.AssetImportTask();task.filename=str(p);task.destination_name=n;task.destination_path=B+'/'+d;task.automated=task.save=task.replace_existing=True
 if opts:task.options=opts
 T.import_asset_tasks([task]);return load(B+'/'+d+'/'+n)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
P=u.MaterialProperty;M={}
Q='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Materials/MI_Q_'
unit='/Game/AetherMecha/Materials/TheRuby/Unit04/MI_Unit04_'
for k,path in {'Iron':Q+'Iron','Wood':Q+'Wood','Pad':Q+'Twill','Binding':unit+'Rubber','BlackSteel':unit+'BlackMetal','Rubber':unit+'Rubber','Enamel':Q+'MachineLacquer','Grey':Q+'GreyEnamel','Steel':unit+'Steel','Tape':Q+'Tape','Key':unit+'Paint','Wire':Q+'Oxide'}.items():M[k]=load(path)
def graph(name):
 mat=make('M_Office_'+name,'Props/Materials',u.Material,u.MaterialFactoryNew);L.delete_all_material_expressions(mat);return mat
def exp(m,c,**props):
 o=L.create_material_expression(m,c)
 for k,v in props.items():o.set_editor_property(k,v)
 return o
def connect(o,port,d,target):assert L.connect_material_expressions(o,port,d,target)
def output(o,port,m,prop):assert L.connect_material_property(o,port,prop)
def custom(m,code,args,kind):
 inputs=[]
 for key in args:
  val=u.CustomInput();val.set_editor_property('input_name',key);inputs.append(val)
 n=exp(m,u.MaterialExpressionCustom,code=code,inputs=inputs,output_type=kind)
 for name,(node,pin) in args.items():connect(node,pin,n,name)
 return n
for k,rgb in {'Ivory':(.54,.50,.40),'Manila':(.39,.31,.18),'Board':(.023,.11,.07),'IC':(.017,.022,.022),'Solder':(.28,.30,.29),'Copper':(.35,.17,.044),'Mat':(.033,.085,.074),'RedGrip':(.22,.056,.042),'Pig':(.62,.29,.28),'PinkNose':(.64,.20,.19),'Hoof':(.14,.061,.058),'Marker':(.68,.91,.038),'CupWhite':(.76,.71,.60),'Lid':(.81,.78,.70),'Paper':(.48,.41,.27),'Kraft':(.33,.214,.105),'Tofu':(.69,.47,.22),'Crust':(.35,.15,.057),'Ochre':(.47,.22,.064),'Lamp':(3.4,1.69,.52),'Green':(.13,1.15,.74)}.items():
 m=graph(k);col=exp(m,u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*rgb,1))
 if k in ('Lamp','Green'):output(col,'',m,P.MP_EMISSIVE_COLOR)
 else:
  pos=exp(m,u.MaterialExpressionWorldPosition);grain=custom(m,'float h=frac(sin(dot(floor(X*3.),float3(12.9898,78.233,37.719)))*43758.5453); return C*(.94+.09*h);',{'C':(col,''),'X':(pos,'')},u.CustomMaterialOutputType.CMOT_FLOAT3);output(grain,'',m,P.MP_BASE_COLOR)
 output(exp(m,u.MaterialExpressionConstant,r=.52 if k=='Lid' else .81),'',m,P.MP_ROUGHNESS);L.recompile_material(m);save(m);M[k]=m
for k in ('Workslip','Parcel','TofuLabel','FolioEdges','CircuitNote','ShiftNote','StoresNote','Bus','Plant'):
 tex=imp(S/('T_'+k+'.png'),'T_Office_'+k,'Props/Textures');tex.set_editor_property('never_stream',True);save(tex)
 m=graph(k);m.set_editor_property('two_sided',True);s=exp(m,u.MaterialExpressionTextureSample,texture=tex)
 if k in ('Bus','Plant'):
  m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
  uv=exp(m,u.MaterialExpressionTextureCoordinate);clk=exp(m,u.MaterialExpressionTime)
  addr=custom(m,'float f=fmod(floor(T*1.2+'+('0.' if k=='Bus' else '2.')+'),4.);return (clamp(U,.002,.998)+float2(fmod(f,2.),floor(f/2.)))*.5;',{'U':(uv,''),'T':(clk,'')},u.CustomMaterialOutputType.CMOT_FLOAT2);connect(addr,'',s,'UVs')
  light=custom(m,'return C*(5.6+.19*cos(U.y*690.));',{'C':(s,'RGB'),'U':(uv,'')},u.CustomMaterialOutputType.CMOT_FLOAT3);output(light,'',m,P.MP_EMISSIVE_COLOR)
 else:output(s,'RGB',m,P.MP_BASE_COLOR)
 L.recompile_material(m);save(m);M[k]=m
ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_mesh=True,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
for file in sorted(S.glob('SM_Al_*.fbx')):
 obj=imp(file,file.stem,'Props',ui)
 for i,slot in enumerate(obj.static_materials):obj.set_material(i,M[str(slot.material_slot_name)])
 save(obj)
for n in ('Al','Yeah','Check','ThroughDoor'):
 obj=imp(S/(n+'.wav'),'SW_'+n,'Audio')
 obj.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE)
 obj.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);save(obj);print('SOUND_IMPORTED',n,obj.duration)
atten=make('ATT_OfficeVoices','Audio',u.SoundAttenuation,u.SoundAttenuationFactory)
settings=atten.attenuation
settings.set_editor_property('spatialize',True);settings.set_editor_property('attenuate',True)
settings.set_editor_property('attenuation_shape_extents',u.Vector(410,0,0));settings.set_editor_property('falloff_distance',650)
atten.attenuation=settings;save(atten)
sk=load('/Game/AetherMecha/Characters/Al/SK_Al');d=json.load(gzip.open(S/'Seated.json.gz','rt'))
fac=u.AnimSequenceFactory();fac.target_skeleton=sk.skeleton;path=B+'/Performance/A_Al_Office'
anim=load(path) if E.does_asset_exist(path) else T.create_asset('A_Al_Office',B+'/Performance',u.AnimSequence,fac)
c=anim.controller;c.open_bracket('Seat contact, coffee grip and recorded speech',False);c.remove_all_bone_tracks(False)
c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False);c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(d['N']-1),False)
for bone,rows in d['tracks'].items():
 c.add_bone_curve(bone,False);assert c.set_bone_track_keys(bone,[u.Vector(*r[:3]) for r in rows],[u.Quat(*r[3:7]) for r in rows],[u.Vector(*r[7:]) for r in rows],False)
for suffix,(times,values) in d['face'].items():
 name=next(n for n in sk.get_all_morph_target_names() if str(n).endswith(suffix));ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
 if not u.AnimationLibrary.does_curve_exist(anim,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
 c.set_curve_keys(ident,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in zip(times,values)],False)
c.close_bracket(False);save(anim);print('OFFICE_ASSETS_READY',sk.get_path_name(),len(d['tracks']))
