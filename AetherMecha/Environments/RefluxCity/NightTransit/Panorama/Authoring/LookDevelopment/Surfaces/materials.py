"""Fitted industrial finishes using the production iron and concrete color, roughness and normal images."""
import unreal as u
import build_looks as b
from review_views import BASE, FOLDER
M=b.M
P=b.PROP
F=FOLDER+'/Materials'
Q='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_'
UV2=u.CustomMaterialOutputType.CMOT_FLOAT2


def build_master():
    m=b.asset(F,'M_MaintainedSurface',u.Material,u.MaterialFactoryNew)
    M.delete_all_material_expressions(m)
    def scalar(n,v,x,y):return b.expr(m,u.MaterialExpressionScalarParameter,x,y,parameter_name=n,default_value=v)
    def tint(n,color,y):return b.expr(m,u.MaterialExpressionVectorParameter,-500,y,parameter_name=n,default_value=b.COLOR(*color,1))
    uv=b.expr(m,u.MaterialExpressionTextureCoordinate,-1450,-250)
    sheet=b.expr(m,u.MaterialExpressionTextureCoordinate,-1450,150,coordinate_index=1)
    freq=scalar('Detail repetition',1.,-1450,-130)
    texuv=b.custom(m,'return UV*Rate;',UV2,-1150,-250,UV=uv,Rate=freq)
    def sample(param,kind,typ,coord,x,y):
        tex=b.expr(m,u.MaterialExpressionTextureSampleParameter2D,x,y,parameter_name=param,texture=u.load_asset(Q+'Iron'+kind),sampler_type=typ)
        assert M.connect_material_expressions(coord,'',tex,'UVs')
        return tex
    color=sample('Surface color','Color',u.MaterialSamplerType.SAMPLERTYPE_COLOR,texuv,-920,-480)
    rough=sample('Surface roughness','Rough',u.MaterialSamplerType.SAMPLERTYPE_MASKS,texuv,-920,-250)
    norm=sample('Surface normal','Normal',u.MaterialSamplerType.SAMPLERTYPE_NORMAL,texuv,-920,800)
    flowuv=b.custom(m,'return UV*float2(.24,.067)+float2(.32,.11);',UV2,-1190,100,UV=uv)
    weather=sample('Runoff source','Rough',u.MaterialSamplerType.SAMPLERTYPE_MASKS,flowuv,-940,120)
    grime=b.custom(m,"""
float2 d=min(saturate(Chart),1.-saturate(Chart));
float end=exp(-d.y*12.);
float rim=exp(-min(d.x,d.y)*48.);
float oxide=saturate((Weather.r-.46)*2.);
return saturate((.16+.65*end)*oxide+rim*.19);
""",b.SCALAR,-530,20,Chart=sheet,Weather=weather)
    base=tint('Coating',(.07,.09,.10),-610)
    surface=b.custom(m,"""
float lum=dot(Source.rgb,float3(.32,.52,.16));
float textureValue=clamp(log2(max(lum,.003)/.14),-2.0,1.65);
return max(.001,Paint.rgb*(1.+textureValue*Strength)*(1.-Grime*GrimeLevel));
""",b.RGB,40,-530,Paint=base,Source=color,Strength=scalar('Color variation',.27,-470,-390),Grime=grime,GrimeLevel=scalar('Weathering',.40,-460,-270))
    def attach(node,key):assert M.connect_material_property(node,'',key)
    attach(surface,P.MP_BASE_COLOR)
    attach(b.custom(m,'return saturate(Range.r+Range.g*saturate((Rough.r-.32)*1.45)+Grime*Range.b);',b.SCALAR,20,50,
                    Range=tint('Finish range',(.28,.36,.11),170),Rough=rough,Grime=grime),P.MP_ROUGHNESS)
    attach(b.custom(m,'return saturate(Core*(1.-Grime*Loss));',b.SCALAR,20,260,
                    Core=scalar('Bare metal',0.,-510,345),Loss=scalar('Oxidation',.1,-510,450),Grime=grime),P.MP_METALLIC)
    attach(scalar('Anisotropy',0.,-210,590),P.MP_ANISOTROPY)
    attach(scalar('Specular',.45,-210,695),P.MP_SPECULAR)
    attach(b.custom(m,'return normalize(float3(N.xy*Scale,N.z));',b.RGB,-60,920,N=norm,Scale=scalar('Relief',.8,-525,990)),P.MP_NORMAL)
    attach(b.custom(m,'float2 d=min(saturate(Chart),1.-saturate(Chart));return 1.-.17*exp(-min(d.x,d.y)*70.);',b.SCALAR,-60,1140,Chart=sheet),P.MP_AMBIENT_OCCLUSION)
    M.recompile_material(m);b.save(m)
    return m


# Linear reflectance, exposed-metal fraction, roughness floor/spread, texture
# contrast, physical detail frequency, anisotropy, normal amplitude.
FINISH={
    'AgedPaint':((.047,.073,.080),0,.34,.37,.26,.46,.0,.85),
    'TankPlate':((.155,.177,.186),.58,.34,.26,.115,.30,.15,1.15),
    'DarkPlate':((.105,.134,.143),.52,.36,.26,.15,.30,.11,1.10),
    'ReplacedPlate':((.180,.208,.213),.70,.32,.22,.095,.40,.28,.70),
    'BrushedMetal':((.35,.39,.40),.95,.24,.30,.19,1.26,.48,.48),
    'Oxidized':((.105,.073,.052),.48,.40,.39,.38,.57,.06,1.25),
    'Concrete':((.122,.125,.121),0,.62,.30,.30,.79,0,1.5),
    'OldRoof':((.102,.114,.120),.68,.38,.25,.17,.48,.16,.90),
    'DarkRoof':((.080,.091,.098),.62,.40,.24,.16,.48,.13,1.0),
    'RoofRepair':((.166,.172,.162),.76,.33,.24,.12,.60,.23,.72),
    'Gasket':((.009,.012,.014),0,.56,.25,.13,.95,0,.28),
    'Ceramic':((.135,.158,.151),0,.30,.22,.10,1.18,0,.25),
    'Flashing':((.122,.136,.129),.77,.21,.43,.28,.59,.20,.73),
    'RailPaint':((.012,.028,.035),0,.40,.25,.20,1.07,0,.55),
    'RailSteel':((.087,.103,.109),.90,.31,.29,.21,1.05,.34,.70),
    'RunningGear':((.040,.044,.040),.79,.45,.31,.32,.84,.10,1.0),
    'DoorInfill':((.043,.054,.055),.35,.36,.28,.23,.75,.12,.68),
    'RoofCrown':((.033,.052,.059),.50,.37,.31,.22,.66,.19,.74),
}
def build():
    master=build_master();mats={}
    for name,(tint,metal,low,span,variance,scale,aniso,relief) in FINISH.items():
        mi=b.asset(F,'MI_'+name,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew);M.set_material_instance_parent(mi,master)
        for key,v in [('Coating',tint),('Finish range',(low,span,.10))]:
            M.set_material_instance_vector_parameter_value(mi,key,b.COLOR(*v,1.))
        for key,v in [('Bare metal',metal),('Oxidation',.57 if name=='Oxidized' else .15),('Detail repetition',scale),
                      ('Relief',relief),('Color variation',variance),('Weathering',.30 if name in ('ReplacedPlate','RoofRepair','TankPlate') else .39),('Anisotropy',aniso),('Specular',.28 if name in ('RailPaint','Gasket') else .46)]:
            M.set_material_instance_scalar_parameter_value(mi,key,v)
        for key,kind in [('Surface color','Color'),('Surface roughness','Rough'),('Surface normal','Normal')]:
            M.set_material_instance_texture_parameter_value(mi,key,u.load_asset(Q+('Concrete' if name in ('Concrete','Ceramic','Gasket') else 'Iron')+kind))
        M.update_material_instance(mi);b.save(mi);mats[name]=mi
    # Keep the existing per-pixel transparent transit glazing and the visible cabin behind it.
    glass=b.dup(b.P.rsplit('/',1)[0]+'/M_NightCarWindow',F+'/M_TransitLaminate')
    M.get_material_property_input_node(glass,P.MP_BASE_COLOR).constant=b.COLOR(.024,.055,.065,1.)
    M.get_material_property_input_node(glass,P.MP_ROUGHNESS).r=.126
    M.get_material_property_input_node(glass,P.MP_SPECULAR).r=.48
    op=M.get_material_property_input_node(glass,P.MP_OPACITY)
    op.set_editor_property('const_a',.16);op.set_editor_property('const_b',.43)
    M.recompile_material(glass);b.save(glass)
    mats['Laminate']=b.asset(F,'MI_TransitLaminate',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
    M.set_material_instance_parent(mats['Laminate'],glass);M.update_material_instance(mats['Laminate']);b.save(mats['Laminate'])
    # Lit room patterns are set behind the existing recess. Separate their response from the metal jambs.
    bfolder=BASE.replace('B_Ethereal_Refined','B_Ethereal')
    m=b.dup(bfolder+'/M_LeasedGlass',F+'/M_ClerestoryGlass')
    old=b.M.get_material_property_input_node(b.E.load_asset(bfolder+'/M_LeasedGlass'),P.MP_EMISSIVE_COLOR).get_editor_property('code')
    n=M.get_material_property_input_node(m,P.MP_EMISSIVE_COLOR)
    n.set_editor_property('code',old.replace('(room*lumen*0.370)','(room*lumen*0.47)'))
    M.get_material_property_input_node(m,P.MP_BASE_COLOR).constant=b.COLOR(.014,.038,.040,1)
    M.recompile_material(m);b.save(m)
    mats['Clerestory']=b.asset(F,'MI_ClerestoryGlass',u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew)
    M.set_material_instance_parent(mats['Clerestory'],m);M.update_material_instance(mats['Clerestory']);b.save(mats['Clerestory'])
    return mats
