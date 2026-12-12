"""Build private speech and hair assets for the Breakfast into Sensual Prime edit."""
import bisect
from pathlib import Path
import unreal as u

ROOT='/Game/AetherMecha/Cinematics/RefluxCity/'
DEST=ROOT+'SensualPrime/HandoffCast'
DREAM='/Game/AetherMecha/Environments/RefluxCity/OpeningDream/'
SOURCE=Path(__file__).resolve().parents[1]/'Source/HandoffCast'
E=u.EditorAssetLibrary
M=u.MaterialEditingLibrary

def sample(times, values, t):
    i=bisect.bisect_right(times,t)
    if i==0:return values[0]
    if i==len(times):return values[-1]
    alpha=(t-times[i-1])/(times[i]-times[i-1])
    return values[i-1]+alpha*(values[i]-values[i-1])

def speech(name,source):
    original=u.load_asset(ROOT+source)
    dst=DEST+'/'+original.get_name()+'_Portrait'
    result=u.load_asset(dst) if E.does_asset_exist(dst) else E.duplicate_asset(original.get_path_name(),dst)
    curves={}
    mesh=u.load_asset(DEST+'/SK_'+name+'_Handoff')
    for target in mesh.get_all_morph_target_names():
        if 'Fcl_MTH_' not in str(target) or not u.AnimationLibrary.does_curve_exist(original,target,u.RawCurveTrackTypes.RCT_FLOAT):continue
        ts,vs=u.AnimationLibrary.get_float_keys(original,target)
        curves[str(target).split('Fcl_MTH_')[-1]]=(target,list(ts),list(vs))
    points={k:[] for k in curves}
    # Retain every phoneme boundary as well as evenly sampled in-between poses.
    times={round(i/48,6) for i in range(int(original.get_play_length()*48)+1)}
    for _,knots,_ in curves.values():times.update(knots)
    for t in sorted(times):
        weights={}
        for k,(_,ts,vs) in curves.items():
            center=sample(ts,vs,t)
            weights[k]=(.72*center+.14*sample(ts,vs,t-.019)+.14*sample(ts,vs,t+.019)) if center>.002 else 0.
        closed=weights.get('Close',0.)
        vowels=sum(weights.get(v,0) for v in 'AIUEO')
        # Retain voice timing and clean consonant closures. Ease overlapping
        # vowel poses and give the smile less influence during open syllables.
        scale=(.90 if name=='Al' else .94)*(1-.72*closed)/max(1.,vowels/.90)
        for v in 'AIUEO':
            if v in weights:weights[v]*=scale
        if 'Fun' in weights:weights['Fun']*=1-min(.62,.16+.60*vowels)
        for k,v in weights.items():points[k].append(u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR))
    c=result.controller;c.open_bracket('Clean lip articulation on fitted portrait',False)
    for k,(target,_,_) in curves.items():
        ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(target,u.RawCurveTrackTypes.RCT_FLOAT)
        assert c.set_curve_keys(ident,points[k],False)
    c.close_bracket(False);assert E.save_loaded_asset(result,False)
    return result

def import_hair(filename,reference=None,refresh=False):
    asset=DEST+'/'+filename+('_strands_cache' if reference else '')
    if E.does_asset_exist(asset) and not refresh:return u.load_asset(asset)
    task=u.AssetImportTask();task.filename=str(SOURCE/(filename+'.abc'));task.destination_path=DEST;task.replace_existing=refresh
    task.automated=True;task.save=True;task.factory=u.HairStrandsFactory()
    transform=u.GroomConversionSettings();transform.rotation=u.Vector();transform.scale=u.Vector(1,1,1)
    if reference:
        opts=u.GroomCacheImportOptions();s=opts.import_settings
        for k,v in dict(groom_asset=u.SoftObjectPath(reference.get_path_name()),import_groom_cache=True,import_groom_asset=False,
                        import_type=u.GroomCacheImportType.STRANDS,override_conversion_settings=True,conversion_settings=transform).items():s.set_editor_property(k,v)
        opts.import_settings=s
    else:
        opts=u.GroomImportOptions();opts.set_editor_property('conversion_settings',transform)
    task.options=opts;u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    obj=u.load_asset(asset);assert obj,asset
    return obj

def owner_hair():
    # Independent populations keep the silver concentrated at the sideburns.
    for part,low,high in [('Pepper',(.0035,.0033,.0032),(.041,.036,.034)),
                          ('Silver',(.066,.068,.071),(.24,.245,.25))]:
        name='M_Chuck_'+part+'Strands';path=DEST+'/'+name
        mat=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(DREAM+'Grooms/CloudWind/M_CloudFeather',path)
        ramp=M.get_material_property_input_node(mat,u.MaterialProperty.MP_BASE_COLOR)
        constants=[n for n in M.get_inputs_for_material_expression(mat,ramp) if isinstance(n,u.MaterialExpressionConstant3Vector)]
        assert len(constants)==2
        constants.sort(key=lambda n:n.get_editor_property('material_expression_editor_y'))
        for node,color in zip(constants,(low,high)):node.constant=u.LinearColor(*color,1.)
        M.get_material_property_input_node(mat,u.MaterialProperty.MP_SPECULAR).r=.038
        M.recompile_material(mat);assert E.save_loaded_asset(mat,False)
        asset=import_hair('GR_Chuck_MicCrop'+part)
        slots=list(asset.hair_groups_materials);slot=slots[0] if slots else u.HairGroupsMaterial()
        slot.set_editor_property('material',mat);asset.set_editor_property('hair_groups_materials',[slot])
        assert E.save_loaded_asset(asset,False)
        import_hair('Chuck_'+part+'MicBreeze',asset)


def dancer_hair():
    for shape,cache in [('GR_Lhaeira_RubyMantle','Lhaeira_RubyMantleFlow'),
                        ('GR_Lhaeira_RubyWisps','Lhaeira_RubyWispFlow')]:
        groom=import_hair(shape)
        slots=list(groom.hair_groups_materials)
        slot=slots[0] if slots else u.HairGroupsMaterial()
        slot.set_editor_property('material',u.load_asset(DREAM+'ForestSilk/M_Lhaeira_Silk'))
        groom.set_editor_property('hair_groups_materials',[slot]);assert E.save_loaded_asset(groom,False)
        import_hair(cache,groom)

def build():
    speech('Al','AlOffice/Performance/A_Al_Office')
    speech('Chuck','SensualPrime/Cast/A_Chuck_OnMic')
    path=DEST+'/M_Jay_IndoorFibers'
    pigment=u.load_asset(path) if E.does_asset_exist(path) else E.duplicate_asset(DREAM+'Grooms/CloudWind/M_CloudFeather',path)
    ramp=M.get_material_property_input_node(pigment,u.MaterialProperty.MP_ROUGHNESS)
    for node in M.get_inputs_for_material_expression(pigment,ramp):
        if isinstance(node,u.MaterialExpressionConstant):node.r=.43 if node.get_editor_property('material_expression_editor_y')<280 else .55
    M.get_material_property_input_node(pigment,u.MaterialProperty.MP_SPECULAR).r=.029
    M.recompile_material(pigment);assert E.save_loaded_asset(pigment,False)
    jay=import_hair('GR_Jay_CapTuck')
    slots=list(jay.hair_groups_materials);slot=slots[0] if slots else u.HairGroupsMaterial()
    slot.set_editor_property('material',pigment);jay.set_editor_property('hair_groups_materials',[slot]);assert E.save_loaded_asset(jay,False)
    import_hair('Jay_CapTuckMotion',jay)
    dancer_hair()
    owner_hair()
