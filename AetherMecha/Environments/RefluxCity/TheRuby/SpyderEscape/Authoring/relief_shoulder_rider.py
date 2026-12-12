"""Track the climb in hull space and the released animal in tunnel space."""
import math,json
from pathlib import Path
import unreal as u
from relief_rider_cues import RELEASE,TOUCHDOWN

def stage_riders(root,pose,edit,clear):
    V=u.Vector
    files=Path(__file__).resolve().parents[1]/'Source/Relief'
    support=json.loads((files/'CastOffSupport.json').read_text())
    pivots=json.loads((files/'CastOffPivot.json').read_text())
    path={}; contacts=[]
    identity=u.Rotator().quaternion()
    def inverse(q):return u.Quat(-q.x,-q.y,-q.z,q.w)
    for j,(leave,land) in enumerate(zip(RELEASE,TOUCHDOWN)):
        base=root['Lock Nine standalone | Unit One hull climber '+str(j)]
        center=V(*pivots[str(j)]);start_hull,p,_,_=pose(leave)
        orient=start_hull.quaternion();start=p+orient.rotate_vector(center)
        # Carry the shoulder's lateral velocity through release. At this angle
        # negative tunnel X reads screen-right. The second rider lets go later.
        def rail(frame):
            h,loc,_,_=pose(frame)
            return loc+h.quaternion().rotate_vector(center)
        tangent=(rail(leave+1)-rail(leave-1))*12.
        assert tangent.x < -45., (j,leave,tangent)
        # The two shoulders throw diagonally down the flooded centre channel.
        # The dry verge starts at X=-624 and a low kerb crosses the far lane.
        speed=V(max(-160.,min(-80.,tangent.x*.46)),
                -348. if j==0 else -295.,131. if j==0 else 86.)
        print('CAST OFF direction',j,leave,tangent.to_tuple(),speed.to_tuple())
        def rotation_at(f):
            # The torso twists first, rolls onto one side and then loses its spin
            # against the concrete. The free claws continue countering the roll.
            sec=(f-leave)/24.;air=max(0.,min(1.,sec))
            spin=air+.10*(1-math.exp(-7.*max(0.,sec-1.)))
            rot=u.Rotator(roll=(56 if j==0 else -53)*spin,pitch=(68 if j==0 else -73)*spin,yaw=(34 if j==0 else -49)*spin)
            return orient*rot.quaternion()
        def sole(f):
            up=inverse(rotation_at(f)).rotate_vector(V(0,0,1)).to_tuple()
            return 2.-min(sum(v*w for v,w in zip(pt,up)) for pt in support[str(j)][f-leave])
        duration=(land-leave)/24.
        gravity=2*(start.z+speed.z*duration-sole(land))/duration**2
        rows=[];prev=None
        for f in range(485,562):
            h,p,_,_=pose(f);h=h.quaternion();q=identity;origin=V(0.,0.,0.)
            if f>leave:
                sec=(f-leave)/24.;over=max(0.,(f-land)/24.)
                dist=min(duration,sec)+(1-math.exp(-over*6.))/6.
                at=start+V(speed.x*dist,speed.y*dist,speed.z*sec-.5*gravity*sec**2)
                at.z=max(at.z,sole(f)) if f<land else sole(f)+6.5*math.sin(min(1.,over/.22)*math.pi)*math.exp(-6*over)
                q=inverse(h)*rotation_at(f)
                origin=inverse(h).rotate_vector(at-p)-q.rotate_vector(center)
            else:at=p+h.rotate_vector(center)
            if f==land:
                supports=[at+rotation_at(f).rotate_vector(V(*pt)) for pt in support[str(j)][f-leave]]
                supports.sort(key=lambda pt:pt.z)
                wet=[pt for pt in supports if pt.z<supports[0].z+6.]
                contacts.append((sum(v.x for v in wet)/len(wet),sum(v.y for v in wet)/len(wet),supports[0].z))
            if j==0:path[f]=at.to_tuple()
            rot=q.rotator();angles=[rot.roll,rot.pitch,rot.yaw]
            if prev:angles=[a+((b-a+180)%360-180) for a,b in zip(prev,angles)]
            rows.append((f,(*origin.to_tuple(),*angles,1.,1.,1.)));prev=angles
        edit(base,rows,0)
        for part in ('Hide','Marrow','Alloy','Eyes','Feelers'):
            b=root[f'Lock Nine standalone | Unit One hull {j} | '+part]
            track=b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0]
            for sec in list(track.get_sections()):track.remove_section(sec)
            name='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief/GC_LockNine_CastOff'+str(j)+part
            cache=u.load_asset(name);assert cache,name
            for lo,hi,start,rate in ((485,506,10.,11./21.),(506,562,21.,1.)):
                sec=track.add_section();sec.set_range(lo,hi);p=sec.params;p.geometry_cache_asset=cache
                p.first_loop_start_frame_offset=u.FrameNumber(round(start*1000));p.play_rate=rate;sec.params=p
            ch=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0]
            clear(ch)
            for f,v in ((0,False),(485,True),(562,False)):ch.add_key(u.FrameNumber(f),v)
    return path,contacts

