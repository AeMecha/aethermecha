from pathlib import Path
root=Path(__file__).resolve().parents[1];src=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(src[:src.index('def arch(')]);out=root/'Source'
g=Batch()
# Gasworks: three separate riveted pressure vessels on a gridded pump-house.
box((0,0,7),(17,13,14),'Mills')
for x,y,r,h in [(-3.8,-1,3.55,47),(3.6,-1,2.8,42),(0,4.1,2.2,53)]:
 tube((x,y,13.6),(x,y,h),r,'Oxide',20)
 for zz in range(16,int(h),3):tube((x,y,zz),(x,y,zz+.18),r+.10,'Brass',20)
 tube((x,y,h),(x,y,h+2.8),r,'Iron',20,.32)
 for k in range(10):
  a=k*pi/5;xx=x+(r+.12)*cos(a);yy=y+(r+.12)*sin(a)
  tube((xx,yy,16),(xx,yy,h-.25),.09,'Iron',5)
 for zz in [19,34]:
  tube((x,y,zz),(x,y,zz+.48),r+.26,'Iron',24)
  tube((x,y,zz+.04),(x,y,zz+.14),r+.29,'Amber',24)
g.save('SM_Retorts')
g=Batch()
box((0,0,11),(18,12,22),'Arcade')
for k in range(4):
 x=(k-1.5)*4.5
 g.face([(x-2.25,-6,22),(x+2.24,-6,22),(x+2.24,-6,26.6)],'Oxide')
 g.face([(x-2.25,6,22),(x+2.24,6,26.6),(x+2.24,6,22)],'Oxide')
 g.face([(x-2.25,-6,22),(x+2.24,-6,26.6),(x+2.24,6,26.6),(x-2.25,6,22)],'Iron')
 box((x+2.18,0,24.3),(.22,12,4.6),'Mills')
for x,h in [(-5,45),(0,40),(5,35)]:
 tube((x,4,18),(x,4,h),1.24,'Oxide',12,.83)
 for zz in range(26,h,4):tube((x,4,zz),(x,4,zz+.24),1.12,'Iron',12)
 tube((x,4,h-.4),(x,4,h),.98,'Amber',12)
g.save('SM_SawtoothKilns')
g=Batch()
# A slower, distinct silhouette among the residential shafts.
tube((0,0,0),(0,0,15),7.4,'Mills',8,6.8)
tube((0,0,15),(0,0,32),6.7,'Iron',8,4.7)
for i in range(8):
 a=i*pi/4;v=V((cos(a),sin(a),0));tube(v*6.9+V((0,0,15)),v*4.98+V((0,0,33)),.23,'Brass',6)
tube((0,0,32),(0,0,36),4.7,'Oxide',16,8.1)
tube((0,0,36),(0,0,40),8,'Ward',16)
for z in [35.8,39.9]:tube((0,0,z),(0,0,z+.33),8.22,'Ice',24)
tube((0,0,40),(0,0,44.7),8.1,'Iron',16,1.9)
tube((0,0,44),(0,0,55),.52,'Brass',8,.14);tube((0,0,55),(0,0,55.35),.21,'Signal',8)
g.save('SM_LiftTower')

