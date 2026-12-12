"""Removable field armor for the exposed upper-arm carriage on the two EX-47Es."""
from pathlib import Path
from math import sin,cos,pi
from mathutils import Vector
here=Path(__file__).resolve().parent
lib=here.parents[1]/'SpyderTunnel/Authoring/bore.py'
ns={'__file__':str(lib)}
exec(lib.read_text().split('b=Mesh()')[0],ns)
ns['src']=here.parent/'Source/Relief'
mesh=ns['Mesh']()
for side in (-1,1):
    shoulder=Vector((1.27*side,.02,2.68));elbow=Vector((1.52*side,-.90,2.45))
    axis=(elbow-shoulder).normalized()
    lateral=Vector((side,0,0));lateral=(lateral-axis*axis.dot(lateral)).normalized()
    up=lateral.cross(axis).normalized()
    if up.z<0:up=-up
    def band(stations,material,faired=True):
        rings=[]
        for t,w,h in stations:
            center=shoulder.lerp(elbow,t)
            rings.append([center+lateral*w*cos(phi)+up*h*sin(phi) for phi in [pi*(i+.5)/6 for i in range(12)]])
        for a,b in zip(rings,rings[1:]):
            for j in range(12):
                pts=[a[j],a[(j+1)%12],b[(j+1)%12],b[j]]
                if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(pts[0]-sum(a,Vector())/12)<0:pts.reverse()
                mesh.poly(pts,material)
        mesh.poly(rings[0],material);mesh.poly(rings[-1][::-1],material)
    band([(.14,.175,.171),(.21,.212,.207),(.54,.219,.202),(.69,.173,.165)],'Plate')
    band([(.68,.16,.155),(.78,.167,.162),(.82,.145,.145)],'Steel')
    for t in (.31,.53):
        c=shoulder.lerp(elbow,t)
        mesh.tube([c+lateral*.207,c+lateral*.224],.036,'Bolt',12)
mesh.save('SM_LockNine_ArmSaddles')
