import unreal as u,json,gzip,math
from pathlib import Path
S=Path(__file__).resolve().parents[1]/'Source';B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
E=u.EditorAssetLibrary;T=u.AssetToolsHelpers.get_asset_tools();L=u.MaterialEditingLibrary
def load(p):
 a=E.load_asset(p);assert a,p;return a
def save(o):assert E.save_loaded_asset(o,False)
u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
ui=u.FbxImportUI()
for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_mesh=True,import_materials=False,import_textures=False).items():ui.set_editor_property(k,v)
t=u.AssetImportTask();t.filename=str(S/'SM_ClearingEmbers.fbx');t.destination_path=B+'/Booth';t.destination_name='SM_ClearingEmbers';t.automated=True;t.save=True;t.replace_existing=True;t.options=ui;T.import_asset_tasks([t]);me=load(B+'/Booth/SM_ClearingEmbers')
for i,slot in enumerate(me.static_materials):me.set_material(i,load(B+'/Booth/MI_Deck_'+('Amber' if str(slot.material_slot_name)=='Ember' else 'Inset')))
save(me)
for n in ['SensualPrime','HouseSound','RefluxAfterHours']:
 t=u.AssetImportTask();t.filename=str(S/'SignalWall'/(n+'.png'));t.destination_name='T_'+n;t.destination_path=B+'/SignalWall';t.automated=True;t.save=True;t.replace_existing=True;T.import_asset_tasks([t])
art=[load(B+'/SignalWall/T_'+n) for n in ('SensualPrime','HouseSound','RefluxAfterHours')]
base_panel=load('/Game/AetherMecha/Materials/TheRuby/NightShift/MI_Ruby_SignalWall_A').get_base_material()
panel_path=B+'/SignalWall/M_PrimeScanlines'
panel=load(panel_path) if E.does_asset_exist(panel_path) else E.duplicate_asset(base_panel.get_path_name().split('.')[0],panel_path)
shader=L.get_material_property_input_node(panel,u.MaterialProperty.MP_EMISSIVE_COLOR)
assert isinstance(shader,u.MaterialExpressionCustom)
shader.set_editor_property('code', """
float2 dx=ddx(UV),dy=ddy(UV);
float slide=fmod(floor(Cue+.5)+Offset,5.);
float3 color;
if(slide<.5) color=Texture2DSampleGrad(Excavator,ExcavatorSampler,UV,dx,dy).rgb;
else if(slide<1.5) color=Texture2DSampleGrad(Encounter,EncounterSampler,UV,dx,dy).rgb;
else if(slide<2.5) color=Texture2DSampleGrad(Highland,HighlandSampler,UV,dx,dy).rgb;
else if(slide<3.5) color=Texture2DSampleGrad(Sanguine,SanguineSampler,UV,dx,dy).rgb;
else color=Texture2DSampleGrad(Feast,FeastSampler,UV,dx,dy).rgb;
float lines=112.;
float resolved=1.-smoothstep(.34,.97,fwidth(UV.y)*lines);
float stripe=.5+.5*cos(6.2831853*UV.y*lines);
return Gate*(.001+color*Gain*(1.-.23*resolved*stripe));
""")
L.recompile_material(panel);save(panel)
for j,letter in enumerate('ABC'):
 orig=load('/Game/AetherMecha/Materials/TheRuby/NightShift/MI_Ruby_SignalWall_'+letter);name=B+'/SignalWall/MI_SensualPrime_'+letter
 mi=load(name) if E.does_asset_exist(name) else E.duplicate_asset(orig.get_path_name().split('.')[0],name)
 L.set_material_instance_parent(mi,panel)
 for i,k in enumerate(['Excavator','Encounter','Highland','Sanguine','Feast']):
  L.set_material_instance_texture_parameter_value(mi,k,art[(i+j)%3])
 L.update_material_instance(mi);save(mi)
import sys
sys.path.insert(0,str(Path(__file__).parent))
from import_duets import import_performance
for file in sorted([*S.glob('A_Partner*.json.gz'),S/'A_FireDance.json.gz',*S.glob('A_ChuckWalk*.json.gz'),*S.glob('A_Bar*.json.gz')]):
 import_performance(file)
print('PRIME_FLOOR_ASSETS_COMPLETE')
