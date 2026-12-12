"""Produce full-resolution Unreal inspection stills and a visual comparison with the supplied design."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'Finish'))
import grade
root=grade.root.parent/'EX47E_Cockpit'
out=root/'Stills'
out.mkdir(exist_ok=True)
selected={
    'Front':('Views',819),'Three-quarter':('Views',825),'Starboard profile':('Views',831),'Port profile':('Views',873),'Pilot forward':('Views',879),'Pilot footrests':('Pedals',745),'Rear':('Views',837),
    'Ground shoes':('Views',849),'Arm and wrist':('Views',855),
    'Canopy raised':('Open',735),'Canopy sealed':('Sealed',812),
    'Lamp left sweep':('Views',861),'Lamp right sweep':('Sweep',954),'Pilot display':('Views',867)
}
stills={}
for title,(roll,f) in selected.items():
    a=grade.graded(root/roll/f'{f:06}.exr')
    im=Image.fromarray(np.uint8(np.clip(a,0,1)*255));stills[title]=im
    im.save(out/(title.replace(' ','_')+'.jpg'),quality=96,subsampling=0)
ref=Image.open('/home/jasonr/Pictures/AetherMecha/mech.png').convert('RGB')
fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(n,b=False):return ImageFont.truetype(bold if b else fontfile,n)
def page(title,subtitle):
    im=Image.new('RGB',(2400,1600),(19,21,23));d=ImageDraw.Draw(im)
    d.text((62,38),title,font=font(51,True),fill=(238,232,216))
    d.text((65,112),subtitle,font=font(28),fill=(180,184,184))
    d.line((65,172,2334,172),fill=(192,110,57),width=3)
    return im
def imagebox(page,im,bounds,label):
    left,top,w,h=bounds
    scale=min(w/im.width,(h-54)/im.height)
    size=tuple(max(1,round(x*scale)) for x in im.size)
    pict=im.resize(size,Image.Resampling.LANCZOS)
    page.paste(pict,(left+(w-size[0])//2,top+(h-54-size[1])//2))
    ImageDraw.Draw(page).text((left+8,top+h-45),label,font=font(29),fill=(225,199,157))
def grid(title,sub,items):
    im=page(title,sub)
    for i,(pic,label) in enumerate(items):
        imagebox(im,pic,(56+1164*(i%2),200+690*(i//2),1120,658),label)
    return im
p1=page('EX-47E    /    Cockpit and chassis','Opening Dream    •    Lantern Bay')
imagebox(p1,ref.crop((0,0,895,1024)),(58,200,1110,1322),'Original design study')
imagebox(p1,stills['Three-quarter'].crop((263,0,1060,960)),(1194,200,1130,1322),'Departure configuration    /    shoulder searchlights')
p2=grid('Four exterior views','Native Unreal inspection sequence with the windshield sealed.',[(stills[n],n) for n in ('Front','Rear','Port profile','Starboard profile')])
p3=grid('Operator station','Jay sits 23.5 cm higher. Both controls follow the seat and his original limb lengths are preserved.',[(stills[n],label) for n,label in [('Canopy raised','Raised windshield and entry aperture'),('Canopy sealed','Sealed windshield with a straight lower sill'),('Pilot forward','Forward view from eye height'),('Pilot display','Thermal terminal beside the forward sightline')]])
p4=page('Inside the footwell','Both outsoles were tested against the cabin floor, pedal geometry and lower armor throughout the departure.')
imagebox(p4,stills['Pilot footrests'],(52,203,1560,1245),'Native Unreal close-up of the pedal faces')
import json
record=json.loads((here.parents[1]/'Source/EX47E_Cockpit/Pilot/BootContact.json').read_text())
values=record['sole_to_tread_mm']
def limits(zone):
    a=[v for k,v in values.items() if zone in k]
    return f'{min(p[0] for p in a):.3f}–{max(p[1] for p in a):.3f} mm'
d=ImageDraw.Draw(p4)
for i,(k,v) in enumerate([('Animated poses checked',str(record['poses'])),('Poses with boot intersections',str(record['boot_hull_collision_frames'])),('Heel to tread',limits('heel')),('Forefoot to tread',limits('forefoot')),('Helmet to roof','4.53 cm minimum'),('Eye position','73–75% up the windshield')]):
    y=264+181*i;d.text((1652,y),k,font=font(27),fill=(171,180,183));d.text((1652,y+50),v,font=font(43,True),fill=(237,210,167))
p5=grid('Loads, drives and lighting','Castings and wear plates surround the moving joints. Each shoulder lamp has its own pan and tilt.',[(stills[n],label) for n,label in [('Ground shoes','Heel, central foot chassis and three articulated toes'),('Arm and wrist','Overlapping arm armor, fittings and wrist'),('Lamp left sweep','Shoulder searchlight during near sweep'),('Lamp right sweep','Shoulder searchlight during far sweep')]])
p6=page('Geometry progression','Fixed studio views captured as the operator station, frame and running gear were fitted.')
for i,(file,label) in enumerate([('01_Seat_Cab','Seat and controls'),('02_Frame_Cab','Glazing and reinforced sill'),('03_Arms_Exterior','Arm armor and hands'),('04_Undercarriage_Exterior','Lower legs and ground shoes'),('05_Systems_Exterior','Cooling and lighting'),('09_FlatSill_Exterior','Final sill and shoulder searchlights')]):
    imagebox(p6,Image.open(root/'GeometryPasses'/(file+'.jpg')),(54+(i%3)*777,192+(i//3)*687,751,668),label)
prior_front=Image.open(root/'GeometryPasses/08_FootContact_Front_Unreal.jpg').convert('RGB')
p7=page('Lower windshield','A straight lower sill and raked glass meet a matching gasket and front enclosure.')
for i,im in enumerate([prior_front,stills['Front']]):
    imagebox(p7,im.crop((435,103,850,532)),(80+1162*i,200,1080,1260),('Previous canopy','Revised canopy')[i])
p7.resize((1440,960),Image.Resampling.LANCZOS).save(out/'Windshield_comparison.jpg',quality=94,subsampling=0)
pages=[p1,p7,p2,p3,p4,p5,p6]
pages[0].save(root/'EX47E_Cockpit_Review.pdf',save_all=True,append_images=pages[1:],resolution=150,quality=92)
