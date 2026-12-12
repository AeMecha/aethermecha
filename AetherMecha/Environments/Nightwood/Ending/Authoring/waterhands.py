"""Project the keyed palms onto the tide in world space for the insert and its light wake."""
from contact import *
def palm_and_fingers(i,side):
 name='J_Bip_'+side+'_'
 def fk(b):
  par,local,world=ref[b];row=struct.unpack_from('<7f',rows[b],i*28) if b in rows else local
  if par not in ref:return world[:3],world[3:]
  pos,quat=fk(par)
  return [v+100*d for v,d in zip(pos,vv(quat,row[:3]))],mul(quat,row[3:])
 return [fk(name+b)[0] for b in ('Hand','Middle2','Middle3_end')]
def place(f,p):
 x,y,z,heading,roll,pitch=body(f)
 # Unreal Rotator is yaw positive around Z, roll and pitch negative around X/Y.
 rx,ry,rz=map(radians,(-roll,-pitch,heading));xx,yy,zz=p
 yy,zz=yy*cos(rx)-zz*sin(rx),yy*sin(rx)+zz*cos(rx)
 xx,zz=xx*cos(ry)+zz*sin(ry),-xx*sin(ry)+zz*cos(ry)
 return [x+xx*cos(rz)-yy*sin(rz),y+xx*sin(rz)+yy*cos(rz),z+zz]
if __name__=='__main__':
 frames=[]
 for f in range(FLOAT,CLIFF):
  points=[place(f,v) for v in palm_and_fingers(round(f*30/24),'L')]
  frames.append([[round(v,3) for v in p] for p in points])
 (ROOT/'Source/sculling_palm.json').write_text(json.dumps(frames,separators=(',',':')))
 print(frames[round(165*24)-FLOAT])
