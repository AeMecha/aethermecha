"""Drop window circuits a few floors at a time, keeping reflection on the dead glass."""
def glazing(g):
    u,B,E,M,dream,load,save=[g[k] for k in ('u','B','E','M','dream','load','save')]
    def fork(src,name):
        path=B+'/'+name
        return load(path) if E.does_asset_exist(path) else E.duplicate_asset(src,path)
    master=fork(dream+'/Materials/M_DistrictGlazing','M_NightInterruptedGlazing')
    expr=M.get_material_property_input_node(master,u.MaterialProperty.MP_EMISSIVE_COLOR)
    # Rebuild from the original shader so repeated art passes remain deterministic.
    old=M.get_material_property_input_node(load(dream+'/Materials/M_DistrictGlazing'),u.MaterialProperty.MP_EMISSIVE_COLOR)
    code=old.get_editor_property('code')
    expr.set_editor_property('code',code.replace('return RGB*Power','''
float tier=floor(P.z/590.);
float breaker=Cut+0.14*fmod(abs(tier),4.)+.23*(1.-saturate((P.z+1400.)/2800.));
float loss=smoothstep(breaker,breaker+.102,T);
float attempt=.105*exp(-pow((T-breaker-.23)/.064,2.));
float remnant=.009+.026*step(.978,h);
float remaining=breaker-T;
float sputter=.58*exp(-pow((remaining-.79)/.083,2.))+.77*exp(-pow((remaining-.39)/.045,2.))+.46*exp(-pow((remaining-.19)/.033,2.));
float feed=lerp(1.-sputter,remnant,loss)+attempt;
return RGB*feed*Power'''))
    inputs=expr.get_editor_property('inputs')
    if not any(str(p.get_editor_property('input_name'))=='Cut' for p in inputs):
        cut=u.CustomInput();cut.set_editor_property('input_name','Cut');inputs.append(cut);expr.set_editor_property('inputs',inputs)
    def wire(pin,cl,**properties):
        sources=M.get_inputs_for_material_expression(master,expr)
        n=next((v for v in sources if isinstance(v,cl) and (cl!=u.MaterialExpressionCollectionParameter or v.get_editor_property('parameter_name')=='OnAirSeconds') and (cl!=u.MaterialExpressionScalarParameter or v.get_editor_property('parameter_name')=='WardBreaker')),None)
        if not n:n=M.create_material_expression(master,cl)
        for k,v in properties.items():n.set_editor_property(k,v)
        assert M.connect_material_expressions(n,'',expr,pin)
    wire('Cut',u.MaterialExpressionScalarParameter,parameter_name='WardBreaker',use_custom_primitive_data=True,primitive_data_index=0)
    wire('T',u.MaterialExpressionCollectionParameter,collection=g['mp'],parameter_name='OnAirSeconds')
    M.recompile_material(master);save(master)
    for name in ('RoomGlass','SleepGlass','ShopGlass','LiftGlass','FurnaceTrim'):
        mat=fork(dream+'/Materials/MI_'+name,'MI_NightOutage_'+name)
        M.set_material_instance_parent(mat,master);M.update_material_instance(mat);save(mat)
def circuit(row,index):
    if row==0:
        return {-3:-3.,-1:-3.,0:.80,2:12.65,3:17.8,4:26.33,5:26.99,7:-3.}.get(index)
    if row==1:
        return {-1:-3.,1:1.34,3:17.65,4:26.98,6:-3.}.get(index)
    if row==2 and index in (1,4,6):return -3.
    if row==4 and index in (0,2,5):return -3.
def connect(actor,when,g):
    if when is None:return
    comp=actor.static_mesh_component
    comp.set_default_custom_primitive_data_float(0,when)
    count=0
    for slot in comp.get_material_slot_names():
        key=str(slot)
        if key in ('RoomGlass','SleepGlass','ShopGlass','LiftGlass','FurnaceTrim'):
            comp.set_material(comp.get_material_index(slot),g['load'](g['B']+'/MI_NightOutage_'+key));count+=1
    if count:actor.tags=['NightTransit','WardOutage'];print('WARD CIRCUIT',actor.get_actor_label(),when,count)

