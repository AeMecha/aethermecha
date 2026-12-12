from pathlib import Path
import sys,struct,gzip,json,unreal as u
D=Path(__file__).resolve().parents[1]/'Source';sys.path.insert(0,str(D.parents[1]/'Authoring'))
from assets import B,cast,E,tools,load,save,M
P=B+'/BeneathTheNeon';E.make_directory(P)
def new(n,cls,fac):return load(P+'/'+n) if E.does_asset_exist(P+'/'+n) else tools.create_asset(n,P,cls,fac)
def imp(n,path):
 t=u.AssetImportTask();t.filename=str(path);t.destination_path=P;t.destination_name=n;t.automated=True;t.replace_existing=True;t.save=True;tools.import_asset_tasks([t]);return load(P+'/'+n)
import os
ensemble=os.getenv('NEON_ENSEMBLE')
for n in ([] if ensemble else ['Conversation','X999','TransitAir']):
 w=imp('SW_'+n,D/(n+'.wav'));w.set_sound_asset_compression_type(u.SoundAssetCompressionType.PCM);w.set_editor_property('loading_behavior',u.SoundWaveLoadingBehavior.FORCE_INLINE);save(w)
mouth=json.loads((D/'mouth.json').read_text())
castlist=[('Sample'+str(i),'/Game/AetherMecha/Characters/TheRuby/AnimeCast/VRoid/Sample'+str(i)+'/SK_Sample'+str(i)) for i in range(1,5)] if ensemble else [('Jay',cast+'/SK_Jay_FlightBomber'),('Ryder','/Game/AetherMecha/Characters/Ryder/SK_Ryder')]
for who,model in castlist:
 m=load(model);names=[str(s) for s in m.get_all_morph_target_names()]
 for act in (('Homeward','AtBench') if ensemble else ('Conversation','Homeward','AtBench')):
  fac=u.AnimSequenceFactory();fac.target_skeleton=m.skeleton;anim=new('A_'+who+act,u.AnimSequence,fac);c=anim.controller
  with gzip.open(D/(who+act+'.gz'),'rb') as fd:
   h=json.loads(fd.read(struct.unpack('<I',fd.read(4))[0]));N=h['frames'];c.open_bracket(act,False);c.remove_all_bone_tracks(False)
   c.set_frame_rate(u.FrameRate(120,1),False);c.set_number_of_frames(u.FrameNumber(120),False)
   c.set_frame_rate(u.FrameRate(24,1),False);c.set_number_of_frames(u.FrameNumber(N-1),False)
   for b in h['bones']:
    k=list(struct.iter_unpack('<7f',fd.read(28*N)));c.add_bone_curve(b,False)
    assert c.set_bone_track_keys(b,[u.Vector(*v[:3]) for v in k],[u.Quat(*v[3:]) for v in k],[u.Vector(1,1,1)]*N,False),b
   curves=h['curves']
   if act=='Conversation':
    for i,v in enumerate('AIUEO'):curves['Fcl_MTH_'+v]=[row[i] for row in mouth[who]]
   for suffix,k in curves.items():
    name=next((s for s in names if s.endswith(suffix)),None)
    if not name:continue
    ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(anim,name,u.RawCurveTrackTypes.RCT_FLOAT):c.add_curve(ident,4,False)
    c.set_curve_keys(ident,[u.RichCurveKey(time=i/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for i,v in enumerate(k)],False)
   c.close_bracket(False);save(anim)
# Retain the original amber lens finish and phosphor sampling, retime the returning reflection.
for n in ['M_Ryder_BulletinGlass','MI_Ryder_BulletinGlass']:
 if not E.does_asset_exist(P+'/'+n):E.duplicate_asset(B+'/'+n,P+'/'+n)
glass=load(P+'/M_Ryder_BulletinGlass');node=M.get_material_property_input_node(glass,u.MaterialProperty.MP_EMISSIVE_COLOR)
band=next(n for n in M.get_inputs_for_material_expression(glass,node) if isinstance(n,u.MaterialExpressionCustom))
band.set_editor_property('code',(D.parents[1]/'Authoring/lens_return.ush').read_text().replace('22.69','48.69').replace('1.95','3.30'));M.recompile_material(glass);save(glass)
inst=load(P+'/MI_Ryder_BulletinGlass');M.set_material_instance_parent(inst,glass);save(inst)
print('NEON PERFORMANCES READY')
