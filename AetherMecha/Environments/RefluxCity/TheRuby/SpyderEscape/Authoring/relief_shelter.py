"""A lit refuge on the other side of the pressure door, visible only through the falling grille."""
def build(g):
 mesh,light,D,B = [g[k] for k in ('mesh','light','D','B')]
 import unreal as u
 def box(n,p,sz,m):
  ob=mesh(n,'/Engine/BasicShapes/Cube',p,m);ob.set_actor_scale3d(u.Vector(*[c/100 for c in sz]));return ob
 metal=B+'/Set/M_Runner_Iron';warm=D+'/M_Line_Warm';tile='/Game/AetherMecha/Cinematics/RefluxCity/SpyderTunnel/Set/M_Sump_Paving'
 box('Refuge | landing',(0,3432,-5),(725,1280,15),tile);box('Refuge | overhead',(0,3330,448),(735,1080,21),metal)
 for side in [-1,1]:
  box('Refuge | retaining wall',(side*363,3380,214),(23,1190,455),tile)
  for i in range(5):
   y=2910+i*190;box('Refuge | upright',(side*342,y,218),(31,26,439),metal)
   box('Refuge | inset tile light',(side*324,y,125),(3.3,15,79),warm)
  for y in (2914,3265,3635):
   light('Refuge | amber spillage '+str((side,y)),(side*259,y,211),(1,.48,.15),515,650)
 for x in [-284,-157]:
  for j in range(5):box('Refuge | lockers',(x,3805,48+76*j),(113,39,68),metal)
 for y in (2970,3260,3550):
  box('Refuge | ceiling strip',(0,y,433),(213,11,6),warm);light('Refuge | overhead bounce '+str(y),(0,y,388),(1,.58,.24),650,713)
 light('Refuge | floor spill',(-54,2872,233),(1,.51,.22),970,790,(-42,2485,26))


