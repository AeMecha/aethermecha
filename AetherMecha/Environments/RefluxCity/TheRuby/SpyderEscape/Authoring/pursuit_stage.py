"""The pack, displaced floodwater and shot layout share the same distance clock."""
import math,json
from pursuit_route import N,FPS,path,axes,distance,junctions,delta,SCRAPE_FRAME
# Longitudinal spacing and a different preferred lane for each pursuer, in centimetres.
PACK=[(382,-28,1.06),(539,107,.96),(702,-128,1.08),(837,5,1.02),(982,133,.90),(1104,-141,1.11),(1221,18,.97),(1337,138,1.04),(1482,-118,.94),(1590,9,1.13),(1756,143,.97),(1946,-131,.99),(2110,20,1.03)]
def pack(i,t):
    gap,side,scale=PACK[i]
    close=100*math.exp(-((t-22.35)/1.25)**2)+65*math.exp(-((t-36.2)/1.38)**2)
    initial=140*math.exp(-((t-.65)/3.4)**2)
    gap+=initial-close*math.exp(-i*.14)+14*math.sin(.91*t+i*1.75)
    s=distance(t)-gap;lane=side+16*math.sin(.71*t+i*1.97)+10*math.sin(.34*t-i)
    x,y,h=path(s,lane);return (x,y,h),s,lane,scale
def install(g):
    import unreal as u
    seq,spawn,attach,xf,load,light,ride,key,B,S=[g[n] for n in ('seq','spawn','attach','xf','load','light','ride','key','B','S')]
    V=u.Vector
    def actor_cache(name,asset):
        o=spawn(u.GeometryCacheActor,name,(0,0,0));c=o.get_geometry_cache_component();c.set_mobility(u.ComponentMobility.MOVABLE);c.set_geometry_cache(asset);c.set_cast_shadow(False);o.set_actor_enable_collision(False);return o
    def section(tr,lo,hi,asset,speed=1):
        sec=tr.add_section();sec.set_range(lo,hi);p=sec.params;p.geometry_cache_asset=asset;p.play_rate=speed;sec.params=p
    caches={k:load(B+'/Set/GC_Pack_'+k) for k in ('Hide','Marrow','Alloy','Eyes','Feelers')}
    for i in range(len(PACK)):
        (x,y,h),_,_,scale=pack(i,0)
        body=spawn(u.TargetPoint,'Abom %02d | pursuit'%(i+1),(x,y,0));body.set_actor_scale3d(V(scale,scale,scale));_,channels=xf(body)
        for z in channels[6:9]:z.set_default(scale)
        prev=None
        for frame in sorted(set([*range(0,N,3),N-1])):
            t=frame/FPS;(x,y,h),_,_,_=pack(i,t);yaw=-math.degrees(h)+2.8*math.sin(t*1.2+i)
            for ch,v in zip(channels[:6],(x,y,0,0,0,yaw)):key(ch,frame,v)
        for name,asset in caches.items():
            ob=actor_cache('Abom %02d | '%(i+1)+name,asset);attach(ob,body);binding=seq.add_possessable(ob);track=binding.add_track(u.MovieSceneGeometryCacheTrack)
            # The wall lamps illuminate the metal probes. Only low reflected
            # water light reaches the cranium and ribs inside the silhouette.
            if name in ('Hide','Marrow','Alloy'):
                ob.get_geometry_cache_component().set_lighting_channels(False,True,False)
            section(track,-((i*9)%16),N,asset,1.04+(i%5)*.063)
        if i in (0,1,2,6):
            asset=load(B+'/Set/GC_Pack_Reach%02d'%(i+1))
            ob=actor_cache('Abom %02d | long silver probes'%(i+1),asset);attach(ob,body)
            track=seq.add_possessable(ob).add_track(u.MovieSceneGeometryCacheTrack)
            section(track,0,N,asset)
        if i in (0,1,3,6):
            ob=light('Flood reflected on abom %02d'%(i+1),(-80,-13,32),(.25,.35,.39),18 if i<2 else 9,148);c=ob.point_light_component;c.set_lighting_channels(False,True,False);c.set_cast_shadows(False);c.set_editor_property('source_radius',11);attach(ob,body)
    asset=load(B+'/Set/GC_Runner_Impact')
    def splashes(label,events,scale):
        for lane in range(3):
            ob=actor_cache(label+' | '+str(lane+1),asset);bind,channels=xf(ob);tr=bind.add_track(u.MovieSceneGeometryCacheTrack)
            for ch in channels[6:9]:ch.set_default(.0001)
            for f,x,y,h in events[lane::3]:
                end=min(N,f+21)
                section(tr,f,end,asset);yaw=-math.degrees(h)
                for axis,v in zip(channels,(x,y,11.75,0,0,yaw)):
                    if f>0:key(axis,f-1,v)
                    key(axis,f,v);key(axis,end-1,v)
                for axis,v in zip(channels[6:9],(scale,scale,scale)):
                    if f>0:key(axis,f-1,.0001)
                    key(axis,f,v);key(axis,end-1,v)
                    if end<N:key(axis,end,.0001)
    for side in ('Port','Starboard'):
        hits=[]
        for f in range(1,N):
            prev=ride[f-1]['feet'][side];cur=ride[f]['feet'][side]
            if prev['swing']>0 and cur['swing']==0:
                x,y,_=cur['ankle'];hits.append((f,x,y,cur['heading']))
        splashes('Runner displaced water | '+side,hits,1.04)
    for index in (0,1,2):
        hits=[];rate=1.04+(index%5)*.063
        # Two forward paws strike per cycle, at the leading ends of their stance windows.
        for f in range(2,N):
            def stride(ff):return (ff+((index*9)%16))*rate/16
            for side,phase in ((-1,.04),(1,.56)):
                if math.floor(stride(f)+phase)==math.floor(stride(f-1)+phase):continue
                (x,y,h),_,_,sc=pack(index,f/FPS);fw,rt=axes(h);x,y=delta(delta((x,y),fw,75*sc),rt,side*47*sc);hits.append((f,x,y,h))
        splashes('Claw wake | abom '+str(index+1),hits,.47 if index<2 else .35)
    for i,(x,y,z,hue) in enumerate(json.loads((S/'PursuitLights.json').read_text())):
        rgb=(1,.035,.013) if hue=='red' else (.13,.29,.38)
        ob=light('Caged utility %02d | '%i+hue,(x,y,z),rgb,166 if hue=='red' else 96,397 if hue=='red' else 329)
        c=ob.point_light_component;c.set_editor_property('source_radius',10.);c.set_cast_shadows(False)
SHOTS=[(0,24,'Cold open | skid down',25,5.6),(24,77,'The pack is already on him',27,4.8),(77,130,'Pressure on the controls',40,4.0),(130,179,'Something running in the wake',27,5.6),(179,256,'First junction | right',24,7.1),(256,316,'Water breaks under the skid',29,5.6),(316,384,'Over the saddle | look back',33,5.0),(384,457,'Second junction | left',25,7.1),(457,526,'Down at claw height',31,5.6),(526,588,'The lead abom closes',25,5.6),(588,679,'Third junction | counterturn',26,6.3),(679,752,'Spyder commits',38,4.5),(752,798,'The pack changes lanes',29,6.3),(798,860,'Last switch | right',25,7.1),(860,N,'Through the grate lights',27,5.6)]
def lens_focus(lo,frame,eye,at):
    distance_to_subject=math.dist(eye,at)
    if lo!=526:return distance_to_subject
    def ramp(value):
        k=max(0,min(value,1));return k*k*(3-2*k)
    pull=ramp((frame-(SCRAPE_FRAME-17))/17)*(1-ramp((frame-(SCRAPE_FRAME+8))/19))
    _,station,_,_=pack(2,frame/FPS);x,y,_=path(station+62,-287.6)
    return distance_to_subject+pull*(math.dist(eye,(x,y,108))-distance_to_subject)
def camera(lo,f,zrow):
    tm=f/FPS;s=distance(tm);x,y,z=zrow;line=next(row for row in SHOTS if row[0]==lo);q=(f-lo)/(line[1]-lo-1);q=q*q*(3-2*q)
    def tr(d,side,z):
        x,y,_=path(s+d,side);return(x,y,z)
    def hunter(i,ds,lat,z):
        _,a,b,_=pack(i,tm);x,y,_=path(a+ds,b+lat);return(x,y,z)
    if lo in (179,384,588,798):
        j=(179,384,588,798).index(lo);p,h,k,_=junctions[j];fw,rt=axes(h)
        # Each cut reveals a different silhouette of the intersection.
        if j==1:
            eye=(*delta(delta(p,rt,-k*(374-38*q)),fw,-225+52*q),126+25*q)
        elif j==2:
            eye=(*delta(delta(p,rt,k*(-284-86*q)),fw,397-49*q),368-32*q)
        else:
            eye=(*delta(delta(p,rt,-k*(342+31*q)),fw,300-76*q),292+27*q)
        aim=(.62 if j%2==0 else .72)
        interest=tr(-90-90*q,0,112)
        at=(aim*interest[0]+(1-aim)*p[0],aim*interest[1]+(1-aim)*p[1],109+7*q)
        return eye,at,-k*1.25*math.sin(q*math.pi)
    if lo==0:return tr(108-10*q,155+9*q,49+8*q),tr(-15,21,45+17*q),-2.9+1.5*q
    if lo==24:return tr(475+35*q,-114-12*q,118+20*q),tr(-6,0,146),-1.1+.9*q
    if lo==77:return tr(153,-69+10*q,z+89),tr(0,-5,z+98),-.6
    if lo==130:return tr(67,151-12*q,102-18*q),hunter(1,7,-34,89),-1.4
    if lo==256:return tr(38+21*q,211-15*q,75-8*q),tr(-15,25,29+4*q),1.2
    if lo==316:return tr(105+8*q,82-13*q,203),hunter(0,28,3,110),-.9
    if lo==457:return hunter(0,244,-76+14*q,48+13*q),hunter(1,10,-27,101),-1.8
    if lo==526:return tr(-2,167,83-11*q),hunter(0,9,-9,96),1.1
    if lo==679:return tr(146+18*q,52+11*q,199+6*q),tr(0,0,208),.6
    if lo==752:return hunter(1,260,-98+36*q,141),hunter(3,4,-2,91),-1.0
    # Fixed lens along the exit wall: Spyder and the first ranks overtake the camera.
    start=distance(36.0);x,y,h=path(start+1090,-180+18*q);eye=(x,y,135+15*q)
    return eye,tr(-62-300*q,0,113),-1.0*q

