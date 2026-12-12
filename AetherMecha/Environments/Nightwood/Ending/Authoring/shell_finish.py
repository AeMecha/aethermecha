"""Wet shell lacquer, patterned nacre and transmitted amber light inside the mantle."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from marine_detail import *
def finish():
 for slot in ('Shell','Nacre','Ember','Mercury','Spark'):
  m=load(B+'/Scenery/M_Cockle'+slot)
  args=dict(P=expr(m,u.MaterialExpressionWorldPosition),N=expr(m,u.MaterialExpressionPixelNormalWS),Eye=expr(m,u.MaterialExpressionCameraVectorWS),T=params(m))
  header='''float3 n=normalize(N);float3 e=normalize(Eye);float3 r=reflect(-e,n);
 float fr=pow(1.-abs(dot(e,n)),2.1);
 float wrap=.30+.70*saturate(dot(n,normalize(float3(.21,-.47,.84))));
 float strip=exp(-pow((r.z-.48)/.115,2))*(.56+.44*sin(r.x*3.5+.7));
 float fine=.5+.5*sin(8.1*P.x+4.4*P.y+1.35*sin(P.z*5.8));
 float wet=.5+.5*cos(1.7*P.z+1.3*P.x+sin(3.2*P.y));
 '''
  if slot=='Shell':code='return float3(.12,.147,.158)*wrap*(.66+.34*fine)+float3(.28,.38,.43)*strip+.035*fr;'
  elif slot=='Nacre':code='return lerp(float3(.115,.074,.084),float3(.17,.235,.26),fine*.35+.55*fr)*(.50+wrap*.65)+float3(.27,.37,.43)*strip+float3(.075,.036,.012)*(1.-fr);'
  elif slot=='Ember':code='float cap=.29+.71*wrap;float lobes=.65+.35*smoothstep(.26,.86,wet);return float3(1.0,.203,.019)*cap*lobes*(1.02+.16*sin(1.5*T+P.y*.02))+float3(.31,.26,.19)*strip;'
  elif slot=='Mercury':code='return float3(.024,.051,.070)*wrap+float3(.55,.66,.72)*strip+float3(.074,.16,.19)*fr+float3(.13,.043,.011)*(1-fr)*wet;'
  else:code='return float3(2.65,.82,.09)*(.68+.32*wrap);'
  prop(m,custom(m,header+code,args),'EMISSIVE_COLOR');done(m)
 print('WET_SHELL_SHADING')
if __name__=='__main__':finish()
