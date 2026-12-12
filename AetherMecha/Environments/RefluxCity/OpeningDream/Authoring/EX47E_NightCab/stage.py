"""Light the fixed cab as an interior, with independent practicals for the operator."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'KilnFoundry'))
from scene import u,root,E,L,A,T,M,duplicate,fork_level,save,world,import_asset,cuttrack

sys.path.insert(0,str(here))
from flight_materials import fit,finish
variant='EX47E_NightCab'
dest=root+'/'+variant
base=root+'/KilnFoundry'
oldmap=base+'/L_OpeningDream_KilnFoundry'
oldseq=base+'/LS_OpeningDream_KilnFoundry'
source=here.parents[1]/'Source'/variant
renders=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream')/variant

def materials():
    folder=dest+'/Materials';E.make_directory(folder)
    # Low-gloss flocked lining on the inside of the shell and the seat only.
    name='M_EX47E_AcousticLiner';path=folder+'/'+name
    m=u.load_asset(path) if E.does_asset_exist(path) else T.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(m)
    shade=M.create_material_expression(m,u.MaterialExpressionConstant3Vector)
    shade.set_editor_property('constant',u.LinearColor(.011,.013,.016,1.))
    assert M.connect_material_property(shade,'',u.MaterialProperty.MP_BASE_COLOR)
    for value,key in [(.89,'ROUGHNESS'),(.13,'SPECULAR')]:
        n=M.create_material_expression(m,u.MaterialExpressionConstant);n.r=value
        assert M.connect_material_property(n,'',getattr(u.MaterialProperty,'MP_'+key))
    M.layout_material_expressions(m);M.recompile_material(m);save(m)
    result={'CabAbsorber':m,'CabSatin':finish(folder,'M_EX47E_CabSatin',(.046,.051,.059),.53,.34,.64)}
    for slot,brightness in [('CabGuide',3.15),('CabGuideDim',.88)]:
        mi=duplicate(base+'/Materials/MI_KG_LED',folder+'/MI_EX47E_'+slot)
        M.set_material_instance_vector_parameter_value(mi,'Phosphor',u.LinearColor(1.,.109,.005,1.))
        M.set_material_instance_scalar_parameter_value(mi,'Radiance',brightness)
        M.update_material_instance(mi);save(mi);result[slot]=mi
    return result

def install(c,extra):
    # On subsequent passes the component may already carry the refit.
    stock=u.load_asset(root+'/EX47E_TiltServos/Modules/SM_EX47E_Carriage')
    table={str(s.get_editor_property('imported_material_slot_name')):s.material_interface for s in stock.static_materials}
    table.update(extra)
    overrides={str(n):c.get_material(i) for i,n in enumerate(c.get_material_slot_names()) if i<len(c.get_editor_property('override_materials')) and c.get_editor_property('override_materials')[i]}
    u.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.FBX 0')
    options=u.FbxImportUI()
    for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_mesh=True,import_as_skeletal=False,import_materials=False,import_textures=False).items():options.set_editor_property(k,v)
    imp=options.static_mesh_import_data;imp.generate_lightmap_u_vs=False;imp.auto_generate_collision=False
    imp.normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
    mesh=import_asset(source/'SM_EX47E_Carriage.fbx',dest+'/Modules',options)
    slots=mesh.static_materials
    for i,slot in enumerate(slots):
        slot.material_interface=table[str(slot.get_editor_property('imported_material_slot_name'))]
        slots[i]=slot
    mesh.static_materials=slots;save(mesh);c.set_editor_property('override_materials',[]);c.set_static_mesh(mesh)
    for name,mat in overrides.items():c.set_material(c.get_material_index(name),mat)
    c.set_material(c.get_material_index('Fabric'),extra['CabAbsorber'])

def intensity_tracks(seq):
    result={}
    for b in seq.get_bindings():
        objs=seq.locate_bound_objects(b,world())
        if len(objs)!=1 or not isinstance(objs[0],u.LightComponent):continue
        n=objs[0].get_owner().get_actor_label()
        for t in b.get_tracks():
            if isinstance(t,u.MovieSceneFloatTrack) and str(t.get_property_name())=='Intensity':
                result[n]=t.get_sections()[0].get_all_channels()[0]
    return result

def build():
    # Read the approved light curves in their own world before duplicating the take.
    assert L.load_level(oldmap)
    gain={'Lantern loader | CabLight':.20,'Lantern | amber instrument return':.24,'EX-47E | projector glove spill':.32}
    prior=intensity_tracks(u.load_asset(oldseq))
    vals={name:{k.get_time().frame_number.value:k.get_value() for k in prior[name].get_keys()} for name in gain}
    seq,actors=fork_level(oldmap,oldseq,dest+'/L_OpeningDream_'+variant,dest+'/LS_OpeningDream_'+variant)
    cab=actors['Lantern loader | Carriage']
    extra=materials();install(cab.static_mesh_component,extra)
    fit(dest,source,actors['Lantern loader | Pilot'])
    channels=intensity_tracks(seq)
    for label,ratio in gain.items():
        for k in channels[label].get_keys():
            k.set_value(vals[label][k.get_time().frame_number.value]*ratio)
    crew=u.LightingChannels(channel0=False,channel1=False,channel2=True)
    both=u.LightingChannels(channel0=True,channel1=False,channel2=True)
    for label in ['Lantern loader | Pilot','Lantern loader | operator visor']:
        comp=actors[label].get_components_by_class(u.MeshComponent)[0];comp.set_editor_property('lighting_channels',crew)
    for name,value in [('EX-47E | Port recessed cab wash',.31),('EX-47E | Starboard recessed cab wash',.14),('Lantern | blue gallery reflection',2.1)]:
        c=actors[name].light_component;c.set_intensity(value)
    for name in [*gain,'EX-47E | Port recessed cab wash','EX-47E | Starboard recessed cab wash','Canopy gallery · reflection on the visor']:
        actors[name].light_component.set_editor_property('lighting_channels',both)
    def reveal(label,position,target,cd,color,width,height,range_cm):
        name='EX-47E | '+label
        a=actors.get(name) or A.spawn_actor_from_class(u.RectLight,cab.get_actor_location())
        a.set_actor_label(name);a.set_folder_path('Lantern tenements / EX-47E / Cab practicals')
        v=u.Vector(*position);aim=u.Vector(*target)
        comp=a.light_component;comp.set_mobility(u.ComponentMobility.MOVABLE)
        snap=u.AttachmentRule.SNAP_TO_TARGET
        a.attach_to_actor(cab,'',snap,snap,snap,False)
        comp.set_relative_location(v,False,False);comp.set_relative_rotation(u.MathLibrary.find_look_at_rotation(v,aim),False,False)
        comp.set_intensity_units(u.LightUnits.CANDELAS);comp.set_intensity(cd);comp.set_light_color(u.LinearColor(*color,1.))
        comp.set_source_width(width);comp.set_source_height(height);comp.set_attenuation_radius(range_cm)
        comp.set_volumetric_scattering_intensity(0.);comp.set_editor_property('lighting_channels',crew)
    reveal('port guide on the helmet',(-37,3,131),(0,-12,124),.46,(1.,.22,.045),3.5,30.,86.)
    reveal('collar edge from the shoulder guide',(25,9,126),(3,-16,110),.57,(1.,.27,.064),3.,15.,65.)
    reveal('footwell return on the grips',(33,-43,46),(14,-30,79),.17,(1.,.17,.032),3.0,15.,61.)
    actors['Opening Dream | master sequence'].set_sequence(seq);save(seq);assert L.save_current_level()
    assert len(cuttrack(seq).get_sections())==19 and all(seq.locate_bound_objects(b,world()) for b in seq.get_bindings())
    for name,lo,hi,w,h in [('FinalBay',696,966,3840,1608),('HatchProof',726,729,1680,704),('SurveyProof',813,816,1680,704)]:
        cfg=duplicate(root+'/EX47E_TiltServos/MRQ_Bay',dest+'/MRQ_'+name)
        o=cfg.find_setting_by_class(u.MoviePipelineOutputSetting);o.custom_start_frame=lo;o.custom_end_frame=hi
        o.output_resolution=u.IntPoint(w,h);o.output_directory=u.DirectoryPath(str(renders/name));save(cfg)
    print('EX47 SUCCESS fixed cabin strips and isolated pilot practicals')
build()
