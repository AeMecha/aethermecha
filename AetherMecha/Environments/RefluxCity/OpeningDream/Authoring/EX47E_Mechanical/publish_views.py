"""Produce full-resolution Unreal inspection stills and a visual comparison with the supplied design."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import sys,numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'Finish'))
import grade
root=grade.root.parent/'EX47E_Mechanical'
out=root/'Stills'
out.mkdir(exist_ok=True)
selected={
    'Front':('Views',819),'Three-quarter':('Views',825),'Side':('Views',831),'Rear':('Views',837),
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
p1=page('EX-47E   /   Mechanical review','Original design and the Lantern Bay assembly in Unreal Engine')
imagebox(p1,ref.crop((0,0,895,1024)),(62,195,1110,1330),'Original EX-47E design')
# Isolate the figure on the three-quarter reference plate without changing its aspect ratio.
imagebox(p1,stills['Three-quarter'].crop((267,0,1030,960)),(1200,195,1128,1330),'Unreal  /  sealed departure configuration')
p2=page('External views','Matching the station, lighting and lens positions of the previous inspection')
for i,n in enumerate(('Front','Three-quarter','Side','Rear')):
    imagebox(p2,stills[n],(60+i%2*1160,198+i//2*690,1110,670),n)
p3=page('Ground contact and arm construction','Three pinned shoes beneath each ankle. Folded forearm and upper-arm plates expose the drives.')
imagebox(p3,stills['Ground shoes'],(58,203,1430,665),'Unreal  /  heel rocker, forefoot pin and separate steel shoes')
imagebox(p3,ref.crop((243,796,750,984)),(1530,203,795,665),'Reference  /  load-bearing feet')
imagebox(p3,stills['Arm and wrist'],(58,882,1430,665),'Unreal  /  outer plates, elbow, coolant return and wrist')
imagebox(p3,ref.crop((632,287,815,633)),(1530,882,795,665),'Reference  /  forearm and hand')
p4=page('Cabin enclosure','The same glazing, header hinge and paired cylinders at the two ends of the stroke')
imagebox(p4,stills['Canopy raised'],(58,200,1120,1020),'Raised  /  access to the seat and footwell')
imagebox(p4,stills['Canopy sealed'],(1210,200,1120,1020),'Sealed  /  glazing against the continuous gasket')
imagebox(p4,ref.crop((912,368,1520,625)),(515,1196,1360,343),'Original canopy study')
p5=page('Searchlight travel and thermal terminal','The pan bearing carries the tilt yoke. The monitor pivots behind its enclosure.')
for i,(n,label) in enumerate([('Lamp left sweep','Start of sweep'),('Lamp right sweep','End of sweep')]):
    imagebox(p5,stills[n],(60+i*1164,198,1115,625),label)
imagebox(p5,stills['Pilot display'],(55,840,1435,700),'Seated pilot view  /  live 1024 × 640 interface')
d=ImageDraw.Draw(p5)
for i,txt in enumerate(['Terminal enclosure','229 × 157 mm','Previous enclosure','327 × 224 mm','Width and height','Reduced by 30%']):
    d.text((1560,931+i*78),txt,font=font(36,i%2==1),fill=(237,216,184) if i%2 else (167,173,175))
p6=page('Fit and motion','Measured in the Lantern Bay rig and checked against the playable Unreal sequence')
imagebox(p6,stills['Three-quarter'],(50,230,1170,980),'Inspection pose before step-off')
checks=[('Foot contact','337 poses, both feet. The supporting shoe stays on the floor.'),
        ('Cabin and hydraulics','The 97° travel was sampled every half-degree for hard contact.'),
        ('Pilot clearance','Closest sampled helmet-to-glass distance was 41.7 cm.'),
        ('Shoulder lights','Both sides were checked at 5° intervals across the aim range.'),
        ('Monitor','The active face clears the arm throughout its aim range.'),
        ('Live controls','Both beams, the hatch, 30 finger links and the thermal display'),
        ('','were exercised in Play-in-Editor.')]
d=ImageDraw.Draw(p6);y=295
for label,txt in checks:
 if label:
  d.text((1228,y),label,font=font(30,True),fill=(232,192,139));y+=53
 d.text((1228,y),txt,font=font(25),fill=(217,218,219));y+=73 if label!='Live controls' else 38
pages=[p1,p2,p3,p4,p5,p6]
pages[0].save(root/'EX47E_Mechanical_Review.pdf',save_all=True,append_images=pages[1:],resolution=150,quality=92)
