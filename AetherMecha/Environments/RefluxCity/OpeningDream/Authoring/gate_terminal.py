"""North-wall rail throat and the staircase connecting its platform to terrace four."""
from pathlib import Path
root=Path(__file__).resolve().parents[1];src=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(src[:src.index('def arch(')])
out=root/'Source';g=Batch()
cx=-39.;floor=-32.9
# Two rings wrap the track mouth. The inner bore remains clear for the cars.
for y in [385.,391.]:
    for k in range(15):
        a=pi*k/15;b=pi*(k+1)/15
        p=lambda ang,r,dy:(cx+r*cos(ang),y+dy,floor+1.0+r*sin(ang))
        for face in [(p(a,4.5,0),p(b,4.5,0),p(b,5.65,0),p(a,5.65,0)),
                     (p(a,4.5,0),p(a,4.5,2.8),p(b,4.5,2.8),p(b,4.5,0)),
                     (p(a,5.65,0),p(b,5.65,0),p(b,5.65,2.8),p(a,5.65,2.8))]:
            g.face(face,'TenementBrick' if k%3 else 'Oxide')
        if k in [2,3,4,10,11,12]:tube(p(a,4.57,-.10),p(b,4.57,-.10),.105,'IceLamp',8)
    for sign in [-1,1]:box((cx+sign*5.04,y+1.39,floor-.1),(1.23,2.8,2.08),'Iron')
for i in range(3):
    box((-32.,376.+4.5*i,floor+.12),(5.7,4.5,.49),'Iron')
box((-34.6,380.2,floor+.44),(.19,13.5,.09),'IceLamp')
for i in range(36):
    yy=376+i*.42;zz=floor+.46+i*.196
    box((-28.,yy,zz-.12),(2.9,.47,.23),'Concrete')
    if i%3==0:box((-28.,yy-.2,zz+.004),(2.8,.04,.029),'LiftGlass')
for x in [-29.54,-26.46]:
    tube((x,375.8,floor+1.59),(x,391.2,floor+8.65),.108,'Brass',8)
g.save('SM_BG_TerraceStation')
