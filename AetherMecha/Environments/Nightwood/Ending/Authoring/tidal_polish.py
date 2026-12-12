"""Ending-specific shaders, scanned cliff material and vocal track. Keep donor assets intact."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).parent))
from build_assets import *
from geography import NW,GROVE_X,GROVE_Y,GROVE_Z
def duplicate(path,name):
 p=B+'/Scenery/'+name
 return load(p) if E.does_asset_exist(p) else E.duplicate_asset(path,p)
def build():
 for name in ('SM_StormShelf','SM_CascadingVines','SM_SupportedStrand'):imp(name,'.fbx')
 skin=imp('T_TidalBodyVeins','.png')
 for suffix in ('Color','N','R'):
  t=imp('T_SaltFace_'+suffix,'.jpg')
  if suffix=='N':t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_NORMALMAP);t.set_editor_property('srgb',False)
  if suffix=='R':t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS);t.set_editor_property('srgb',False)
  save(t)
 m=plain('M_StormShelfRock');m.set_editor_property('tangent_space_normal',False)
 xyz=expr(m,u.MaterialExpressionWorldPosition);nor=expr(m,u.MaterialExpressionVertexNormalWS)
 # Use geometric screen derivatives for the pixel projection weights. The FBX does not need a UV seam.
 code='''float3 p=P-float3(625.,3100.,0.);float3 n=normalize(cross(ddy(P),ddx(P)));n*=dot(n,Eye)<0?-1:1;
 float3 w=pow(abs(n),4);w/=max(.001,w.x+w.y+w.z);
 float2 ux=float2(p.y*sign(n.x),-p.z)/230.,uy=float2(-p.x*sign(n.y),-p.z)/230.,uz=float2(p.x*sign(n.z),-p.y)/230.;
 float3 cx=Texture2DSample(Tex,TexSampler,ux).rgb,cy=Texture2DSample(Tex,TexSampler,uy).rgb,cz=Texture2DSample(Tex,TexSampler,uz).rgb;
 float3 color=cx*w.x+cy*w.y+cz*w.z;'''
 eye=expr(m,u.MaterialExpressionCameraVectorWS)
 for typ,propname,calc in [('Color','BASE_COLOR','return color*float3(.61,.67,.79);'),('R','ROUGHNESS','return .25+.60*color.r;'),('N','NORMAL','''cx=UnpackNormalMap(float4(cx,1));cy=UnpackNormalMap(float4(cy,1));cz=UnpackNormalMap(float4(cz,1));
 float3 detail=w.x*float3(0,sign(n.x)*cx.x,-cx.y)+w.y*float3(-sign(n.y)*cy.x,0,-cy.y)+w.z*float3(sign(n.z)*cz.x,-cz.y,0);
 return normalize(n+.62*detail);''')]:
  tex=expr(m,u.MaterialExpressionTextureObject,texture=load(B+'/Scenery/T_SaltFace_'+typ))
  prop(m,custom(m,code+calc,dict(P=xyz,Eye=eye,Tex=tex)),propname)
 done(m)
 for name,base,emissive in [('TidalVineRind',(.037,.014,.048),(.024,.002,.044)),('TidalVineLumen',(.18,.025,.32),(.82,.083,1.82))]:
  m=plain('M_'+name);prop(m,constant(m,base),'BASE_COLOR')
  p=custom(m,'float wave=.72+.28*sin(P.z*.026+P.y*.003+T*.74);return Color*wave;',dict(Color=constant(m,emissive),P=expr(m,u.MaterialExpressionWorldPosition),T=params(m)))
  prop(m,p,'EMISSIVE_COLOR');prop(m,scalar(m,.38),'ROUGHNESS');done(m)
 nw='/Game/AetherMecha/Environments/Nightwood/Materials/'
 pond=duplicate(nw+'M_NW_PondWater','M_StillwaterCoast');node=ML.get_material_property_input_node(pond,u.MaterialProperty.MP_EMISSIVE_COLOR)
 node.set_editor_property('code',(NW/'Authoring/pond_water.ush').read_text().replace('float2 p = Pos.xy;',f'float2 p = Pos.xy - float2({GROVE_X},{GROVE_Y});'));done(pond)
 src=load(nw+'MI_NW_ForestBed')
 veil=duplicate(src.parent.get_path_name(),'M_CoastalForestShroud')
 node=ML.get_material_property_input_node(veil,u.MaterialProperty.MP_OPACITY)
 sh=(NW/'Authoring/woodland_veil.ush').read_text().replace('float2 g = pos.xy',f'pos-=float3({GROVE_X},{GROVE_Y},{GROVE_Z});\n        float2 g = pos.xy')
 node.set_editor_property('code',sh);done(veil)
 mi=duplicate(src.get_path_name(),'MI_CoastalShroud');ML.set_material_instance_parent(mi,veil);ML.update_material_instance(mi);save(mi)
 sky=load(B+'/Scenery/M_BrokenSky');node=ML.get_material_property_input_node(sky,u.MaterialProperty.MP_EMISSIVE_COLOR);node.set_editor_property('code',(SETS/'BeachNight/Authoring/noise.ush').read_text()+(here/'sky.ush').read_text());done(sky)
 anim=load(B+'/Performance/A_Lhaeira_Littoral');model=load(B+'/Performance/SK_Lhaeira_MoonTide')
 names=list(map(str,model.get_all_morph_target_names()));ctrl=anim.controller;ctrl.open_bracket('Sing the isolated vocal performance',False)
 for k,vals in json.loads((ROOT/'Source/sung_vowels.json').read_text()).items():
  name=next(s for s in names if s.endswith('Fcl_MTH_'+k));id=u.AnimationCurveIdentifier();id.set_curve_identifier(name,u.RawCurveTrackTypes.RCT_FLOAT)
  keys=[u.RichCurveKey(time=f/24,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR) for f,v in enumerate(vals) if f in (0,len(vals)-1) or vals[f-1]!=v or vals[f+1]!=v]
  assert ctrl.set_curve_keys(id,keys,False)
 ctrl.close_bracket(False);save(anim)
 print('TIDAL_POLISH_ASSETS')
if __name__=='__main__':build()
