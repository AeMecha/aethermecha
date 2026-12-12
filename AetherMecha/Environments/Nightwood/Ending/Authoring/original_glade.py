"""Film the two dance passages in a performance copy of the original Nightwood world."""
from pathlib import Path
import sys, json, math
import unreal as u
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
from build_assets import B,E,load,save
from ending_groom import apply as set_wind
from geography import ROOT,SETS,N,GROVE_X,GROVE_Y,grove
NW=B.rsplit('/',1)[0]
L=u.get_editor_subsystem(u.LevelEditorSubsystem)
A=u.get_editor_subsystem(u.EditorActorSubsystem)
UE=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=UE.get_editor_world
assert L.load_level(NW+'/L_Nightwood')
original=load(NW+'/Performance/LS_TheDoorBeneathTheNight')
identities={}
for binding in original.get_bindings():
    if binding.get_parent().is_valid():continue
    actors=original.locate_bound_objects(binding,world())
    assert len(actors)==1,str(binding.get_name())
    identities[binding.get_id().export_text()]=actors[0].get_name()
destination=B+'/L_Nightwood_OriginalGlade'
if not E.does_asset_exist(destination):
    assert u.EditorLoadingAndSavingUtils.save_map(world(),destination)
assert L.load_level(destination) and world().get_path_name().startswith(destination+'.')
actors=A.get_all_level_actors()
by_name={a.get_name():a for a in actors}
by_label={a.get_actor_label():a for a in actors}
asset=B+'/Performance/LS_TheDoor_OriginalGlade'
seq=load(asset) if E.does_asset_exist(asset) else E.duplicate_asset(original.get_path_name(),asset)
cuts=[c for tr in seq.get_tracks() if isinstance(tr,u.MovieSceneCameraCutTrack) for c in tr.get_sections()]
for old in list(seq.get_bindings()):
    if old.get_parent().is_valid() or seq.locate_bound_objects(old,world()):continue
    new=seq.add_possessable(by_name[identities[old.get_id().export_text()]])
    changed=[c for c in cuts if c.get_camera_binding_id().export_text()==seq.get_binding_id(old).export_text()]
    old.move_binding_contents(new)
    for cut in changed:cut.set_camera_binding_id(seq.get_binding_id(new))
    old.remove()
def bound(actor):return next(b for b in seq.get_bindings() if actor in seq.locate_bound_objects(b,world()))
char=by_label['Lhaeira | forest song']
sk=char.skeletal_mesh_component
sk.set_mobility(u.ComponentMobility.MOVABLE)
sk.set_skeletal_mesh_asset(load(B+'/Performance/SK_Lhaeira_MoonTide'))
sk.set_editor_property('override_materials',[])
sc=B+'/Scenery/'
for i,slot in enumerate(sk.skeletal_mesh_asset.materials):
    k=str(slot.material_slot_name).removeprefix('LH_')
    if k in ('Face','Body','Iris'):sk.set_material(i,load(sc+'MI_Tide'+k))
    if k in ('Hair','GarnetHair'):sk.set_material(i,load(sc+'M_GladeBlackRoots'))
    if k=='DentalSilver':sk.set_material(i,load(NW+'/Materials/MI_NW_LhaeiraDentalSilver'))
from film_surfaces import install_on
install_on(sk)
anim=load(B+'/Performance/A_Lhaeira_Littoral')
sk.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
sk.set_animation(anim)
binding=bound(char)
section=binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[0]
p=section.params;p.animation=anim;section.params=p
def transform(b):
    for tr in b.find_tracks_by_type(u.MovieScene3DTransformTrack):b.remove_track(tr)
    sec=b.add_track(u.MovieScene3DTransformTrack).add_section()
    sec.set_range(0,N)
    channels=sec.get_all_channels()
    for i,c in enumerate(channels[:9]):c.set_default(float(i>=6))
    return channels
def put(ch,f,value):ch.add_key(u.FrameNumber(f),value,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
root=transform(binding)
shadows=[transform(bound(by_label['Leaf litter contact | J_Bip_'+k+'_Foot'])) for k in 'LR']
contacts=json.loads((ROOT/'Source/strand_contacts.json').read_text())
floor=by_label['Loam and fallen leaves']
floor_z=floor.get_actor_location().z
from glade_contact_detail import install as install_litter
install_litter(by_label,A,floor_z)
floor.static_mesh_component.set_material(0,load(sc+'MI_GladeFootfallLoam'))
collection=load(sc+'MPC_ContactSand')
for tr in list(seq.get_tracks()):
    if isinstance(tr,u.MovieSceneMaterialParameterCollectionTrack) and tr.get_editor_property('mpc')==collection:seq.remove_track(tr)
footprints=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack)
footprints.set_editor_property('mpc',collection)
pads=footprints.add_section();pads.set_range(0,N)
a=math.radians(15)
for f,feet in contacts:
    if not grove(f):continue
    shift=-min(pt[4] for pt in feet)-(.76 if f<427 else .34)
    put(root[2],f,floor_z+shift)
    for side,ch,(x,y,z,heading,gap) in zip('LR',shadows,feet):
        dx=x-GROVE_X;dy=y-GROVE_Y
        x=math.cos(a)*dx-math.sin(a)*dy;y=math.sin(a)*dx+math.cos(a)*dy
        weight=max(.005,min(1.,1.-max(0.,gap+shift)/5.))
        for i,val in [(0,x),(1,y),(2,floor_z+.12),(5,heading+15),(6,.13*weight),(7,.21*weight)]:put(ch[i],f,val)
        pads.add_color_parameter_key(('Left' if side=='L' else 'Right')+'Pad',u.FrameNumber(f*1000),u.LinearColor(x,y,heading+15,weight),u.MovieSceneKeyInterpolation.LINEAR)
code=(SETS/'RefluxCity/TheRuby/SensualPrime/Authoring/handoff_cast.py').read_text()
scope=dict(u=u,UE=UE,A=A,load=load)
exec(code[code.index('def bind(seq,obj)'):code.index('def assign(sk,slot,mat)')],scope)
for layer,speed in [('Mantle',.81),('Wisps',.97)]:
    groom=scope['groom'](char,seq,'Lhaeira | woodland '+layer,'/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/HandoffCast/GR_Lhaeira_Ruby'+layer,load(sc+'M_GladeBlackStrands'),load(B+'/Performance/TidalGuard'+layer+'air_strands_cache'),u.Transform(),[(0,N,speed,0)])
    groom.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
    set_wind(seq,groom,layer,woodland=True)
from fitted_locks import install as install_front_locks
install_front_locks(seq,char,woodland=True)
# Let the violet mist and trees keep their saturation. The hair sees a silver
# moon key and a low violet backlight, so the weave reads black between glints.
for label,pos,power,tint in [
    ('Woodland hair | silver moon',(-135.,160.,240.),1.35,(.68,.72,.83)),
    ('Woodland hair | violet rim',(105.,-170.,200.),.62,(.46,.39,.61))]:
    lamp=by_label.get(label)
    if lamp is None:
        lamp=A.spawn_actor_from_class(u.DirectionalLight,u.Vector(*pos));lamp.set_actor_label(label);lamp.set_folder_path('Forest/Lighting')
    lamp.set_actor_rotation(u.MathLibrary.find_look_at_rotation(u.Vector(*pos),u.Vector(0,0,135)),False)
    light=lamp.light_component;light.set_mobility(u.ComponentMobility.MOVABLE)
    light.set_editor_property('lighting_channels',u.LightingChannels(channel0=False,channel1=False,channel2=True))
    light.set_light_color(u.LinearColor(*tint,1));light.set_intensity(power);light.set_cast_shadows(True)
by_label['The Door Beneath the Night | play'].set_sequence(seq)
assert all(seq.locate_bound_objects(b,world()) for b in seq.get_bindings())
save(seq)
assert L.save_current_level()
print('ORIGINAL_GLADE_READY',len(actors),len(cuts),len(seq.get_bindings()))
