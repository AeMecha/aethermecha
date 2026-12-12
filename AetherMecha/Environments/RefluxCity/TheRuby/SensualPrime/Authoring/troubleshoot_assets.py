"""Import the recorded take, drive Jay's native speaking shapes and build the animated screen glass."""
import json,math
from pathlib import Path
import unreal as u

src=Path(__file__).resolve().parents[1]/'Source/JayTrace'
base='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
def imported(filename,folder,name):
    task=u.AssetImportTask();task.filename=str(src/filename);task.destination_path=base+'/'+folder
    task.destination_name=name;task.replace_existing=True;task.automated=True;task.save=True
    tools.import_asset_tasks([task])
    obj=assets.load_asset(base+'/'+folder+'/'+name);assert obj,name
    return obj

voice=imported('Jay_Troubleshoot.wav','Audio','SW_Jay_Troubleshoot')
source='/Game/AetherMecha/Cinematics/RefluxCity/FirstShift/Performance/A_FirstShift_Repair'
target=base+'/Cast/A_Jay_PacketTrace'
take=assets.load_asset(target) if assets.does_asset_exist(target) else assets.duplicate_asset(source,target)
jay=assets.load_asset('/Game/AetherMecha/Characters/Jay/ReferenceEdition/SK_Jay_Reference')
names=[str(n) for n in jay.get_all_morph_target_names()]
cue=json.loads((src/'cue.json').read_text())
offset=(cue['voice_start']-cue['scene'][0])/24
c=take.controller;c.open_bracket('Jay hears the external stream',False)
# Track his eye line just above the keys as he speaks. He raises his chin on the final question.
original=assets.load_asset(source)
axis_key=[(0.,6.),(.7,9.),(2.6,14.),(4.,9.),(6.7,14.),(8.8,5.),(12.3,8.),(14.,5.),(17.,10.),(18.7,18.),(20.5,24.),(22.8,17.),(26.,0.),(34.,0.)]
loc=[];rot=[];scale=[]
def inverted(q):return u.Quat(-q.x,-q.y,-q.z,q.w)
for frame in range(1+round(original.get_play_length()*24)):
    t=frame/24
    (a,lo),(b,hi)=next((a,b) for a,b in zip(axis_key,axis_key[1:]) if a[0]<=t<=b[0])
    k=(t-a)/(b-a);angle=lo+(hi-lo)*k*k*(3.-2.*k)
    pose=u.AnimPoseExtensions.get_anim_pose_at_time(original,t,u.AnimPoseEvaluationOptions())
    def joint(name,space):return u.AnimPoseExtensions.get_bone_pose(pose,name,space)
    local=joint('J_Bip_C_Head',u.AnimPoseSpaces.LOCAL)
    world=joint('J_Bip_C_Head',u.AnimPoseSpaces.WORLD)
    parent=world.rotation*inverted(local.rotation)
    axis=(joint('J_Adj_L_FaceEye',u.AnimPoseSpaces.WORLD).translation-joint('J_Adj_R_FaceEye',u.AnimPoseSpaces.WORLD).translation).normal()
    h=math.radians(angle)*.5
    lift=u.Quat(axis.x*math.sin(h),axis.y*math.sin(h),axis.z*math.sin(h),math.cos(h))
    loc.append(local.translation);rot.append(inverted(parent)*lift*world.rotation);scale.append(local.scale3d)
assert c.set_bone_track_keys('J_Bip_C_Head',loc,rot,scale,False)
for suffix,(times,values) in json.loads((src/'face_curves.json').read_text()).items():
    name=next(n for n in names if n.endswith(suffix))
    iden=u.AnimationCurveIdentifier();iden.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(take,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(iden,4,False)
    points={0.:0.,offset-.04:0.,**{float(t)+offset:float(v)*.93 for t,v in zip(times,values)},offset+voice.duration+.14:0.,take.get_play_length():0.}
    c.set_curve_keys(iden,[u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for t,v in sorted(points.items())],False)
c.close_bracket(False);assert assets.save_loaded_asset(take,False)
texture=imported('T_Unit04_PacketCapture.png','Terminal','T_Unit04_PacketCapture')
texture.set_editor_property('never_stream',True);texture.set_editor_property('srgb',True)
texture.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_EDITOR_ICON)
assert assets.save_loaded_asset(texture,False)
path=base+'/Terminal/M_Unit04_PacketGlass'
mat=assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset('M_Unit04_PacketGlass',base+'/Terminal',u.Material,u.MaterialFactoryNew())
ml=u.MaterialEditingLibrary;ml.delete_all_material_expressions(mat)
mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
def node(cls,**params):
    n=ml.create_material_expression(mat,cls)
    for k,v in params.items():n.set_editor_property(k,v)
    return n
def custom(names,code,kind):
    inputs=[]
    for name in names:
        i=u.CustomInput();i.set_editor_property('input_name',name);inputs.append(i)
    return node(u.MaterialExpressionCustom,inputs=inputs,code=code,output_type=kind)
uv=node(u.MaterialExpressionTextureCoordinate)
step=node(u.MaterialExpressionScalarParameter,parameter_name='CaptureFrame',default_value=0.)
location=custom(['P','Frame'],'float i=clamp(floor(Frame+.001),0.,31.); return (clamp(P,float2(.001,.002),float2(.999,.998))+float2(fmod(i,4.),floor(i/4.)))/float2(4.,8.);',u.CustomMaterialOutputType.CMOT_FLOAT2)
assert ml.connect_material_expressions(uv,'',location,'P') and ml.connect_material_expressions(step,'',location,'Frame')
tex=node(u.MaterialExpressionTextureSample,texture=texture);assert ml.connect_material_expressions(location,'',tex,'UVs')
light=custom(['RGB','P'],'float scan=1.-.035*cos(6.28318*192.*P.y); float edge=1.-.11*pow(length(P-.5)*1.4,2.); return RGB*1.95*scan*edge+float3(.001,.003,.002);',u.CustomMaterialOutputType.CMOT_FLOAT3)
assert ml.connect_material_expressions(tex,'RGB',light,'RGB') and ml.connect_material_expressions(uv,'',light,'P')
assert ml.connect_material_property(light,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
ml.recompile_material(mat);assert assets.save_loaded_asset(mat,False)
print('TROUBLESHOOT_ASSETS_READY',voice.duration,take.get_play_length())
