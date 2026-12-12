"""Inspect the saved city modules, material assignments and native timing."""
from pathlib import Path
import unreal as u,sys,json,math
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Authoring'))
from transit import kiln_local_x
b='/Game/AetherMecha/Environments/RefluxCity/OpeningDream'
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level(b+'/L_OpeningDream')
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
seq=u.load_asset(b+'/Edit/LS_OpeningDream');audit={}
for name in ['TerracedHomes','MarketArcade','Interchange','BellowsCrown','LanternGate','RockPumps','ServiceCar','PlatformLocal','TrainDoors','Underbuild']:
 mesh=u.load_asset(b+'/District/SM_KG_'+name)
 mats=[slot.material_interface.get_name() for slot in mesh.static_materials]
 assert mats and all(n not in ('DefaultMaterial','WorldGridMaterial') for n in mats)
 audit[name]=mats
names=[a.get_actor_label() for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()]
assert 'West pump gallery | manifold into bedrock' in names and 'Twin lift towers | suspended headhouse' in names
count={}
for tag in ['TerracedHomes','MarketFrontages']:
 ft=u.load_asset(b+'/District/FT_'+tag)
 count[tag]=sum(c.get_instance_count() for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if isinstance(a,u.InstancedFoliageActor) for c in a.get_components_by_class(u.InstancedStaticMeshComponent) if c.static_mesh==ft.get_editor_property('mesh'))
 assert count[tag]>5
bindings=seq.get_bindings()
def channel(label,index):
 binding=next(bb for bb in bindings if bb.get_display_name()==label)
 track=next(t for t in binding.get_tracks() if isinstance(t,u.MovieScene3DTransformTrack))
 return track.get_sections()[0].get_all_channels()[index]
def curve(label,index):
 return [(k.get_time().frame_number.value,k.get_value()) for k in channel(label,index).get_keys()]
rail=curve('Kiln Gate local',0)
assert max(abs(x-kiln_local_x(f/24)) for f,x in rail)<.01
assert all(abs(v+800)<.01 for t,v in rail if 44*24<=t<=48*24)
assert kiln_local_x(52.48)>kiln_local_x(52.44)
yaw=curve('03 | Over the edge',5)
assert max(abs(a[1]-b[1]) for a,b in zip(yaw,yaw[1:]))<6.
result={'instanced_families':count,'meshes_and_slots':audit,'local_stop_s':[44.,48.],'local_door_open_s':[44.85,46.85],'max_orbit_degrees_between_four_frame_keys':round(max(abs(a[1]-b[1]) for a,b in zip(yaw,yaw[1:])),4),'actors':len(names)}
(root/'Source/interchange_verification.json').write_text(json.dumps(result,indent=2));print('INTERCHANGE_VERIFIED',count)

