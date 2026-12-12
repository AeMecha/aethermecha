"""Brace Unit One on its feet and throw a shoulder rider clear of the cab."""
import math,unreal as u
from relief_cues import ramp

def install(body,actors,root,shot,key,clear,light,bounced):
    V=u.Vector
    def pose(f):
        brace=ramp(f,485,516);snap=ramp(f,517,539);settle=ramp(f,542,566)
        rebound=math.exp(-max(0,f-539)/12)*math.sin(max(0,f-539)*.31)*2.6
        hull=u.Rotator(roll=8*brace-21*snap+13*settle+rebound,
                       pitch=-7*brace+17*snap-10*settle,
                       yaw=29*brace-70*snap+41*settle)
        pivot=V(-405,1190,4)+V(0,0,160)-hull.quaternion().rotate_vector(V(0,0,160))
        origin=pivot+hull.quaternion().rotate_vector(V(152,-90,245))
        orientation=hull.quaternion()
        direction=orientation.rotate_vector(V(-.26,-.96,-.15))
        rot=u.MathLibrary.make_rot_from_yz(direction,orientation.rotate_vector(V(0,0,1)))
        return hull,pivot,rot,origin
    def chans(b):
        return b.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
    def edit(b,rows,start):
        ch=chans(b)
        for c in ch[:len(rows[0][1])]:
            for k in list(c.get_keys()):
                if k.get_time().frame_number.value>=start:c.remove_key(k)
        for f,v in rows:
            for c,x in zip(ch,v):key(c,f,x)
    def blank(b):
        tr=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)
        if tr:
            ch=tr[0].get_sections()[0].get_all_channels()[0];clear(ch);ch.set_default(False);ch.add_key(u.FrameNumber(0),False)
    for label,b in root.items():
        if label.startswith(('Unit One | advancing windshield stress','Unit One | purchase on the canopy',
           'Lock Nine standalone | Unit One hull ','Lock Nine standalone | Unit One runner ',
           'Lock Nine standalone | water lifted by the cab','Lock Nine standalone | Unit One displaced rail')):
            blank(b)
    # This extra belongs to the old reverse angle at the keeper's mark. Its body
    # crosses directly between the falling shoulder rider and the new low camera.
    for part in ('Hide','Marrow','Alloy','Eyes','Feelers'):
        blank(root['The gap | crossing stalker | '+part])
    for name in ('return','rail','under the jaw','unstable dash'):
        light('Unit One | '+name,[(0,0),(1487,0)])
    old='Lock Nine standalone | falling shell reflected in the drain'
    if old in root:light(old,[(0,0),(1487,0)])
    base=u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Edit/LS_Reflux_HoldLine_Performance')
    parent={str(b.get_display_name()):b for b in base.get_bindings() if not b.get_parent().is_valid()}
    leg='EX-47E 1 | planted work legs';edit(root[leg],[(0,(-405,1190,4,0,0,0)),(1487,(-405,1190,4,0,0,0))],0)
    hull='EX-47E 1 | graphite field conversion';gun='EX-47E 1 | integral plasma forearm'
    def before(b):
        return [max((k for k in c.get_keys() if k.get_time().frame_number.value<=478),key=lambda k:k.get_time().frame_number.value).get_value() for c in chans(parent[b])[:6]]
    hold=before(hull);gunhold=before(gun);hrows=[];grows=[];exc=[];lip=[];power=[]
    for f in [*range(479,566),678,868,1487]:
        h,p,r,g=pose(f);t=ramp(f,479,490)
        def mix(prev,p,r):
            ang=(r.roll,r.pitch,r.yaw)
            return tuple(a+(b-a)*t for a,b in zip(prev,p.to_tuple()))+tuple(a+((b-a+180)%360-180)*t for a,b in zip(prev[3:],ang))
        hv=mix(hold,p,h);gv=mix(gunhold,g,r)
        hrows.append((f,hv));grows.append((f,gv))
        at=V(*gv[:3]);q=u.Rotator(roll=gv[3],pitch=gv[4],yaw=gv[5]).quaternion()
        for rows,pt in ((lip,(13,170,13)),(exc,(2,129,15))):
            rows.append((f,(*(at+q.rotate_vector(V(*pt))).to_tuple(),0,0,0)))
        strength=.07*(1-ramp(f,479,485))
        power.append((f,strength))
    edit(root[hull],hrows,479);edit(root[gun],grows,479)
    mpc=next(t for t in body.find_tracks_by_type(u.MovieSceneMaterialParameterCollectionTrack) if t.get_editor_property('mpc').get_name()=='MPC_LockNinePlasma')
    sec=mpc.get_sections()[0]
    for f,val in power:
        if f>719:break
        for name,k in [('Excitation',val),('Discharge',0),('Seconds',f/24)]:sec.add_scalar_parameter_key(name,u.FrameNumber(f*1000),k,u.MovieSceneKeyInterpolation.LINEAR)
    for label,rows,gain in [('Exciter',exc,224),('Lip bounce',lip,415)]:
        b=root['Extraction arc | '+label];edit(b,rows,479)
        ch=next(t for child in b.get_child_possessables() for t in child.find_tracks_by_type(u.MovieSceneFloatTrack) if str(t.get_property_name())=='Intensity').get_sections()[0].get_all_channels()[0]
        for k in list(ch.get_keys()):
            if k.get_time().frame_number.value>=479:ch.remove_key(k)
        for f,q in power:key(ch,f,gain*q)
    from relief_shoulder_rider import stage_riders
    flight,contacts=stage_riders(root,pose,edit,clear)
    light('Unit One | return',[(0,0),(482,0),(489,590),(520,690),(553,510),(562,0)])
    def climbing(f,t):
        hull,p,_,_=pose(f)
        z=217.+64.*ramp(f,485,516)
        at=p+hull.quaternion().rotate_vector(V(9.,-141.,z))
        return ((-163.-24*t,827.+6*t,226.+11*t),at.to_tuple())
    shot(485,517,'purchase on the shoulder rail',37,climbing,6.3,lambda f,t:climbing(f,t)[1],(-.44,.27,(.91,.89,.85)))
    def follow(f):
        t=ramp(f,517,528)
        # Anticipate the heavier descent by half a frame. Follow the actual arc and
        # hold low long enough to see the claws check the slide after contact.
        weights=((-2,.12),(-1,.19),(0,.25),(1,.26),(2,.18))
        p=sum((V(*flight[max(517,min(561,f+k))])*w for k,w in weights),V())
        p.z+=9.+8.*ramp(f,552,561)
        p.x-=17.*(1-t)
        return p.to_tuple()
    def release(f,t):
        d=ramp(f,526,554)
        # Let the hull visibly reverse before following the foreground rider.
        hero=V(*follow(f));anchor=V(-405,1142,238)
        weight=.42+.58*ramp(f,526,546)
        return ((-144.-47*d,598.+198*d,247.-72*d), (anchor*(1.-weight)+hero*weight).to_tuple())
    shot(517,562,'throwing the shoulder clear',30,release,6.3,lambda f,t:follow(f),(-.42,.26,(.93,.88,.78)))
    # A cool service return separates the airborne foreclaws from the dark hull.
    mark=flight[542]
    bounced('return over the airborne claws',(mark[0]+118.,mark[1]+18.,mark[2]+76.),mark,
            (.58,.73,.85),(74,25),[(0,0),(484,0),(493,105),(519,132),(532,218),(548,205),(559,108),(562,0)])
    return contacts
