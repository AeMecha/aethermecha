"""A double contraction in the revenants' existing orange vessels, timed to the master edit."""
import unreal as u
import relief_visual_refinements as r
from relief_vessels import FOLDER, FIELD

E = r.E
M = u.MaterialEditingLibrary
ROW = 'Woman creature heartbeat'
CLOCK = FOLDER + '/MPC_RevenantCirculation'
HEART_FIELD = FIELD.replace('return float3(max(main', '''
// The second contraction is weaker. The brief transit delay carries it out along each branch.
float timeInBeat = frac((Seconds - .065*abs(z) - .033*abs(trunk) + .09*Phase) * 1.2);
float a = timeInBeat - .225;
float b = timeInBeat - .495;
float first = exp(-a*a/(a<0. ? .0024 : .0098));
float second = exp(-b*b/(b<0. ? .0021 : .0068));
float contraction = first+.58*second;
float signal = (1.45 + 5.85*contraction)*broken;
float tip=(1.-smoothstep(.011,.029+aa*.3,abs(small)))*smoothstep(.35,.57,off)*(1.-smoothstep(.76,.93,off));
float lit = max(main, max(.87*twig,.61*tip));
if (Enabled>.5) return float3(lit*signal, mainHalo*signal, max(main,.80*twig));
return float3(max(main''')

def clock_asset():
    if E.does_asset_exist(CLOCK):
        return r.asset(CLOCK)
    clock=r.T.create_asset('MPC_RevenantCirculation',FOLDER,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
    params=[]
    for name in ('MasterSeconds','Enabled'):
        p=u.CollectionScalarParameter()
        p.set_editor_property('parameter_name',name)
        p.set_editor_property('default_value',0.)
        params.append(p)
    clock.set_editor_property('scalar_parameters',params)
    assert E.save_loaded_asset(clock,False)
    return clock

def adjust(original,clock):
    path=original.get_path_name().split('.')[0]+'_Heartbeat'
    if E.does_asset_exist(path):
        return r.asset(path)
    mat=E.duplicate_asset(original.get_path_name().split('.')[0],path)
    add=M.get_material_property_input_node(mat,u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert str(add.get_editor_property('desc'))=='Nanobot vessels plus original light'
    def inputs(node):
        return M.get_inputs_for_material_expression(mat,node)
    emission=next(n for n in inputs(add) if isinstance(n,u.MaterialExpressionCustom) and 'V.x*float3' in n.get_editor_property('code'))
    field=next(n for n in inputs(emission) if isinstance(n,u.MaterialExpressionCustom) and 'float3 p=P-.5' in n.get_editor_property('code'))
    def pin(node,name,exp):
        pins=list(node.get_editor_property('inputs'))
        p=u.CustomInput()
        p.set_editor_property('input_name',name)
        node.set_editor_property('inputs',pins+[p])
        assert M.connect_material_expressions(exp,'',node,name)
    def param(name):
        p=M.create_material_expression(mat,u.MaterialExpressionCollectionParameter)
        p.set_editor_property('collection',clock)
        p.set_editor_property('parameter_name',name)
        return p
    toggle=param('Enabled')
    pin(field,'Seconds',param('MasterSeconds'))
    pin(field,'Enabled',toggle)
    field.set_editor_property('code',HEART_FIELD)
    pin(emission,'Enabled',toggle)
    color=emission.get_editor_property('code')
    # The final grille is several stops darker than the switchboard. Light only the vessel bed.
    grille='Window' in mat.get_name()
    gain='2.35' if grille else '1.45'
    emission.set_editor_property('code',
        'if(Enabled>.5) return G*'+gain+'*(V.x*float3(2.9,.67,.024)+V.y*float3(.29,.037,.002));\n'+color)
    M.recompile_material(mat)
    assert E.save_loaded_asset(mat,False)
    return mat

def install(seq):
    clock=clock_asset()
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    changed={}
    seen=set()
    for binding in seq.get_possessables():
        tracks=binding.find_tracks_by_type(u.MovieScenePrimitiveMaterialTrack)
        if not tracks:continue
        objects=seq.locate_bound_objects(binding,world)
        if not objects:continue
        label=objects[0].get_owner().get_actor_label()
        if not label.startswith(('Lock Nine standalone | crawler ','Lock Nine standalone | inspection subject | ')):
            continue
        for tr in tracks:
            for s in tr.get_sections():
                keys=s.get_all_channels()[0].get_keys()
                for k in keys:
                    current=k.get_value()
                    if not current:continue
                    name=current.get_name()
                    if name.endswith('_Heartbeat'):
                        seen.add(label)
                    elif name.startswith(('M_Rail_Pale','M_Rail_Window','M_Rail_Revenant')) and name.endswith('Veins'):
                        if name not in changed:changed[name]=adjust(current,clock)
                        k.set_value(changed[name])
                        seen.add(label)
    assert any('inspection subject | Portrait' in s for s in seen) and sum(s.endswith('Dermis') for s in seen)==8,seen
    for tr in seq.find_tracks_by_type(u.MovieSceneMaterialParameterCollectionTrack):
        if str(tr.get_display_name())==ROW:seq.remove_track(tr)
    tr=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack)
    tr.set_display_name(ROW)
    tr.set_editor_property('mpc',clock)
    sec=r.section(tr,(0,r.FRAMES))
    resolution=seq.get_tick_resolution()
    for name,f,value in [('Enabled',0,1.),('MasterSeconds',0,0.),('MasterSeconds',r.FRAMES-1,(r.FRAMES-1)/24.)]:
        ticks=round(f*resolution.numerator/(24*resolution.denominator))
        sec.add_scalar_parameter_key(name,u.FrameNumber(ticks),value,u.MovieSceneKeyInterpolation.LINEAR)
    assert E.save_loaded_asset(seq,False)
    print('HEARTBEAT',len(seen),'surfaces,',len(changed),'materials')

