"""Kiln Gate's inhabited viaduct, with foundations tied to the streets underneath it."""
from pathlib import Path
root=Path(__file__).resolve().parents[1]
shared=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(shared[:shared.index('def arch(')])
out=root/'Source'
g=Batch()
def pier(x,y,top,w,d):
    bottom=-153.0
    box((x,y,(top+bottom)/2),(w,d,top-bottom),'Concrete')
    box((x,y,top-.58),(w+1.10,d+.86,1.24),'Iron')
    for z in range(-141,int(top)-2,13):
        box((x,y,z),(w+.22,d+.22,.32),'Oxide')
def bearer(a,b,width,height):
    a,b=V(a),V(b);v=(b-a).normalized()
    side=v.cross(V((0,0,1))).normalized()*(width*.5)
    normal=side.normalized().cross(v)*(height*.5)
    verts=[p+s*side+h*normal for p in (a,b) for s,h in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    for ids in [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]:
        g.face([verts[i] for i in ids],'Oxide')
# The railway bed crosses between a public concourse and a slightly lower service gallery.
for y,width,top in [(51.95,5.9,-44.79),(62.34,6.95,-46.97)]:
    box((0,y,top-.49),(62.6,width,.98),'Concrete')
    for side in (-1,1):
        edge=y+side*(width*.5-.13)
        box((0,edge,top-1.07),(62.9,.34,1.75),'Iron')
        for z in (top-.35,top-1.84):
            box((0,edge,z),(63.,.59,.15),'Oxide')
    for x in range(-28,29,7):
        box((x,y,top-.91),(1.,width+.22,1.74),'Concrete')
        box((x,50 if y<55 else 62,top+.08),(.99,.98,.23),'Iron')
        if x%14==0:
            pier(x,y,top-1.71,2.8,3.18)
        else:
            for sgn in (-1,1):
                bearer((x+7*sgn,y,top-7.),(x,y,top-1.48),.59,.91)
        for yy in (y-width/2+.21,y+width/2-.21):
            for dx in (-.24,.24):tube((x+dx,yy-.21,top-1.02),(x+dx,yy-.38,top-1.02),.078,'Brass',9)
for x in range(-28,29,14):
    box((x,56.65,-48.96),(1.66,15.5,1.24),'Iron')
    for z in (-56,-71,-94):
        box((x,56.65,z),(1.17,12.58,.94),'Oxide')
        bearer((x,52.7,z-4.62),(x,60.8,z-.20),.49,.61)
# Recessed brick equipment bays at the back give alternating depths and leave glazing
# and gaps between the bays so the lights of the city can still be seen.
for i,x in enumerate(range(-28,29,7)):
    box((x,62.2,-44.87),(.95,1.13,4.44),'Concrete')
    box((x,62.19,-43.16),(1.1,1.22,.19),'Oxide')
    if i==8:break
    mid=x+3.5
    box((mid,65.31,-45.94),(7.03,.88,2.22),'TenementBrick')
    box((mid,64.86,-44.79),(7.05,.83,.19),'Iron')
    if i in (1,2,5,7):
        box((mid,65.75,-42.66),(6.96,1.12,4.76),'TenementBrick')
        box((mid,64.99,-42.52),(4.88,.48,1.98),'Iron')
        box((mid,64.69,-42.51),(4.38,.11,1.56),'SleepGlass' if i%2 else 'RoomGlass')
        for dx in (-1.36,0,1.36):box((mid+dx,64.55,-42.5),(.10,.20,1.64),'Oxide')
        box((mid,64.55,-42.47),(4.44,.17,.11),'Oxide')
        box((mid,65.22,-40.23),(7.18,2.26,.41),'Iron')
    else:
        for z in (-43.9,-44.32):tube((x,64.89,z),(x+7,64.89,z),.069,'Iron',10)
    if i in (0,3,6):
        box((mid,64.64,-44.56),(1.18,.31,.24),'Iron')
        box((mid,64.44,-44.59),(.82,.09,.081),'Amber')
# Stair soffits, lower landings and grounded lift cores at the approach.
for x in (-27,27):
    pier(x,39.85,-49.29,3.41,2.88)
    box((x,39.93,-49.61),(5.42,3.65,.65),'Concrete')
    for dx in (-1.50,1.50):
        bearer((x+dx,39.82,-49.42),(x+dx,49.53,-45.04),.42,.77)
    box((x,47.8,-53.28),(2.85,2.52,14.3),'Concrete')
    bearer((x,40,-56.44),(x,47.8,-51.50),.63,.85)
# Key the two cheeks of the irregular rock portal into the galleries and their piers.
for y in (51.91,61.09):
    pier(13.03,y,-46.45,3.09,2.21)
    outside=-1 if y<56 else 1
    # The sawn springing blocks carry the rough rock down to the bearing. Stagger
    # the joints across the east reveal, which is seen nearly end-on by the camera.
    for row in range(6):
        z=-46.28+row*.48
        half=.72-row*.025
        center=y+outside*.15
        box((13.03,center,z),(3.60,2*half,.475),'CliffMasonry')
        split=.24 if row%2 else -.23
        for start,end in ((-half,split),(split+.018,half)):
            box((14.861,center+(start+end)*.5,z),(.13,end-start-.015,.462),'CliffMasonry')
    box((13.03,y+outside*.14,-43.75),(3.82,1.56,.24),'Iron')
    box((13.03,y,-46.24),(3.78,2.26,.71),'Concrete')
    box((13.03,y,-46.56),(3.87,2.36,.23),'Oxide')
# The Bellows rises behind the station, on a masonry base extending into the lower ward.
pier(-35.5,108.3,-106.5,14.42,12.9)
g.save('SM_KG_StationFoundations')
