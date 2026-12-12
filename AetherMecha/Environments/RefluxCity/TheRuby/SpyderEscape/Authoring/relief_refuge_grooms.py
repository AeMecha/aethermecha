"""Native animated render strands on the refuge doubles, registered at the head bind pose."""
import unreal as u
from pathlib import Path
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary
T=u.AssetToolsHelpers.get_asset_tools()
dst='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
src=Path(__file__).resolve().parents[1]/'Source/Relief/Grooms'
def options():
    v=u.GroomConversionSettings()
    v.set_editor_property('rotation',u.Vector());v.set_editor_property('scale',u.Vector(1,1,1))
    return v
def ingest(name,settings):
    t=u.AssetImportTask();t.filename=str(src/(name+'.abc'));t.destination_path=dst
    t.automated=t.save=True;t.factory=u.HairStrandsFactory();t.options=settings;T.import_asset_tasks([t])
def assets(who):
    gn='GR_LockNine_'+who;cn='GC_LockNine_'+who
    if not E.does_asset_exist(dst+'/'+gn):
        options_=u.GroomImportOptions();options_.set_editor_property('conversion_settings',options());ingest(gn,options_)
    g=E.load_asset(dst+'/'+gn);assert g
    material=dst+'/M_LockNine_'+who+'_Fibers'
    m=E.load_asset(material) if E.does_asset_exist(material) else E.duplicate_asset('/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Grooms/M_Jay_Fibers',material)
    lerp=M.get_material_property_input_node(m,u.MaterialProperty.MP_BASE_COLOR)
    colors=sorted([n for n in M.get_inputs_for_material_expression(m,lerp) if isinstance(n,u.MaterialExpressionConstant3Vector)],key=lambda n:n.get_editor_property('constant').r)
    assert len(colors)==2
    tones=((.012,.009,.017),(.095,.065,.104)) if who=='Sera' else ((.051,.038,.053),(.29,.205,.272))
    for n,rgb in zip(colors,tones):n.set_editor_property('constant',u.LinearColor(*rgb,1))
    for prop,val in [(u.MaterialProperty.MP_SPECULAR,.24),(u.MaterialProperty.MP_ROUGHNESS,.43)]:
        M.get_material_property_input_node(m,prop).set_editor_property('r',val)
    M.recompile_material(m);assert E.save_loaded_asset(m,False)
    slots=g.get_editor_property('hair_groups_materials');slot=slots[0] if slots else u.HairGroupsMaterial();slot.set_editor_property('material',m)
    g.set_editor_property('hair_groups_materials',[slot]);assert E.save_loaded_asset(g,False)
    cp=dst+'/'+cn+'_strands_cache'
    if not E.does_asset_exist(cp):
        o=u.GroomCacheImportOptions();s=o.get_editor_property('import_settings')
        for k,v in dict(groom_asset=u.SoftObjectPath(g.get_path_name()),import_groom_asset=False,import_groom_cache=True,import_type=u.GroomCacheImportType.STRANDS,override_conversion_settings=True,conversion_settings=options()).items():s.set_editor_property(k,v)
        o.set_editor_property('import_settings',s);ingest(cn,o)
    assert E.does_asset_exist(cp),cp
    return g,m,E.load_asset(cp)
def bind(body,world,actors,A):
    def binding(o):
        return next((b for b in body.get_bindings() if o in body.locate_bound_objects(b,world)),None) or body.add_possessable(o)
    for who,label in [('Sera','shutter survivor'),('Wren','last runner')]:
        gn=E.load_asset(dst+'/GR_LockNine_'+who);m=E.load_asset(dst+'/M_LockNine_'+who+'_Fibers');cache=E.load_asset(dst+'/GC_LockNine_'+who+'_strands_cache');assert gn and m and cache
        owner=actors['Service exit | '+label];sk=owner.skeletal_mesh_component;sk.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        name='Lock Nine standalone | '+who+' hair'
        ga=actors.get(name) or A.spawn_actor_from_class(u.GroomActor,owner.get_actor_location());ga.set_actor_label(name);ga.set_folder_path('Lock Nine/Standalone')
        ga.set_actor_hidden_in_game(True)
        bone='J_Bip_C_Head';head=u.AnimPoseExtensions.get_bone_pose(u.AnimPoseExtensions.get_reference_pose(sk.skeletal_mesh_asset.skeleton),bone,u.AnimPoseSpaces.WORLD)
        snap=u.AttachmentRule.SNAP_TO_TARGET;ga.attach_to_component(sk,bone,snap,snap,snap,False);ga.set_actor_relative_transform(u.MathLibrary.invert_transform(head),False,True)
        gc=ga.get_component_by_class(u.GroomComponent);gc.set_groom_asset(gn);gc.set_material(0,m);gc.set_groom_cache(cache);gc.set_editor_property('bounds_scale',1.45)
        gb=binding(ga);cb=binding(gc);cb.set_parent(gb)
        for tr in list(gb.find_tracks_by_type(u.MovieSceneVisibilityTrack)):gb.remove_track(tr)
        sec=gb.add_track(u.MovieSceneVisibilityTrack).add_section();sec.set_range(0,1488);ch=sec.get_all_channels()[0]
        for f,v in [(0,False),(1080,True)]:ch.add_key(u.FrameNumber(f),v)
        tr=(cb.find_tracks_by_type(u.MovieSceneGroomCacheTrack) or [None])[0] or cb.add_track(u.MovieSceneGroomCacheTrack)
        sec=(tr.get_sections() or [None])[0] or tr.add_section();p=sec.get_editor_property('params');p.set_editor_property('groom_cache',cache);sec.set_editor_property('params',p);sec.set_range(1080,1488)
if __name__=='__main__':
    for who in ('Sera','Wren'):assets(who)
    print('EX47 SUCCESS')
