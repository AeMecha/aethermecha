"""Local optical materials for the six independent Lock Nine finishing layers."""
from pathlib import Path
import unreal as u

def build(folder):
    source = Path(__file__).with_name('relief_overrun_import.py')
    lib = {'__file__': str(source)}
    exec(source.read_text().split("tex=imp(")[0], lib)
    lib['dst'] = folder
    make,node,custom,out,scalar,color,save = (lib[k] for k in ('make','node','custom','out','scalar','color','save'))
    for name in ('GateLens','GateReflection','AisleMist','PressureDust','SeamHeat','RipplingSurface','BeadedWater','BloodOnConcrete'):
        mat = make(name)
        lib['mat'] = mat
        mat.set_editor_property('two_sided',True)
        uv = node(u.MaterialExpressionTextureCoordinate)
        time = node(u.MaterialExpressionTime)
        if name=='GateLens':
            out(color((.035,.14,.16)),'BASE_COLOR')
            out(color((.26,2.8,2.45)),'EMISSIVE_COLOR');out(scalar(.24),'ROUGHNESS')
        elif name=='BloodOnConcrete':
            mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
            mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
            mat.set_editor_property('screen_space_reflections',True)
            s="""float2 p=U*2.-1.;
float warp=.059*sin(8.*p.y+1.8*sin(p.x*5.1))+.025*sin(27.*p.y+2.*p.x);
float l=length(float2((p.x+warp+.14*sin(3.7*p.y))*(1.16+.41*sin(4.4*p.y)),p.y));
float side=length((p-float2(.38,.16+warp))*float2(2.5,1.65));
float edge=(1.-min(l*1.22,side*1.72))+.034*sin(39.*p.x+.6*sin(21.*p.y));
float vein=.5+.5*sin(15.*p.x+3.7*sin(3.5*p.y)+6.*p.y);
float wet=smoothstep(-.045,.42,edge);"""
            pin={'U':uv}
            out(custom(s+'return smoothstep(-.03,.055,edge)*(.74+.22*wet);',pin,1),'OPACITY')
            out(custom(s+'return lerp(float3(.23,.011,.021),float3(.064,.0018,.0055),wet)*(.75+.37*vein);',pin),'BASE_COLOR')
            out(custom(s+'return float3(.029,.0007,.0019)*(.28+.72*wet);',pin),'EMISSIVE_COLOR')
            out(custom(s+'return .16+.11*vein+.13*(1.-wet);',pin,1),'ROUGHNESS')
            out(custom(s+'return normalize(float3(.045*cos(15.*p.x+6.*p.y),.029*sin(13.*p.y),1.));',pin),'NORMAL')
            out(scalar(.57),'SPECULAR')

        elif name=='BeadedWater':
            fres=node(u.MaterialExpressionFresnel)
            out(color((.011,.018,.021)),'BASE_COLOR');out(scalar(.12),'ROUGHNESS')
            out(custom('return float3(.047,.073,.085)*(.09+E*1.65);',{'E':fres}),'EMISSIVE_COLOR')
            out(scalar(.55),'METALLIC')
        else:
            mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
            mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
            pins={'U':uv,'T':time}
            noise="""float2 p=U*2.-1.; float2 n=p*float2(4.8,2.5)+float2(.20*T,-.12*T);
float fb=0.;float wt=.55;for(int j=0;j<4;j++){float2 a=floor(n),b=frac(n);b=b*b*(3.-2.*b);
float4 k=frac(sin(dot(a,float2(127.1,311.7))+float4(0.,127.1,311.7,438.8))*43758.5453);
fb+=wt*lerp(lerp(k.x,k.y,b.x),lerp(k.z,k.w,b.x),b.y);n=n*2.04+8.3;wt*=.5;}
float edge=saturate(1.-dot(p,p));"""
            if name=='GateReflection':
                mask=noise+"""float x=p.x+.10*sin(p.y*43.+T)+.12*(fb-.5);
float stripe=exp(-pow((x-.27)/.19,2.))+exp(-pow((x+.27)/.15,2.));
return .40*stripe*edge*smoothstep(.30,.85,fb+.24*sin(p.y*79.+T));"""
                rgb=(.067,.65,.56)
            elif name=='AisleMist':
                mask=noise+'return .32*edge*edge*smoothstep(.22,.81,fb);'
                rgb=(.18,.23,.24)
            elif name=='PressureDust':
                mask=noise+'return .69*edge*smoothstep(.23,.78,fb+.12*p.y);'
                rgb=(.23,.17,.112)
            elif name=='SeamHeat':
                mask=noise+"""float neck=p.y+.18*sin(p.x*6.)+.16*(fb-.5);
float hot=exp(-abs(neck)*16.)+.25*exp(-abs(neck-.17*sin(8.*p.x))*17.);return hot*edge*(.3+.7*fb);"""
                rgb=(2.9,.38,.025)
            else:
                mat.set_editor_property('refraction_method',u.RefractionMode.RM_2D_OFFSET)
                ring='float r=length(p*float2(.91,1.03));float lip=cos(31.*r)*exp(-pow((r-.70)/.18,2.))*edge;'
                out(custom(noise+ring+'return .0023*lip*p;',pins,2),'REFRACTION')
                mask=noise+ring+'return abs(lip)*(.34+.48*fb);'
                rgb=(.27,.35,.37)
            out(custom(mask,pins,1),'OPACITY');out(color(rgb),'EMISSIVE_COLOR')
        save(mat)

