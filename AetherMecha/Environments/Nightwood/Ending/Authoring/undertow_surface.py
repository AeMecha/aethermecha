"""Update the arch, the flooded skyline, the shell plating and the storm water in the credits set."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from marine_detail import *
sc=B+'/Scenery/'
for name in ('SM_BeddedPromontory','SM_PromontoryVines','SM_EmberCockle'):
    task=u.AssetImportTask()
    task.filename=str(ROOT/'Source'/(name+'.fbx'));task.destination_path=B+'/Scenery'
    task.destination_name=name;task.automated=True;task.save=True;task.replace_existing=True;task.replace_existing_settings=False
    AT.import_asset_tasks([task])
for name in ('LiftCore','Terraces','SplitPylon'):imp('SM_Drowned'+name,'.fbx')
shell=load(sc+'SM_EmberCockle')
print('COCKLE_SLOTS',[str(s.material_slot_name) for s in shell.static_materials])
assert len(shell.static_materials)>=6
noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
for name,metal,rough in [('Carapace',.91,.23),('Ember',.73,.17)]:
    m=plain('M_Cockle'+name);col=(.18,.12,.073) if name=='Carapace' else (.43,.13,.034)
    prop(m,constant(m,col),'BASE_COLOR');prop(m,scalar(m,metal),'METALLIC');prop(m,scalar(m,rough),'ROUGHNESS')
    code="""float3 n=normalize(N),v=normalize(E);float3 r=reflect(-v,n);
    float edge=pow(1.-saturate(abs(dot(n,v))),2.1);
    float strip=exp(-pow((r.z-.43+.16*r.y)/.092,2));
    float lip=exp(-pow((r.y+.24)/.074,2));
    float machining=.93+.07*cos(P.y*24.+2.*sin(P.x*8.));
    """
    if name=='Carapace':code+="return machining*(float3(.029,.038,.049)+edge*float3(.14,.12,.099)+strip*float3(.68,.73,.76)+lip*float3(.39,.18,.043));"
    else:code+="float seam=.33+.67*smoothstep(.15,.91,.5+.5*sin(1.6*T+P.z*.94+P.y*.32));return float3(.65,.093,.009)*seam+float3(.68,.57,.40)*strip+float3(.23,.09,.021)*edge;"
    prop(m,custom(m,code,dict(P=expr(m,u.MaterialExpressionWorldPosition),N=expr(m,u.MaterialExpressionPixelNormalWS),E=expr(m,u.MaterialExpressionCameraVectorWS),T=params(m))),'EMISSIVE_COLOR');done(m)
for name,metal,rough in [('SaltConcrete',.035,.88),('SaltRebar',.72,.77)]:
    m=plain('M_'+name);args=dict(P=expr(m,u.MaterialExpressionWorldPosition),N=expr(m,u.MaterialExpressionPixelNormalWS),T=params(m))
    code=noise+"""float3 normal=normalize(N);float2 wall=float2(P.x+P.y,-P.z);
    float salt=F.fb(wall*.0027);float streak=F.fb(wall*float2(.037,.00087));
    float pits=F.fb(wall*.12);float wet=1.-smoothstep(20,163,P.z);
    float3 stone=lerp(float3(.067,.071,.080),float3(.25,.27,.27),saturate(.61*salt+.51*streak+.16*pits));
    stone*=1.-.57*wet;"""
    prop(m,custom(m,code+('return stone;' if metal<.1 else 'return float3(.123,.052,.027)*(.4+.6*salt);'),args),'BASE_COLOR')
    prop(m,scalar(m,metal),'METALLIC');prop(m,scalar(m,rough),'ROUGHNESS')
    # Back-scattered light, timed to the same five existing offshore lightning events.
    prop(m,custom(m,code+"""float pulse=0.;float times[5]={223.75,236.82,247.22,267.10,282.9601};
    [unroll]for(int i=0;i<5;i++){float tau=T-times[i];pulse+=exp(-abs(tau)*8.)+.55*exp(-abs(tau-.145)*12.);}
    return stone*float3(.33,.49,.74)*(.18+.41*saturate(dot(normal,normalize(float3(-.71,.26,.67))))+.32*pulse);""",args),'EMISSIVE_COLOR');done(m)
# Read back the donor fog coloration and density so further changes do not affect the original map.
for donor,name in [('GroundMist','MI_StillwaterLow'),('HighMist','MI_StillwaterHigh'),('ForestBed','MI_CoastalShroud')]:
    src=load('/Game/AetherMecha/Environments/Nightwood/Materials/MI_NW_'+donor)
    mi=load(sc+name)
    for k in ('Frequency','MaximumOpacity','Extinction'):
        ML.set_material_instance_scalar_parameter_value(mi,k,ML.get_material_instance_scalar_parameter_value(src,k))
    ML.set_material_instance_vector_parameter_value(mi,'MistColor',ML.get_material_instance_vector_parameter_value(src,'MistColor'));ML.update_material_instance(mi);save(mi)
water=load(sc+'M_LivingSurf')
node=ML.get_material_property_input_node(water,u.MaterialProperty.MP_EMISSIVE_COLOR)
assert 'LeftPad' in node.get_editor_property('code')
node.set_editor_property('code',noise+(here/'swash_surface.ush').read_text())
wpo=ML.get_material_property_input_node(water,u.MaterialProperty.MP_WORLD_POSITION_OFFSET)
wcode=(SETS/'BeachNight/Authoring/displacement.ush').read_text().replace('return float3','float3 oldWave=float3')
wpo.set_editor_property('code',wcode+'''
float shelf=smoothstep(215.,217.,Clock)*(1.-smoothstep(292.,294.,Clock));
float mixed=9.2*sin(.0093*P.x+.005*P.y-.43*Clock)+3.1*sin(.017*P.x-.0103*P.y-.61*Clock);
float roll=mixed*depth*(1.-smoothstep(3200.,7600.,-d));
return lerp(oldWave,float3(0,0,roll),shelf*smoothstep(32.,140.,-d));''')
done(water)
print('UNDERTOW_SURF_READY')
