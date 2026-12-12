"""PBR shell, translucent-looking colony, surf-driven appendages and fossil ledges."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from tidal_polish import *
def node_param(m,name):
 return expr(m,u.MaterialExpressionCollectionParameter,collection=load(B+'/Scenery/MPC_ContactSand'),parameter_name=name)
def marine():
 for n in ['SM_BeddedPromontory','SM_PromontoryVines','SM_EmberCockle']:imp(n,'.fbx')
 m=plain('M_SaltGrass');p=expr(m,u.MaterialExpressionWorldPosition)
 noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
 tex=expr(m,u.MaterialExpressionTextureObject,texture=load(B+'/Scenery/T_SaltFace_Color'))
 prop(m,custom(m,noise+'''float turf=F.fb(P.xy*.008)+.22*F.fb(P.xy*.095);float mineral=Texture2DSample(Scan,ScanSampler,P.xy/216.).g;
 return lerp(float3(.105,.107,.109)*(.63+mineral),float3(.091,.103,.047)*(.47+.70*F.fb(P.xy*.37)),smoothstep(.28,.69,turf));''',dict(P=p,Scan=tex)),'BASE_COLOR');prop(m,scalar(m,.82),'ROUGHNESS');done(m)
 rock=load(B+'/Scenery/M_StormShelfRock');node=ML.get_material_property_input_node(rock,u.MaterialProperty.MP_BASE_COLOR)
 c=node.get_editor_property('code').split('return color*')[0].split('float bed=')[0]
 node.set_editor_property('code',c+'''float bed=sin(P.z*.112+P.y*.006+1.65*sin(P.y*.011)+.43*cos(P.x*.019));
 float softer=smoothstep(.31,.84,bed);float joint=smoothstep(.72,.95,cos(P.y*.084+1.40*sin(P.z*.008)));
 return color*lerp(float3(.55,.63,.73),float3(1.46,1.43,1.32),.47+.42*softer-.21*joint);''')
 # Grazing skylight on seaward planes reads the beds under the same night exposure.
 color=custom(rock,c+'''float layer=.6+.4*smoothstep(-.48,.85,sin(P.z*.112+P.y*.006+1.65*sin(P.y*.011)));
 return color*(.022+.12*saturate(dot(n,normalize(float3(-.74,.54,.38)))))*layer*float3(.58,.80,1.);''',dict(P=expr(rock,u.MaterialExpressionWorldPosition),Eye=expr(rock,u.MaterialExpressionCameraVectorWS),Tex=expr(rock,u.MaterialExpressionTextureObject,texture=load(B+'/Scenery/T_SaltFace_Color'))))
 prop(rock,color,'EMISSIVE_COLOR');done(rock)
 rocksrc='/Game/AetherMecha/Environments/Nightwood/Materials/'
 for n,to,opacity,hue in [('GroundMist','MI_StillwaterLow',.23,(.23,.074,.36)),('HighMist','MI_StillwaterHigh',.16,(.17,.076,.26))]:
  mi=duplicate(rocksrc+'MI_NW_'+n,to);ML.set_material_instance_scalar_parameter_value(mi,'MaximumOpacity',opacity);ML.set_material_instance_vector_parameter_value(mi,'MistColor',u.LinearColor(*hue,1));ML.update_material_instance(mi);save(mi)
 mi=load(B+'/Scenery/MI_CoastalShroud');ML.set_material_instance_vector_parameter_value(mi,'MistColor',u.LinearColor(.24,.081,.37,1));ML.set_material_instance_scalar_parameter_value(mi,'MaximumOpacity',.24);ML.update_material_instance(mi);save(mi)
 opts=[('Shell',(.071,.048,.073),.16,.37),('Nacre',(.24,.18,.24),.61,.24),('Ember',(.34,.071,.014),.26,.22),('Mercury',(.32,.36,.40),.93,.15),('Spark',(.70,.20,.027),.32,.15)]
 for name,col,metal,rough in opts:
  m=plain('M_Cockle'+name);prop(m,constant(m,col),'BASE_COLOR');prop(m,scalar(m,metal),'METALLIC');prop(m,scalar(m,rough),'ROUGHNESS')
  p=expr(m,u.MaterialExpressionWorldPosition);t=params(m);uv=expr(m,u.MaterialExpressionTextureCoordinate)
  if name in ('Ember','Spark'):
   pow='1.84' if name=='Ember' else '3.5'
   prop(m,custom(m,'float wave=.72+.22*sin(T*1.55+P.y*.024)+.06*sin(T*2.1);return float3(1.,.185,.014)*'+pow+'*wave;',dict(T=t,P=p)),'EMISSIVE_COLOR')
  elif name=='Mercury':
   prop(m,custom(m,'''float a=UV.y*6.28318;float s=saturate(UV.x);float wash=.043*(P.x+395.+.145*P.y)-.86*T+.9*sin(-.006*P.y+T*.12);
 float lag=wash-2.4*s;float bend=sin(lag)*.71+.35*sin(1.7*T+a-5*s);
 return pow(s,1.63)*float3(1.38*bend,.77*cos(lag+.7)+.28*sin(a+4*s-T*1.35),.72*sin(lag+.25)+.27*cos(a+5*s-1.5*T));''',dict(UV=uv,P=p,T=t)),'WORLD_POSITION_OFFSET')
   prop(m,custom(m,'''float f=pow(1.-abs(dot(normalize(N),normalize(E))),2.3);return float3(.018,.064,.081)*(.35+1.8*f)+float3(.31,.053,.008)*exp(-3.1*UV.x);''',dict(UV=uv,N=expr(m,u.MaterialExpressionPixelNormalWS),E=expr(m,u.MaterialExpressionCameraVectorWS))),'EMISSIVE_COLOR')
  elif name=='Nacre':
   prop(m,constant(m,(.094,.034,.017)),'EMISSIVE_COLOR')
  done(m)
 coll=make('MPC_ContactSand','Scenery',u.MaterialParameterCollection,u.MaterialParameterCollectionFactoryNew)
 if not coll.get_editor_property('vector_parameters'):
  vals=[]
  for name in ['LeftPad','RightPad','LastLeft','LastRight']:
   v=u.CollectionVectorParameter();v.set_editor_property('parameter_name',name);v.set_editor_property('default_value',u.LinearColor(-90000,-90000,0,0));vals.append(v)
  coll.set_editor_property('vector_parameters',vals);save(coll)
 water=load(B+'/Scenery/M_LivingSurf');old=ML.get_material_property_input_node(water,u.MaterialProperty.MP_EMISSIVE_COLOR)
 if isinstance(old,u.MaterialExpressionCustom) and 'pression' in old.code:old=next(x for x in ML.get_inputs_for_material_expression(water,old) if isinstance(x,u.MaterialExpressionAdd))
 n=custom(water,noise+(here/'swash_surface.ush').read_text(),dict(Surface=old,P=expr(water,u.MaterialExpressionWorldPosition),T=params(water),Cam=expr(water,u.MaterialExpressionCameraPositionWS),Cloud=expr(water,u.MaterialExpressionTextureObject,texture=load(B+'/Scenery/T_ShelfOverSea')),**{k:node_param(water,k) for k in ['LeftPad','RightPad','LastLeft','LastRight']}))
 prop(water,n,'EMISSIVE_COLOR');done(water)
 print('MARINE_SURF_READY')
if __name__=='__main__':marine()
