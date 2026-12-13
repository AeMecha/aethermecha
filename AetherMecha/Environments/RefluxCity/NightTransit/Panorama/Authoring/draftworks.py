"""The high-pressure cavern air main. Geometry in metres, ports face the tram."""
from pathlib import Path
helpers = Path(__file__).with_name('foundry.py').read_text()
exec(helpers.split('# The works sit below the rail.')[0])

def ring(z, radius, thickness, height, finish, start=0, span=2*pi, sides=64):
    for i in range(sides):
        angles = [start+span*i/sides, start+span*(i+1)/sides]
        points=[(r*cos(a),r*sin(a),z+h) for h in (0,height)
                for r in (radius-thickness,radius) for a in angles]
        for ids in [(2,3,7,6),(5,4,6,7),(0,4,5,1),(0,1,3,2)]:
            g.face([points[j] for j in ids],finish)

# Tapered separator; actual gaps under the protective weather hood expose the duct core.
profile=[(-49,17,'Concrete'),(6,17,'Concrete'),(12,13.5,'Oxide'),(33,13.5,'Shell'),
         (39,15.0,'Panel'),(48,15.0,'Shell'),(55,11.3,'Paint'),(65,8,'Shell'),
         (82,8,'Oxide'),(88,9.6,'Panel'),(99,9.6,'Oxide')]
for (z,r,m),(zz,rr,_) in zip(profile,profile[1:]):
    tube((0,0,z),(0,0,zz),r,m,64,rr)
    ring(z,r+.42,.6,.44,'Edge' if z in (39,55,82) else 'Oxide')
for i in range(16):
    phase=(i+.5)*2*pi/16
    def radial(r,z): return (r*cos(phase),r*sin(phase),z)
    cable([radial(17.4,-28),radial(17.4,5),radial(14.0,12),radial(14.0,32),
           radial(15.6,39),radial(15.6,49),radial(11.7,55)],.34,'Paint',8)
    tube(radial(13.8,32.4),radial(15.4,38.6),.26,'Edge',8)
    # Each backlit intake has louvered blades and a dark structural interruption.
    ring(40.2,15.38,.27,4.9,'Dark',phase-.17,.33,5)
    for z in (40.8,42.15,43.5):
        ring(z,15.63,.23,.23,'Lamp' if i%4!=1 else 'Oxide',phase-.145,.29,5)
    ring(49.2,15.65,.34,.25,'Edge',phase-.18,.36,6)
    tube(radial(10.2,57),radial(8.6,80),.35,'Paint',12)
for z,radius in [(29,14.7),(38.5,16.5),(48,16.6),(53.8,13.6),(81.3,9.3)]:
    ring(z,radius,1.5,.45,'Panel')
    ring(z+1.32,radius,.12,.11,'Edge')
    for n in range(32):
        a=n*pi/16
        tube((radius*cos(a),radius*sin(a),z+.40),(radius*cos(a),radius*sin(a),z+1.35),.08,'Paint',6)
# Branch mains rising into the irregular cavern crown. Bolted saddle collars locate the bends.
for i,(sx,sy) in enumerate([(-1,-.30),(.55,-.86),(.64,.8)]):
    r=2.65 if i==0 else 2.1
    path=[(sx*8,sy*8,79),(sx*9,sy*9,89),(sx*14,sy*14,96),
          (sx*22,sy*22,100),(sx*25,sy*25,106),(sx*25,sy*25,150)]
    cable(path,r,'Oxide',36)
    for a,c in zip(path,path[1:]):
        d=V(c)-V(a)
        for fraction in (.14,.82):
            p=V(a)+d*fraction
            tube(p,p+d.normalized()*.35,r+.30,'Edge',36)
# Off-axis hoist: landings connect into each ring gallery.
chamfer((-14.9,-6,19),(3.6,4.9,69),'Concrete',.30)
for xx in (-16.3,-13.6):
    tube((xx,-8.57,-14),(xx,-8.57,53.5),.16,'Edge',12)
for j in range(12):
    z=-9+j*5.1
    box((-15,-8.53,z),(2.5,.12,3.72),'Dark')
    tube((-16.3,-8.7,z-2),(-13.6,-8.7,z+2),.11,'Paint',8)
for z in (29.4,39.0,48.5):
    gallery(-12,-9.0,z,7.4)
    box((-14.9,-8.87,z+1.2),(1.5,.17,.20),'Arc')
g.save('SM_DraftSeparator')

# Pressurized pedestrian transfer. Its end collars enter the two existing lift cores.
g=Batch()
length=16.4
for z,finish in [(-.37,'Concrete'),(3.15,'Roof')]:
    chamfer((0,0,z),(length,4.1,.51),finish,.10)
for side in (-1,1):
    y=side*1.85
    for i in range(8):
        x=-length/2+(i+.5)*length/8
        box((x,y,.46),(length/8,.23,1.03),'Shell')
        box((x,y,1.96),(length/8-.19,.10,1.87),'GalleryGlass')
        box((x-length/16,y+side*.17,1.68),(.13,.24,3.03),'Paint')
        if i%3!=1:
            box((x,y+side*.15,2.88),(1.56,.06,.075),'Lamp')
        tube((x-length/16,y+side*.18,-.62),(x+length/16,y+side*.18,.82),.10,'Oxide',8)
    tube((-length/2,y,-.55),(length/2,y,-.55),.13,'Paint',12)
for x in (-7.7,0,7.7):
    for side in (-1,1):
        chamfer((x,side*2.09,1.28),(.48,.49,4.21),'Oxide')
    chamfer((x,0,3.37),(.48,4.55,.47),'Paint')
g.save('SM_PressureCrossing')

# Foreground support for the high-level return duct, seen in silhouette during the withdrawal.
g=Batch()
for y in (-1.20,1.2):
    chamfer((0,y,0),(1.36,.90,93),'Concrete',.19)
    for z in range(-42,47,8):
        box((0,y,z),(1.56,1.32,.42),'Oxide')
for z in range(-43,43,7):
    tube((0,-1.18,z),(0,1.18,z+7),.22,'Paint',8)
for y in (-.85,.85):
    cable([(0,y,36),(0,y,43),(1.45,y,45.25),(4.4,y,46.2),(21.8,y,46.2),(23.4,y,46.9),(24.5,y,49.3),(24.5,y,72)],.62,'Paint',24)
    for x in (4.5,9.1,13.7,18.3,21.5):
        tube((x-.13,y,46.2),(x+.13,y,46.2),.75,'Oxide',24)
    for z in range(5,35,8):
        tube((.86,y,z),(.86,y,z+7.7),.085,'Edge',8)
g.save('SM_ReturnSaddle')
