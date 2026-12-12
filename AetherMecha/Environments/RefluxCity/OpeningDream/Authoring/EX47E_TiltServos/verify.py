"""Evaluate moving joints, optical origins and the active view after reopening the saved package."""
import unreal as u,sys,json
from pathlib import Path
here=Path(__file__).resolve().parent;sys.path.insert(0,str(here.parent/'EX47E_ShoulderMounts'))
from mount import *
root='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/EX47E_TiltServos'
E=u.LevelSequenceEditorBlueprintLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert L.load_level(root+'/L_OpeningDream_EX47E_TiltServos')
seq=u.load_asset(root+'/LS_OpeningDream_EX47E_TiltServos');E.open_level_sequence(seq)
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
def part(n):return actors['Lantern loader | '+n]
cab=part('Carriage');cams={};err=0.;optical=0.
cut_track=next(t for t in seq.get_tracks() if isinstance(t,u.MovieSceneCameraCutTrack))
for cut in cut_track.get_sections():
    b=next(b for b in seq.get_bindings() if seq.get_binding_id(b).export_text()==cut.get_camera_binding_id().export_text())
    cams[(cut.get_start_frame(),cut.get_end_frame())]=seq.locate_bound_objects(b,w)[0]
camera_samples={}
for f in range(648,985):
    E.set_current_time(f);xf=cab.get_actor_transform()
    for side in ('Port','Starboard'):
        lamp=part('Lamp'+side);yoke=actors['EX-47E | '+side+' searchlight pan yoke']
        expected=xf.transform_location(u.Vector(*[n*100 for n in pivot(side)]))
        for p in (lamp,yoke):err=max(err,(p.get_actor_location()-expected).length())
        face=lamp.get_actor_transform().transform_location(u.Vector(0,-13.5,0));optical=max(optical,*[(part(k+side).get_actor_location()-face).length() for k in ['Spot','Beam']])
    if 802<=f<891:
        cam=next(cam for (lo,hi),cam in cams.items() if lo<=f<hi)
        p=xf.inverse_transform_location(cam.get_actor_location())
        camera_samples[f]=[v*.01 for v in p.to_tuple()]
assert err<.025 and optical<.025,(err,optical)
proj=actors['EX-47E | starboard route projector'];assert (proj.root_component.get_relative_transform().translation-u.Vector(*[v*100 for v in PROJECTOR])).length()<.01
assert actors['EX-47E | Kiln Gate relief map'].get_attach_parent_actor()==proj
pane=part('Canopy').static_mesh_component
for layer in GLASS:assert pane.get_material(pane.get_material_index(layer)).get_path_name().startswith(root.replace('TiltServos','ShoulderMounts')+'/Materials/')
assert actors['Opening Dream | master sequence'].get_sequence()==seq
for side in ['Port','Starboard']:
    wake=actors['EX-47E | '+side+' disturbed bay mist'].static_mesh_component
    material=wake.get_material(0)
    assert material.get_path_name().startswith(root+'/Materials/M_EX47E_ExhaustHeat'),material
    ref=u.MaterialEditingLibrary.get_material_property_input_node(material,u.MaterialProperty.MP_REFRACTION)
    assert 'distanceGain' in ref.get_editor_property('code') and 'stepDir' in ref.get_editor_property('code')
    for partname,label in [('Gimbal','EX-47E | '+side+' searchlight pan yoke'),('Lamp','Lantern loader | Lamp'+side)]:
        mesh=actors[label].static_mesh_component.static_mesh
        assert mesh.get_name()=='SM_EX47E_'+partname+side and mesh.get_path_name().startswith(root)
for name in ['OH_Switches','OH_Gauges','OH_GreenLens','OH_AmberLens','Warning']:
    c=cab.static_mesh_component;i=c.get_material_index(name);assert i>=0 and c.get_material(i),name
assert c.static_mesh.get_path_name().startswith(root)
E.close_level_sequence()
print('EX47 SUCCESS mesh, faceplate and refractive material bindings, 337 frames of lamp and optic registration', err,optical)
