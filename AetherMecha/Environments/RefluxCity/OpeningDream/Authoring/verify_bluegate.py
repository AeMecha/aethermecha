"""Reload the map and audit the published cuts, moving transit and sound cues."""
from pathlib import Path
import json,unreal as u
from walker_cues import CUES
base='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(base+'/L_OpeningDream')
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
for name in ['Kiln Gate | cobalt transfer hall','Exchange span | three inhabited galleries','East header | Bellows district utility portal','Far wall | five stepped neighborhoods','Northern branch | curling rail beyond the mast','The north wall | rail throat and terrace stairs','Canary Exchange | night shift market']:
    c=actors[name].static_mesh_component;assert c.static_mesh and all(m and 'DefaultMaterial' not in m.get_name() for m in c.get_materials()),name
sign=actors['Kiln Gate | blue neon over canopy'].static_mesh_component
assert 'M_GateLetter' in [m.get_name() for m in sign.get_materials()]
eye=actors['Surface vision | Lhaeira'].skeletal_mesh_component
assert eye.get_skeletal_mesh_asset().get_name()=='SK_Lhaeira' and 'MI_DreamLhaeiraIris' in [m.get_name() for m in eye.get_materials()]
expected=[(0,174),(174,294),(294,504),(504,696),(696,759),(759,789),(789,828),(828,891),(891,966),(966,1080),(1080,1176),(1176,1190),(1190,1206),(1206,1242),(1242,1284),(1284,1440),(1440,1776),(1776,1848),(1848,1944),(1944,1992)]
sounds={'SW_ReturningGaze_Score':(0,1944),'SW_BG_City':(0,1848),'SW_BG_Breath':(1776,1944),'SW_BG_Alarm':(1944,1992)}
sounds.update({name:(lo,hi) for name,_,lo,hi,_offset in CUES})
res={}
for edit in ['LS_OpeningDream','LS_OpeningDream_Clean']:
    seq=u.load_asset(base+'/Edit/'+edit);assert seq.get_playback_end()==1992
    cuts=sorted((s.get_start_frame(),s.get_end_frame()) for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack) for s in t.get_sections());assert cuts==expected,cuts
    found={}
    for tr in seq.get_tracks():
        if isinstance(tr,u.MovieSceneAudioTrack):
            s=tr.get_sections()[0];w=s.get_sound();span=(s.get_start_frame(),s.get_end_frame());found[w.get_name()]=span
            assert abs(w.duration-(span[1]-span[0])/24.)<.005
    assert found==sounds,found
    bound={str(b.get_display_name()):b for b in seq.get_bindings()}
    for n in ['Pipe inspection | powered trolley',*['North wall passenger consist | car '+str(i) for i in range(1,5)],*['Cliff freight cage '+str(i) for i in range(1,4)]]:
        b=bound[n];sec=next(t for t in b.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack)).get_sections()[0]
        vals=[[k.get_value() for k in ch.get_keys()] for ch in sec.get_all_channels()[:3]]
        assert any(v and max(v)-min(v)>1600 for v in vals),n
    for who,clip in [('Jay | before Reflux','A_Jay_Above_Reflux_FirstLight'),('Surface vision | Lhaeira','A_Lhaeira_SurfaceGlimpse')]:
        tr=next(t for b in seq.get_bindings() if str(b.get_display_name())==who for t in b.get_tracks() if isinstance(t,u.MovieSceneSkeletalAnimationTrack));assert tr.get_sections()[0].params.animation.get_name()==clip
    res[edit]={'camera_ranges':cuts,'audio_frames':found}
fleet={}
for label,expected_mesh in [('Kiln Gate local','Local'),('Outer ring express','Express'),('Shaft line | lower passenger shuttle','Branch'),('North wall passenger consist | car 1','Branch'),('North wall passenger consist | car 2','BranchCoach'),('North wall passenger consist | car 4','BranchTail'),('Pipe inspection | powered trolley','Trolley'),('Cliff freight cage 1','Lift'),('Kiln Gate | service lift','ServiceCabin'),('Kiln Gate | east rock arch','RockArch'),('Kiln Gate | jointed boarding deck','BoardingDeck')]:
    component=actors[label].static_mesh_component
    assert component.static_mesh.get_name()=='SM_Fleet_'+expected_mesh,label
    mats=[m.get_name() if m else '' for m in component.get_materials()]
    assert all(n and n not in ('DefaultMaterial','WorldGridMaterial') for n in mats),label
    fleet[label]=dict(mesh=component.static_mesh.get_name(),materials=mats)
for name in ('KilnGate','OuterRing','Bellows','Heat','Line','Dispatch','Blind','BranchBlind','ExpressBlind'):
    texture=u.load_asset(base+'/Materials/T_Hero_'+name)
    assert texture and texture.get_editor_property('never_stream')
    assert texture.get_editor_property('mip_gen_settings')==u.TextureMipGenSettings.TMGS_SHARPEN2
assert '/SM_Fleet_Doors.' in actors['Kiln Gate local | vestibule leaves'].static_mesh_component.static_mesh.get_path_name()
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/BoardingBay')
out.mkdir(exist_ok=True,parents=True)
(out/'Transit_Check.json').write_text(json.dumps(fleet,indent=2))
(out/'Verified_Sequence.json').write_text(json.dumps(res,indent=2))
print('BLUE_GATE_NATIVE_VERIFIED')
