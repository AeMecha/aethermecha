"""Publish the graded shot, neutral turntable and matched orthographic design review."""
from pathlib import Path
import sys,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'Finish'))
import grade
r=grade.root.parent/'EX47E_Industrial';stills=r/'Stills';stills.mkdir(exist_ok=True)
source=here.parents[1]/'Source/EX47E_Industrial'
passdir=r/'GeometryPasses'
def native(name,roll,num):
    a=grade.graded(r/roll/f'{num:06}.exr')
    im=Image.fromarray(np.uint8(np.clip(a,0,1)*255))
    im.save(stills/(name+'.jpg'),quality=95,subsampling=0);return im
names={'Full_front':('Bay',856),'Front':('Views',819),'Three_quarter':('Views',825),
       'Starboard':('Views',831),'Rear':('Views',837),'Port':('Views',873),'Foot_chassis':('Views',849),
       'Arm':('Views',855),'Thermal_terminal':('Views',867),'Cab_open':('Open',735),
       'Cab_closed':('Sealed',812),'Pedals':('Pedals',745),'Shoulder_searchlight':('Sweep',954)}
ims={k:native(k,*v) for k,v in names.items()}
def neutral(revision,view):
    return Image.open(passdir/(revision+'_'+view+'.jpg')).convert('RGB')
def font(size,bold=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
ink=(238,233,221);muted=(174,186,186);accent=(246,165,86)
def page(title,deck):
    im=Image.new('RGB',(2048,1440),(21,25,28));d=ImageDraw.Draw(im)
    d.text((64,42),title,font=font(48,True),fill=ink)
    d.text((66,116),deck,font=font(26),fill=muted)
    d.line((64,179,1984,179),fill=(141,95,61),width=2);return im
def tile(im,pic,box,label):
    x,y,w,h=box
    factor=min(w/pic.width,(h-63)/pic.height);sz=(round(pic.width*factor),round(pic.height*factor))
    im.paste(pic.resize(sz,Image.Resampling.LANCZOS),(x+(w-sz[0])//2,y+(h-63-sz[1])//2))
    ImageDraw.Draw(im).text((x+4,y+h-50),label,font=font(25),fill=accent)
def quad(title,sub,pics):
    im=page(title,sub)
    for i,(pic,label) in enumerate(pics):tile(im,pic,(64+971*(i%2),205+595*(i//2),947,576),label)
    return im
pages=[]
p=page('EX-47E    /    Lantern Bay departure','Opening Dream     •     Full-front camera at the first loaded step')
tile(p,ims['Full_front'],(64,220,1920,985),'Frame 856 of the final film')
d=ImageDraw.Draw(p);d.text((67,1274),'00:34.500 – 00:37.125     /     63 frames at 24 fps',font=font(34,True),fill=ink)
pages.append(p)
p=page('Windshield section','Both orthographic views use the same pose, camera, scale and studio lighting. The machine faces right.')
for i,(v,label) in enumerate([('00_Previous','Previous windshield'),('07_Delivery','Revised windshield')]):
    tile(p,neutral(v,'CanopySide'),(64+i*971,207,945,974),label)
a,b=[json.loads((source/file).read_text())['profile_m'] for file in ('Prior_dimensions.json','Dimensions.json')]
d=ImageDraw.Draw(p)
for i,(name,label) in enumerate([('Eye','Eye height'),('Chest','Chest height'),('Sill','Lower sill')]):
    diff=(b[name]-a[name])*100;x=70+i*656
    d.text((x,1230),label,font=font(24),fill=muted)
    d.text((x,1276),f'{abs(diff):.1f} cm '+('forward' if diff>0 else 'inward'),font=font(40,True),fill=ink)
p.save(stills/'Side_Profile_Comparison.jpg',quality=94,subsampling=0);pages.append(p)
ref=Image.open('/home/jasonr/Pictures/AetherMecha/mech.png').convert('RGB')
p=page('Design reference and assembled vehicle','Weathered alloy surrounds the central cab. The moving drives and coolant remain visible through service openings.')
tile(p,ref.crop((0,0,895,1024)),(64,211,940,1158),'Original EX-47E artwork')
tile(p,ims['Three_quarter'].crop((245,0,1085,960)),(1036,211,940,1158),'Unreal Engine    /    sealed departure configuration');pages.append(p)
pages.append(quad('Exterior inspection','Native Unreal views of the articulated machine in the station.',[(ims[n],label) for n,label in [('Front','Front'),('Rear','Rear and enclosed power cassette'),('Port','Port side'),('Starboard','Starboard side')]]))
pages.append(quad('Operator station','Jay, the four-point harness, the footrests and the two control sticks share the same seated rig.',[(ims[n],label) for n,label in [('Cab_open','Hatch raised'),('Cab_closed','Smoked glazing at the seal'),('Pedals','Boots on heel and forefoot supports'),('Thermal_terminal','Thermal readout from the seat')]]))
pages.append(quad('Neutral inspection','Parallel projection at the same scale across all four views.',[(neutral('07_Delivery',n),n) for n in ('Front','Rear','Starboard','ThreeQuarter')]))
p=page('Form development','Four fixed views from each geometry pass. The complete studio frames are in GeometryPasses.')
for j,(rev,label) in enumerate([('00_Previous','Prior'),('01_Silhouette','Proportions'),('03_Castings','Armor and hips'),('07_Delivery','Final')]):
    ImageDraw.Draw(p).text((66,326+j*300),label,font=font(24,True),fill=accent)
    for i,v in enumerate(('Front','Starboard','Rear','ThreeQuarter')):
        t=neutral(rev,v);t.thumbnail((354,291),Image.Resampling.LANCZOS);p.paste(t,(279+431*i+(354-t.width)//2,205+j*300))
pages.append(p)
pages[0].save(r/'EX47E_Industrial_Review.pdf',save_all=True,append_images=pages[1:],resolution=145,quality=90)
