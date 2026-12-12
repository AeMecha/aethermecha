"""Author the night meadow and a single timed swell at the flooded terraces."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import *
def meadow():
    for j in range(7):
        name='SM_MoonMeadow%02d'%j
        imp(name,'.fbx',vertex_colors=True)
    for name,lo,hi,emissive in [
        ('MoonGrass',(.014,.031,.035),(.095,.194,.162),.42),
        ('SeedSilk',(.064,.094,.083),(.34,.44,.36),.91),
        ('StarCorolla',(.095,.093,.207),(.56,.44,.79),1.33),
        ('Pollen',(.086,.065,.031),(.67,.415,.13),.96)]:
        m=plain('M_Meadow'+name)
        color=expr(m,u.MaterialExpressionVertexColor)
        clock=params(m);P=expr(m,u.MaterialExpressionWorldPosition)
        def shader(code):return custom(m,code,dict(P=P,T=clock,V=color))
        pigment=shader('float a=saturate(.27+.35*V.g+.23*V.b+.17*sin(.0021*P.x+.0015*P.y));return lerp(float3(%s),float3(%s),a)*(.46+.54*V.r);'%(','.join(map(str,lo)),','.join(map(str,hi))))
        prop(m,pigment,'BASE_COLOR')
        glow=expr(m,u.MaterialExpressionMultiply);ML.connect_material_expressions(pigment,'',glow,'A');ML.connect_material_expressions(scalar(m,emissive),'',glow,'B');prop(m,glow,'EMISSIVE_COLOR')
        prop(m,scalar(m,.64),'ROUGHNESS')
        prop(m,shader('''float phase=.0026*P.x+.0017*P.y-.77*T;
float broad=sin(phase-.53*V.r)+.48*sin(.46*phase+.0018*P.y-.14*T)+.16*sin(.005*P.y-1.08*T);
float bend=V.r*(6.2*broad+3.1);return float3(.77*bend,.63*bend,-.015*bend*bend);'''),'WORLD_POSITION_OFFSET');done(m)
def terraces():
    for n in ('SM_TerraceSwell','SM_TerraceRunoff'):imp(n,'.fbx')
    m=plain('M_TerraceSwell'); uv=expr(m,u.MaterialExpressionTextureCoordinate);t=params(m)
    params_={'UV':uv,'T':t}
    source=(SETS/'BeachNight/Authoring/noise.ush').read_text()+'''
float x=(UV.x-.5)*8000;float y=-4800+6400*UV.y;
float tau=T-272.55;
float front=-545+tau*455.+65.*sin(x*.0024)+27.*sin(x*.0057);
float across=smoothstep(3950,1850,abs(x));
float alive=smoothstep(-4.15,-2.45,tau)*(1.-smoothstep(1.3,4.1,tau));
float rag=F.fb(float2(x,y)*.0028+float2(-T*.048,T*.071));front+=185*(rag-.5);
float r=(y-front)/510.;float swell=exp(-r*r*(r>0?3.25:0.78))*across*alive;
float blade=sin(.013*x+.018*y-T*1.4)+.64*sin(.042*x-.017*y+T*1.7);
float mottled=F.fb(float2(x*.018,y*.029)+float2(-T*.18,T*.22));
float lace=F.fb(float2(x*.056,y*.085)+float2(-T*.31,T*.41));
float foam=smoothstep(.73,.98,swell+.11*(mottled-.5))*smoothstep(.39,.74,mottled+.25*lace+.085*blade);
float ridges=pow(saturate(.46+.37*sin(.037*y+.010*x-T*.82+4.*rag)+.18*sin(.031*x-.07*y+T)),4.);
float3 seaCol=lerp(float3(.0015,.005,.049),float3(.008,.024,.14),mottled)+ridges*float3(.010,.023,.065);
'''
    prop(m,custom(m,source+'return float3(0,0,swell*(433.+9.*blade));',params_),'WORLD_POSITION_OFFSET')
    pigment=custom(m,source+'return lerp(seaCol,float3(.20,.29,.39),.7*foam);',params_)
    prop(m,pigment,'BASE_COLOR')
    prop(m,custom(m,source+'return seaCol+foam*float3(.14,.21,.30);',params_),'EMISSIVE_COLOR')
    prop(m,scalar(m,.32),'ROUGHNESS');done(m)
    m=plain('M_TerraceRunoff');m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
    uv=expr(m,u.MaterialExpressionTextureCoordinate);t=params(m);p={'UV':uv,'T':t}
    flow='''
float bay=min(2.,floor(UV.x*3.));float x=frac(UV.x*3.);float z=saturate(UV.y);
float tau=T-272.68-.22*bay;float speed=tau-z*.41;
float wet=smoothstep(.05,.55,speed)*(1.-smoothstep(1.2,3.15+.4*sin(x*17.),speed));
float fibers=.5+.5*sin(x*94.+1.7*sin(x*32.+z*2.7-T*2.))*.72+.18*sin(x*164.+z*8.-T*8.);
float sheet=smoothstep(.01,.10,x)*(1.-smoothstep(.89,.99,x))*wet;
float droplets=sin(x*112.+z*3.)*.22+sin(z*32.+x*41.-T*9.)*.14;
'''
    prop(m,custom(m,flow+'return saturate(sheet*(1.+fibers*.52)-(.48+z*.49)+droplets*.43);',p),'OPACITY_MASK')
    prop(m,custom(m,flow+'return float3(.12,.23,.29)*(.53+fibers*.68)+smoothstep(.77,.93,fibers)*float3(.22,.29,.33);',p),'BASE_COLOR')
    prop(m,custom(m,flow+'return float3(.032,.075,.15)*(.56+fibers*.7);',p),'EMISSIVE_COLOR')
    prop(m,scalar(m,.29),'ROUGHNESS');done(m)
if __name__=='__main__':
    meadow();terraces();print('EBB_SCAPES_READY')
