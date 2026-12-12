"""Unit One's canopy holds. The load migrates over its outboard sole and onto the rail bed."""
import math
import unreal as u
from relief_cues import ramp,BLAST
V=u.Vector
D='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/'
S=D.rsplit('/Relief/',1)[0]+'/Set/'
PARTS=('Hide','Marrow','Alloy','Eyes','Feelers')

def install(body,actors,root,A,shot,bounced,key,clear):
    def section(b,kind):
        tr=next(iter(b.find_tracks_by_type(kind)),None) or b.add_track(kind)
        return next(iter(tr.get_sections()),None) or tr.add_section()
    def visible(b,events):
        s=section(b,u.MovieSceneVisibilityTrack);s.set_range(0,1488);c=s.get_all_channels()[0];clear(c)
        for f,on in events:c.add_key(u.FrameNumber(f),on)
    def spawn(name,kind,parent=None):
        name='Lock Nine standalone | '+name
        o=actors.get(name) or A.spawn_actor_from_class(kind,V())
        o.set_actor_label(name);o.set_folder_path('Lock Nine/Standalone');o.root_component.set_mobility(u.ComponentMobility.MOVABLE)
        if parent:
            rule=u.AttachmentRule.SNAP_TO_TARGET;o.attach_to_actor(parent,'',rule,rule,rule,False)
        return o,root.get(name) or body.add_possessable(o)
    def track(b,rows,replace=0):
        s=section(b,u.MovieScene3DTransformTrack);s.set_range(0,1488);chs=s.get_all_channels()
        for c in chs[:len(rows[0][1])]:
            for k in list(c.get_keys()):
                if k.get_time().frame_number.value>=replace:c.remove_key(k)
        for f,values in rows:
            for ch,val in zip(chs,values):key(ch,f,val)
    def cached(name,parent,asset,start,end,rate=1.,phase=0):
        o,b=spawn(name,u.GeometryCacheActor,parent);cache=u.load_asset(asset);assert cache,asset
        c=o.get_geometry_cache_component();c.set_geometry_cache(cache);c.set_lighting_channels(True,True,False)
        o.set_actor_hidden_in_game(True);visible(b,[(0,False),(start,True),(end,False)])
        s=section(b,u.MovieSceneGeometryCacheTrack);s.set_range(start,end)
        p=s.params;p.geometry_cache_asset=cache;p.play_rate=rate;p.first_loop_start_frame_offset=u.FrameNumber(phase*1000);s.params=p
    def transform(f):
        settle=max(0.,f-541)
        if f<516:deg=3.2*ramp(f,483,496)-5.7*ramp(f,496,509)+8.1*ramp(f,507,516)
        elif f<=541:
            t=(f-516)/25;deg=5.6+76.4*(.22*t+.78*t*t)
        else:deg=82.-7.1*math.sin(settle*.44)*math.exp(-settle*.133)
        rad=math.radians(deg);sn=math.sin(rad);cs=math.cos(rad)
        # Contact transfers from the foot to the left shoulder once the hip passes the sole.
        height=max(120*sn,173*sn-65*cs,196*sn-235*cs,0.)
        xyz=V(-405-120*(1-cs)-12*ramp(f,539,548),1190+6*ramp(f,498,526),4+height)
        return xyz,u.Rotator(pitch=deg,roll=2.5*ramp(f,506,535),yaw=-4.7*ramp(f,491,533))
    hullname='EX-47E 1 | graphite field conversion';hull=actors[hullname]
    legname='EX-47E 1 | planted work legs';leg=actors[legname];leg.root_component.set_mobility(u.ComponentMobility.MOVABLE)
    lb=root.get(legname) or body.add_possessable(leg)
    frames=[*range(481,566),618,868,1487];poses=[(f,*transform(f)) for f in frames]
    rows=[(f,(*pos.to_tuple(),r.roll,r.pitch,r.yaw)) for f,pos,r in poses]
    track(root[hullname],rows,481);track(lb,[(0,(-405,1190,4,0,0,0)),(480,(-405,1190,4,0,0,0))]+rows)
    # Independent weapon mount uses the last world aim as the starting orientation.
    gun=root['EX-47E 1 | integral plasma forearm'];gcs=section(gun,u.MovieScene3DTransformTrack).get_all_channels()
    old=[]
    for c in gcs[3:6]:
        old.append(max((k for k in c.get_keys() if k.get_time().frame_number.value<=480),key=lambda k:k.get_time().frame_number.value).get_value())
    source=u.Rotator(roll=old[0],pitch=old[1],yaw=old[2]).quaternion()
    gunrows=[];last=None
    for f,pos,r in poses:
        q=r.quaternion();pt=pos+q.rotate_vector(V(152,-90,245))
        b=(q*source).rotator();angles=[b.roll,b.pitch,b.yaw]
        if last:angles=[old+(a-old+180)%360-180 for a,old in zip(angles,last)]
        last=angles;gunrows.append((f,(*pt.to_tuple(),*angles)))
    track(gun,gunrows,481)
    for j in (0,1):visible(root['Unit One | advancing windshield stress '+str(j)],[(0,False)])
    # Each character has its own point of purchase and arrives from below it.
    # Local +X becomes the upper flank when the machine falls to port.
    grips=[((101,-86,220),55,.70,472),((144,14,273),90,.78,480),((86,93,310),145,.74,489),
           ((-31,103,265),176,.67,471),((90,-103,352),44,.61,499),((165,68,136),119,.72,487),
           ((-84,-79,258),-40,.65,493)]
    for j,(contact,yaw,size,start) in enumerate(grips):
        base,b=spawn('Unit One hull climber '+str(j),u.TargetPoint,hull)
        q=u.Rotator(yaw=yaw).quaternion();center=q.rotate_vector(V(-18,-147,250)*size)
        p=V(*contact)-center
        rows=[]
        for f in range(start,880,3):
            k=ramp(f,start,start+29);load=ramp(f,522,541);lift=math.sin((f-start)*.088+j)*2.
            rows.append((f,(p.x,p.y,p.z-(1-k)*(89+8*(j%3))+lift-7*load,0,0,yaw,size,size,size)))
        track(b,rows)
        for part in PARTS:cached('Unit One hull %d | '%j+part,base,D+'GC_Rail_Purchase'+part,start,878,.68+.037*j,(j*11)%38)
    # Two near-floor runners rush past the falling shoulder, then scramble up the exposed flank.
    for j,(x,y,dx,dy,endz,start) in enumerate([(-940,835,138,251,66,496),(-973,1447,213,-153,81,497),(-543,803,-62,291,55,506),(-734,1615,89,-264,75,495)]):
        base,b=spawn('Unit One ground rush '+str(j),u.TargetPoint)
        rows=[]
        for f in range(start,880,2):
            t=min(1,max(0,(f-start)/(562-start)));after=ramp(f,552+j*2,584+j*2)
            move=t*(2-t)*.62+t*.38
            pt=(x+dx*move+(17 if j%2 else -11)*after,y+dy*move+7*after,5+endz*after)
            yaw=-math.degrees(math.atan2(dx,dy))
            rows.append((f,(*pt,12*after,0,yaw,.74,.74,.74)))
        track(b,rows)
        for part in PARTS:cached('Unit One runner %d | '%j+part,base,S+'GC_Pack_'+part,start,563+j*2,.97+j*.054,(4+j*5)%16)
    for j,(part,x,y,scale) in enumerate([('Grit',-743,1149,1.65),('Metal',-756,1174,1.48),('Grit',-813,1218,1.18)]):
        base,b=spawn('Unit One rail impact '+str(j),u.TargetPoint)
        base.set_actor_location(V(x,y,4),False,False);base.set_actor_rotation(u.Rotator(yaw=j*97),False);base.set_actor_scale3d(V(scale,scale,scale))
        cached('Unit One displaced rail '+str(j),base,D+'GC_LockNine_Deck'+part,541+j//2,580,1.)
    from relief_topple_wake import install as kick_up_water
    kick_up_water(body,actors,root,A,key,clear)
    def surround(f,e):return ((-69-50*e,682-16*e,156+26*e),(-390-28*e,1182,207+21*e))
    shot(485,517,'under the load at the window',30,surround,5.6,lambda f,e:(-399,1092,255),(-.26,.38,(.92,.87,.8)))
    def fall(f,e):
        t=max(0.,(f-541)/24);kick=math.exp(-5.7*t)*math.sin(34*t)
        return ((-196-54*e+6*kick,659+21*e,335-5*e+10*kick),(-431-169*ramp(f,517,543),1173,192-71*ramp(f,519,545)-3*kick))
    shot(517,562,'the rider on the hinge',26,fall,5.,lambda f,e:(-451-225*e,1162,149),(-.26,.57,(.94,.87,.78)))
    bounced('falling shell reflected in the drain',(-847,893,298),(-645,1192,179),(.49,.64,.79),(195,116),
            [(0,0),(480,0),(485,1540),(526,1910),(541,3330),(548,1810),(561,1500),(563,0)])
    for o in A.get_all_level_actors():
        if o.get_actor_label()=='Lock Nine standalone | falling shell reflected in the drain':o.light_component.set_attenuation_radius(850.)

