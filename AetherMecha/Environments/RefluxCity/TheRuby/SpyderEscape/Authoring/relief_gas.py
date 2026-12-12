"""Transient light-emitting volumes and the faint cooling plume in the reverse insert."""
import math
def stage(g,rifle,events):
 mesh,attach,sample,D=g['mesh'],g['attach'],g['sample'],g['D']
 for j in range(7):
  gas=mesh('Reverse | '+('residual vapour ' if j>3 else 'hot gas ')+str(j),'/Engine/BasicShapes/Sphere',material=D+('/M_Rail_ResidualGas' if j>3 else '/M_Rail_HotGas'));attach(gas,rifle);gas.static_mesh_component.set_cast_shadow(False)
  def cycle(t,j=j):
   f=round(t*24);n=max([e for e in events if e<=f],default=-500);age=f-n
   if age<0 or age>(8 if j>3 else 1):return (0,72.3,1.45,0,0,0,.00001,.00001,.00001)
   q=.82+.19*math.sin(n*.77+j*.4);angle=n*.75+j*2.15;side=0 if j==0 else 1
   if j<4:
    k=(1. if age==0 else .15)*q;d=k*(5.2 if j==0 else 7+j*2.4)
    return (k*side*2.1*math.sin(angle),72.2+d,1.4+k*side*2.3*math.cos(angle),0,side*8*math.sin(angle),side*10*math.cos(angle),k*(.042 if j else .061),max(.003,k*(.13 if j==0 else .16)),k*.052)
   a=age/9;size=.038+.075*a;return (math.sin(angle)*(1+2*a),75+(j-4)*4+12*a,2+(j-4)+9*a,0,0,0,size*(1-a),size*1.9*(1-a),size*(1-a))
  sample(gas,cycle,1,205,236)
