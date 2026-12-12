"""Find clear practical dolly positions on both sides of the moving partnerships."""
rig_table=json.loads((S/'partner_rigs.json').read_text())
occupants=[d for group in layout for d in group]
featured=[];used_pairs=set();filmed_side={}
def sight_distance(point,origin,target):
    vx=target[0]-origin[0];vy=target[1]-origin[1]
    u=max(0,min(1,(vx*(point[0]-origin[0])+vy*(point[1]-origin[1]))/max(1,vx*vx+vy*vy)))
    return math.hypot(point[0]-origin[0]-vx*u,point[1]-origin[1]-vy*u)

def compose(name,style,a,b,look_a,look_b,lens,subject=None,arm=False,pair_index=None,match_side=None):
    choices=[]
    for j,pair in enumerate(layout):
        if pair_index is not None and j!=pair_index:continue
        if pair[0]['style']!=style:continue
        if arm and not pair[0]['accent']:continue
        if subject is not None and pair[subject]['rig']=='House' and name=='side step':continue
        sub=pair[subject] if subject is not None else None
        x,y=(sub['x'],sub['y']) if sub else tuple(sum(d[k] for d in pair)/2 for k in ('x','y'))
        dx=pair[1]['x']-pair[0]['x'];dy=pair[1]['y']-pair[0]['y'];length=math.hypot(dx,dy)
        dx/=length;dy/=length
        if subject==1:dx=-dx;dy=-dy
        z=0.
        if sub and name!='side step':
            bone_name='Bip01-Head' if sub['rig']=='House' else 'J_Bip_C_Head'
            z=rig_table[sub['rig']]['bones'][bone_name][2][2]*sub['scale']+sub['z']
        for side in (-1,1):
            orientation=side*(-1 if subject==1 else 1)
            if match_side and orientation!=filmed_side[match_side]:continue
            def world(p):return (x+dx*p[0]-side*dy*p[1],y+dy*p[0]+side*dx*p[1],z+p[2])
            ca,cb,ta,tb=map(world,(a,b,look_a,look_b))
            clearance=1.e6
            for k in (0.,.33,.67,1.):
                camera=tuple(l+(r-l)*k for l,r in zip(ca,cb))
                for dancer in occupants:
                    if any(dancer is d for d in pair):continue
                    p=(dancer['x'],dancer['y'])
                    if math.hypot(p[0]-x,p[1]-y)>440:continue
                    for person in ([sub] if sub else pair):
                        dist=sight_distance(p,camera,(person['x'],person['y']))
                        clearance=min(clearance,dist-34.)
                # Clear the projector pedestals, the repair bench and the club's two floor regulars.
                for ox,oy,rad in [(x,y,82) for x in (2995,4825) for y in (-616,616)]+[(2785,610,95),(3290,-140,35),(3480,388,35)]:
                    clearance=min(clearance,sight_distance((ox,oy),camera,(x,y))-rad)
            score=min(clearance,81.)-55*(j in used_pairs)
            # Favour photographed floor space over the service aisles. Break ties by distance from previous features.
            score-=max(0,abs(y)-693)*.12
            if featured:score+=min(750.,min(math.hypot(x-f[0],y-f[1]) for f in featured))*.015
            choices.append((score,j,ca,cb,ta,tb,clearance,x,y,orientation))
    score,j,ca,cb,ta,tb,clearance,x,y,orientation=max(choices,key=lambda v:v[0])
    assert clearance>0,(name,j,clearance)
    filmed_side[name]=orientation
    angles[name]=(ca,cb,ta,tb,lens);used_pairs.add(j);featured.append((x,y,name,j,round(clearance,2)))
    if name in ('near shoulder','profile','shoulder turn','side step','kick answer','turning hands','opening duet','paired sway','opening reply','sway reply'):
        v=(ca[0]-x,ca[1]-y);length=math.hypot(*v);ux,uy=v[0]/length,v[1]/length
        boot=name=='side step';h=61 if boot else 209
        fill=lamp('Packed floor | '+name,(x+ux*110-uy*58,y+uy*110+ux*58,h),(x,y,26 if boot else 142),0,(1,.11,.047),280,43)
        float_track(fill.light_component,'Intensity','Intensity',{0:0,middle[0]-1:0,middle[0]:20 if boot else (40 if name in ('opening reply','sway reply') else 54 if name in ('opening duet','paired sway') else 13),middle[1]-1:20 if boot else (40 if name in ('opening reply','sway reply') else 54 if name in ('opening duet','paired sway') else 13),middle[1]:0},fill)

compose('opening duet','BodyWave',(-91,353,118),(-54,337,114),(0,0,86),(3,0,88),32,pair_index=42)
compose('near shoulder','ArmVeil',(99,135,3),(82,127,4),(4,0,-8),(6,0,-5),51,1)
compose('turning hands','FigureEight',(58,182,91),(19,173,122),(5,0,93),(-1,0,121),44)
compose('wide partners','SideRock',(-72,236,139),(52,226,154),(0,0,100),(4,0,107),34)
compose('violet duet','FigureEight',(40,186,121),(-20,191,146),(0,0,108),(-5,0,125),38)
compose('side step','SideRock',(90,104,47),(111,84,52),(0,0,21),(3,0,29),34,1)
compose('paired sway','SideRock',(85,323,112),(52,311,109),(0,0,85),(0,0,86),30,pair_index=14)
compose('shoulder turn','BodyWave',(97,127,5),(78,121,6),(6,0,-9),(5,0,-5),50,0)
compose('hands rise','CallResponse',(30,227,147),(-29,218,152),(7,0,122),(5,0,138),36,arm=True)
compose('kick answer','CallResponse',(-57,235,112),(16,224,107),(0,0,84),(-3,0,85),27,arm=True,pair_index=0)
compose('left bank','ArmVeil',(66,199,118),(4,197,141),(0,0,113),(3,0,132),39)
compose('profile','FigureEight',(114,119,5),(96,111,2),(4,0,-8),(5,0,-6),54,0)
compose('backlight','BodyWave',(-55,216,147),(3,201,152),(0,0,117),(3,0,126),40)
compose('second kick','CallResponse',(43,225,148),(-41,205,143),(-3,0,125),(4,0,134),37,arm=True)
compose('opening reply','BodyWave',(111,137,-16),(96,123,-10),(0,0,-15),(1,0,-8),43,1,pair_index=42,match_side='opening duet')
compose('sway reply','SideRock',(91,150,-18),(104,138,-10),(0,0,-15),(0,0,-9),43,0,pair_index=14,match_side='paired sway')
(S/'floor_camera_clearance.json').write_text(json.dumps(featured,indent=2))
