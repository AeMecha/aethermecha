"""Read the project's two source VRMs, including their per-primitive skins and sparse expressions."""
import json,struct
from pathlib import Path
import numpy as np
class Model:
 def __init__(self,who):
  src=Path(__file__).resolve().parents[2]/'VRoidCast'/who/(who+'.vrm')
  b=src.read_bytes();n=struct.unpack_from('<I',b,12)[0];self.g=json.loads(b[20:20+n]);self.buf=b[28+n:]
 def view(self,i):
  a=self.g['bufferViews'][i];start=a.get('byteOffset',0);return self.buf[start:start+a['byteLength']]
 def acc(self,i):
  a=self.g['accessors'][i];w={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];typ={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  def read(v,t,w,n):return np.frombuffer(self.view(v['bufferView']),dtype=t,count=w*n,offset=v.get('byteOffset',0)).reshape(n,w)
  r=read(a,typ,w,a['count']).copy() if 'bufferView' in a else np.zeros((a['count'],w),dtype=typ)
  if 'sparse' in a:
   s=a['sparse'];v=s['indices'];ix=read(v,{5121:'u1',5123:'<u2',5125:'<u4'}[v['componentType']],1,s['count']).ravel();r[ix]=read(s['values'],typ,w,s['count'])
  return r
 def image(self,i):
  tex=self.g['materials'][i]['pbrMetallicRoughness']['baseColorTexture']['index'];return self.view(self.g['images'][self.g['textures'][tex]['source']]['bufferView'])
def xyz(v):return v[:,[0,2,1]]*[1,-1,1]
