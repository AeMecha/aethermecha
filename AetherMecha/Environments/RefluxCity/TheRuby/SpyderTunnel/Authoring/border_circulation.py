"""Use Lock Nine's branching height field on the tunnel creature's own surfaces."""
from pathlib import Path
import sys,unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'SpyderEscape/Authoring'))
from relief_vessel_roots import ROOTS
E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary;P=u.MaterialProperty
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Border'
T=u.AssetToolsHelpers.get_asset_tools()

def clock():
    path=D+'/MPC_UnderworksVessels'
    if E.does_asset_exist(path):return E.load_asset(path)
    c=T.create_asset('MPC_UnderworksVessels',D,u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew())
    p=u.CollectionScalarParameter();p.set_editor_property('parameter_name','Seconds');c.set_editor_property('scalar_parameters',[p]);assert E.save_loaded_asset(c,False);return c

def install_material(src,part,light,stride):
    name=src.get_name()+'_'+part+'Roots';path=D+'/'+name
    if E.does_asset_exist(path):return E.load_asset(path)
    m=E.duplicate_asset(src.get_path_name().split('.')[0],path)
    def node(cls,**kw):
        n=M.create_material_expression(m,cls)
        for k,v in kw.items():n.set_editor_property(k,v)
        return n
    def custom(code,pins,d):
        ins=[]
        for key in pins:
            i=u.CustomInput();i.set_editor_property('input_name',key);ins.append(i)
        n=node(u.MaterialExpressionCustom,code=code,inputs=ins,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(d)))
        for k,a in pins.items():assert M.connect_material_expressions(a,'',n,k)
        return n
    def const(a):return node(u.MaterialExpressionConstant,r=a)
    def color(a):return node(u.MaterialExpressionConstant3Vector,constant=u.LinearColor(*a,1))
    def out(n,p):assert M.connect_material_property(n,'',p)
    def prior(p,n):return M.get_material_property_input_node(m,p) or n
    local=node(u.MaterialExpressionPreSkinnedPosition)
    coords=custom(f'return Q/{stride:.2f}+.5;',{'Q':local},3)
    roots=custom(ROOTS,{'Q':coords,'S':const(.39)},4)
    exp=node(u.MaterialExpressionVertexInterpolator);assert M.connect_material_expressions(coords,'',exp,'')
    bed=custom(ROOTS,{'Q':exp,'S':const(.39)},4)
    seconds=node(u.MaterialExpressionCollectionParameter,collection=clock(),parameter_name='Seconds')
    # In the reveal, the working eye is still the first feature to show.
    beat='float t=frac((Time-.063*abs(Q.z-.5))*1.2);float a=t-.225,b=t-.495;float p=.63+2.85*exp(-a*a/(a<0.?.0024:.0098))+1.2*exp(-b*b/(b<0.?.0021:.0068));'
    gain='(.14+.86*smoothstep(39.7,42.4,Time))' if part in ('Torso','Face') else '.7'
    orig=prior(P.MP_EMISSIVE_COLOR,color((0,0,0)))
    out(custom(beat+'return Old+float3(1.34,.19,.012)*G*'+gain+'*p*(R.z+.17*R.w+.06*R.y);',{'Q':exp,'Time':seconds,'Old':orig,'G':const(light),'R':bed},3),P.MP_EMISSIVE_COLOR)
    base=prior(P.MP_BASE_COLOR,color((.055,.035,.032)))
    out(custom('return lerp(B,B*.38+float3(.06,.012,.005)*(.45+R.x),.85*R.y);',{'R':bed,'B':base},3),P.MP_BASE_COLOR)
    rough=prior(P.MP_ROUGHNESS,const(.48))
    out(custom('return lerp(B,.22+.1*(1.-R.x),R.y);',{'R':bed,'B':rough},1),P.MP_ROUGHNESS)
    if part!='Feeler':
        prev=prior(P.MP_NORMAL,color((0,0,1)));size=.48 if part=='Face' else .82
        out(custom('float3 X=normalize(Parameters.TangentToWorld[0]),Y=normalize(Parameters.TangentToWorld[1]);float3 px=ddx(W),py=ddy(W);float2 x=float2(dot(px,X),dot(px,Y)),y=float2(dot(py,X),dot(py,Y));float d=x.x*y.y-x.y*y.x;float h=R.x*H;float2 s=float2(ddx(h)*y.y-ddy(h)*x.y,x.x*ddy(h)-y.x*ddx(h))*sign(d)/max(abs(d),.0001);return normalize(float3(N.xy-clamp(s,-1.2,1.2)*N.z,N.z));',{'N':prev,'R':bed,'W':node(u.MaterialExpressionWorldPosition),'H':const(size)},3),P.MP_NORMAL)
        orig=prior(P.MP_WORLD_POSITION_OFFSET,color((0,0,0)))
        out(custom('return O+N*R.x*H;',{'O':orig,'N':node(u.MaterialExpressionVertexNormalWS),'H':const(.7*size),'R':roots},3),P.MP_WORLD_POSITION_OFFSET)
    M.recompile_material(m);assert E.save_loaded_asset(m,False);return m

def stage(seq,actors,end):
    param=clock();title='Stalker circulation'
    for track in list(seq.find_tracks_by_type(u.MovieSceneMaterialParameterCollectionTrack)):
        if str(track.get_display_name())==title:seq.remove_track(track)
    track=seq.add_track(u.MovieSceneMaterialParameterCollectionTrack);track.set_display_name(title);track.set_editor_property('mpc',param)
    s=track.add_section();s.set_range(0,end);ticks=seq.get_tick_resolution()
    for n,value in [(0,0.),(end-1,(end-1)/24)]:
        s.add_scalar_parameter_key('Seconds',u.FrameNumber(round(n*ticks.numerator/ticks.denominator/24)),value,u.MovieSceneKeyInterpolation.LINEAR)
    gains={'Ash':.68,'Hide':.84,'Plate':.48,'Cable':.23,'Tendon':.70,'Suture':.50,'Gum':.32,'Gingiva':.29}
    count=0
    for key,part,stride in [('Crimstalker | cranium','Face',28),('Crimstalker | jaw','Face',28),('Crimstalker | ribcage','Torso',135),('Colony | liquid mercury feelers','Feeler',59)]:
        o=actors[key];c=o.static_mesh_component if isinstance(o,u.StaticMeshActor) else o.get_geometry_cache_component()
        c.modify()
        for i in range(c.get_num_materials()):
            old=c.get_material(i)
            if not old:continue
            name=old.get_name()
            if name.endswith('Roots'):count+=1;continue
            suffix=name.split('_')[-1]
            if suffix in gains or part=='Feeler':
                c.set_material(i,install_material(old,part,gains.get(suffix,.31),stride));count+=1
    assert count>=12,count;print('UNDERWORKS ROOT SLOTS',count)

