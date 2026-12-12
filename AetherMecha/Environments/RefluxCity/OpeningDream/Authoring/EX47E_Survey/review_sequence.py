"""Check projection timing and optic motion on the real map, with Sequencer evaluating each sample."""
import unreal as u,math
from pathlib import Path
folder='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_Survey'
editor=u.LevelSequenceEditorBlueprintLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world
assert L.load_level(folder+'/L_OpeningDream_EX47E_Survey');seq=u.load_asset(folder+'/LS_OpeningDream_EX47E_Survey');editor.open_level_sequence(seq)
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
def part(n):return actors['EX-47E | '+n]
def yaw(n):return part(n).root_component.get_relative_transform().rotation.rotator().yaw
collection=u.load_asset(folder+'/Materials/MPC_EX47E_Survey')
states={}
for f in (780,801,805,809,815,833,837,847,858,866,868,910,946,964):
    editor.set_current_time(f)
    values=[u.MaterialLibrary.get_scalar_parameter_value(world(),collection,key) for key in ('SurveyPower','ExtractorLoad')]
    states[f]=(*values,part('projector glove spill').light_component.intensity,part('survey position fix').get_actor_location(),yaw('Port impeller'),yaw('Starboard impeller'))
    print('Survey cue',f,values,states[f][2])
assert states[801][0]<.001 and 0.<states[805][0]<states[809][0]<states[815][0] and states[815][0]>.999
assert states[833][1]<.001 and 0<states[837][1]<states[847][1]<states[858][1] and states[858][1]>.999
assert states[815][2]>states[805][2]>states[801][2]
def delta(a,b):return (b-a+180)%360-180
for ix in (4,5):
    assert 55.<delta(states[866][ix],states[868][ix])<70.
assert (states[964][3]-states[815][3]).length()>1.
c=actors['Lantern loader | Canopy'].static_mesh_component
assert all(c.get_material(c.get_material_index(n)).get_path_name().startswith(folder+'/Materials/') for n in ('GlassInner','Windshield'))
for s in ('Port','Starboard'):
    duct=part(s+' extractor housing');assert all(duct.static_mesh_component.get_material_index(n)>=0 for n in ('ExtractorEnamel','CautionBlack','CautionYellow'))
    assert part(s+' impeller').get_attach_parent_actor()==duct and part(s+' disturbed bay mist').get_attach_parent_actor()==duct
assert actors['Opening Dream | master sequence'].get_sequence()==seq
print('EX47 SUCCESS: sealed-cockpit fade, glove spill, marker travel, spooling extractors, tinted panes and two open painted cowls')
