"""Check exposed fluid against its adjacent moving modules and feet against the spring toes."""
from pathlib import Path
path=Path(__file__).resolve().parent/'clearance.py'
exec(path.read_text().split('for frame,rig in motion.items():')[0])
for side in sides:
 for name in ('Carriage','UpperArm'+side,'Gauntlet'+side,'Thigh'+side,'Shin'+side):
  if name+' Fluid' in objects:continue
  make(name+' Fluid',name,first[name][6:],geo[name+'_fluid'])
for i in range(3):make('Toe'+str(i),'Toe'+str(i))
def check_contact(a,b,frame):
 r=fcl.CollisionResult()
 if fcl.collide(objects[a],objects[b],fcl.CollisionRequest(num_max_contacts=1,enable_contact=True),r):
  bad[(a,b)].append(frame)
for f,rig in motion.items():
 for name in list(objects):
  key=name.removesuffix(' Fluid')
  if key in rig:place(objects[name],*tf(rig[key]))
 for side in sides:
  for a,b in [('Shin','Thigh'),('Shin','Foot'),('Thigh','Shin'),('Gauntlet','UpperArm'),('UpperArm','Gauntlet'),('UpperArm','Carriage'),('Carriage','UpperArm')]:
   a=a+side if a!='Carriage' else a;b=b+side if b!='Carriage' else b
   check_contact(a+' Fluid',b,f)
  r,t=tf(rig['Foot'+side]);roll=np.radians(-rig['Foot'+side][3])
  height=t[2]*100+2902-14*np.cos(roll)+min(-64*np.sin(roll),34*np.sin(roll));h=np.clip((height-5.)/14.,0,1)
  for i in range(3):
   deg=(5.6-.9*abs(i-1))*h*h*(3-2*h)
   place(objects['Toe'+str(i)],r@Rotation.from_euler('x',deg,degrees=True).as_matrix(),t+r@np.array([(i-1)*.182,-.248,.004]))
   check_contact('Shin'+side+' Fluid','Toe'+str(i),f)
print('Exposed circuit / adjacent moving assembly hits',[(a,len(v),v[:3]) for a,v in bad.items()])
assert not bad
