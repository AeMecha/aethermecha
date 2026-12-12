"""Track the continuing strides, face lights and cameras on the duet's original clock."""
import math,struct,gzip,json,sys
from pathlib import Path
import unreal as ue
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage_passage as n
V=ue.Vector
end=5506
project=n.data.parents[1]
def read(path):return json.loads(path.read_text())
plan=read(project/'DistantSoulCounterpoint/Source/cut.json')

def bake(name):
    clip=n.copy_asset(n.root+'/Counterpoint/A_DistantSoul_'+name,'A_Travelling_'+name)
    ctrl=clip.controller;ctrl.open_bracket('Continuous duet stride',False)
    with gzip.open(n.data/(name+'.gz'),'rb') as fd:
        h=json.loads(fd.read(struct.unpack('<I',fd.read(4))[0]));N=h['frames']
        scale=[V(1,1,1)]*N
        for b in h['bones']:
            rows=list(struct.iter_unpack('<7f',fd.read(28*N)))
            assert ctrl.set_bone_track_keys(b,[V(*r[:3]) for r in rows],[ue.Quat(*r[3:]) for r in rows],scale,False),b
    if name=='Lhaeira':
        vals=list(struct.iter_unpack('<4f',(n.data/'head.f32').read_bytes()))
        for i,axis in enumerate('XYZW'):
            ident=ue.AnimationCurveIdentifier();ident.set_curve_identifier('MouthHead'+axis,ue.RawCurveTrackTypes.RCT_FLOAT)
            assert ctrl.set_curve_keys(ident,[ue.RichCurveKey(time=f/30,value=q[i],interp_mode=ue.RichCurveInterpMode.RCIM_LINEAR) for f,q in enumerate(vals)],False)
    ctrl.close_bracket(False);assert n.assets.save_loaded_asset(clip,False)
    return clip

def reset_transform(binding,count):
    for tr in list(binding.get_tracks()):
        if isinstance(tr,ue.MovieScene3DTransformTrack):binding.remove_track(tr)
    sc=binding.add_track(ue.MovieScene3DTransformTrack).add_section();sc.set_range(0,count+1)
    ch=sc.get_all_channels()
    for c in ch[6:]:c.set_default(1.)
    return ch
def moving(binding,actor,route,rate,offset,turn=False):
    count=math.ceil(end*rate);ch=reset_transform(binding,count)
    rr=actor.get_actor_rotation()
    for c,x in zip(ch[3:6],[rr.roll,rr.pitch,0 if turn else rr.yaw]):c.set_default(x)
    for k in sorted(set([*range(0,count+1,3),count])):
        f=k/rate;i=min(int(f),len(route)-2);p=max(0,min(1,f-i))
        pos=[n.mix(a,b,p) for a,b in zip(route[i],route[i+1])]
        for axis in range(3):
            ch[axis].add_key(ue.FrameNumber(k),pos[axis]+offset[axis],interpolation=ue.MovieSceneKeyInterpolation.LINEAR)
        if turn:ch[5].add_key(ue.FrameNumber(k),pos[3],interpolation=ue.MovieSceneKeyInterpolation.LINEAR)

shots={'verse':(233,208,-10,7,149,152,47),'portrait':(183,170,12,-4,153,157,55),'whisper':(138,126,6,0,149,150,58),
       'three':(342,304,-19,-7,118,134,43),'groove':(477,450,16,2,105,126,35),'full':(525,497,-9,6,109,128,36),
       'path':(530,515,5,-7,93,112,35),'wide':(647,602,-12,5,163,182,33),'tracking':(428,384,-25,-7,111,130,34),
       'rear':(560,520,173,159,148,163,35),'shoes':(258,228,-22,-10,36,42,41)}
drums=read(project/'DistantSoulUndergrowth/Source/drums.json')
def stage(loc,name):
    forest=loc=='Forest';label=loc+'Reveal';n.level(n.root+'/Voices/L_DistantSoul_'+loc,label)
    world=n.ws.get_editor_world();found={a.get_actor_label():a for a in n.actors.get_all_level_actors()}
    seq=n.copy_asset(n.root+'/Voices/LS_DistantSoul_'+loc,'LS_'+label)
    rig=n.copy_asset(n.root+'/Voices/LS_DistantSoul_'+loc+'Environment','LS_'+label+'Environment')
    for tr in list(seq.get_tracks()):
        if isinstance(tr,ue.MovieSceneSubTrack):tr.get_sections()[0].set_sequence(rig)
        if isinstance(tr,ue.MovieSceneCameraCutTrack):seq.remove_track(tr)
    for b in list(seq.get_bindings()):
        if str(b.get_name())=='CameraComponent' or b.get_parent().is_valid() or b.get_possessed_object_class()==ue.CineCameraActor.static_class():b.remove()
    for obj in (rig,seq):
        for b in list(obj.get_bindings()):
            if b.get_parent().is_valid() or obj.locate_bound_objects(b,world):continue
            new=obj.add_possessable(found[str(b.get_name())]);b.move_binding_contents(new);b.remove()
        assert all(obj.locate_bound_objects(b,world) for b in obj.get_bindings())
    seq.set_playback_start(0);seq.set_playback_end(end)
    clip=bake(name);route=read(n.data/(name+'.json'));speed=plan['speed'][name]
    # All practical lighting stays on the musical clock. Only the equipment
    # that travels with its performer receives the new position.
    offsets={'Jay | lower line':(0,0,0),'Warm reflected key':(-115,145,209),'Transit eye light':(60,144,156),
             'Cold shoulder edge':(94,-120,208),'Red spill on Jay':(-92,119,178),
             'Red rim on work jacket':(92,-87,184),'Last reflection across cheek':(84,41,165)}
    changed=set()
    for obj,rate in ((seq,1.),(rig,speed)):
        for b in list(obj.get_bindings()):
            labelb=str(b.get_name())
            song=[tr for tr in b.get_tracks() if isinstance(tr,ue.MovieSceneSkeletalAnimationTrack)]
            for tr in song:
                for sc in tr.get_sections():
                    params=sc.params;params.animation=clip;sc.params=params
            if not any(isinstance(tr,ue.MovieScene3DTransformTrack) for tr in b.get_tracks()):continue
            if not forest and obj==rig and labelb in offsets:
                moving(b,found[labelb],route,rate,offsets[labelb]);changed.add(labelb)
            elif not forest and obj==seq and labelb=='Light from the other side':
                moving(b,found[labelb],route,rate,(-115,145,201));changed.add(labelb)
            elif forest and obj==seq and labelb in ('Lhaeira | forest song','Singing lights and passing mist | trail'):
                moving(b,found[labelb],route,rate,(0,0,0),labelb=='Lhaeira | forest song');changed.add(labelb)
    assert ('Lhaeira | forest song' if forest else 'Jay | lower line') in changed,changed
    cuts=seq.add_track(ue.MovieSceneCameraCutTrack)
    sections=[]
    for a,b,kind in plan[loc]:
        if a>=end:continue
        if a<5184:sections.append((a,min(5184,b),kind))
        if b>5430:sections.append((max(5430,a),min(end,b),kind))
    sections.append((5184,5430,'reveal'));sections.sort()
    assert all(a[1]==b[0] for a,b in zip(sections,sections[1:])) and sections[-1][1]==end
    for a,b,kind in sections:
        spec=shots.get(kind)
        lens=spec[-1] if spec else (48 if forest else 45) if kind=='reveal' else 36 if kind in ('roots','sign') else 29
        c=n.camera(seq,cuts,f'{name} {a} | {kind}',a,b,lens)
        near=[(s,h) for s,h in drums if a/24-.35<s<b/24+.35]
        strength=.13 if kind in ('tracking','arcade','rear','full') else .035
        def accent(t):return sum(v*.5*(1+math.erf((t-sec)/.10)) for sec,v in near)
        lo=a/24;hi=(b-1)/24;start=accent(lo);den=hi-lo+strength*(accent(hi)-start)
        for i in sorted(set([*range(a,b,3),b-1])):
            e=n.eased((i/24-lo+strength*(accent(i/24)-start))/den)
            x,y,z,yaw,hx,hy,hz=route[i];p=V(x,y,z)
            if kind=='reveal':
                angle=math.radians(n.mix(7 if forest else -13,-7 if forest else -3,e))
                dist=n.mix(204 if forest else 248,183 if forest else 220,e)
                locn=p+V(dist*math.sin(angle),dist*math.cos(angle),hz+1)
                aim=p+V(hx*.85,hy*.90,hz-(7 if forest else 12))
            elif spec:
                d0,d1,r0,r1,z0,z1,_=spec;angle=math.radians(n.mix(r0,r1,e));dist=n.mix(d0,d1,e)
                close=kind in ('verse','portrait','whisper')
                look=(hz+(2 if kind=='whisper' else -1.8 if kind=='portrait' else -9)) if close else (128 if kind=='three' else 109 if kind=='tracking' else 32 if kind=='shoes' else 87)
                if not forest and not close and kind!='shoes':look+=5
                locn=p+V(math.sin(angle)*dist,math.cos(angle)*dist,n.mix(z0,z1,e)+(.60*(hz-(141 if forest else 151)) if close else 0))
                aim=p+V(hx*(.77 if close else .34),hy*(.88 if close else .25),look)
            elif kind=='line':
                station=min((1090,3760,5330,7370),key=lambda q:abs(q-route[(a+b)//2][1]-280));locn=V(-92+47*e,station-593+114*e,75+51*e);aim=V(0,station,156)
            elif kind=='sign':locn=V(-140+48*e,1590,174);aim=V(-476,1813,253)
            elif kind=='roots':
                station=min((3730,4520,5270,5910,6520,7120),key=lambda q:abs(q-route[(a+b)//2][1]-215));locn=V(-98-52*e,station-431+62*e,104+20*e);aim=V(-337,station+38,143)
            elif kind=='pond':locn=V(154-36*e,247-40*e,182+21*e);aim=V(70,-500,138)
            elif kind=='ruins':locn=p+V(84-52*e,445-84*e,180+24*e);aim=p+V(-19,-133-78*e,129+14*e)
            elif kind=='arcade':locn=p+V(-37+49*e,-429+75*e,114+27*e);aim=p+V(13,173+63*e,140+20*e)
            else:raise ValueError(kind)
            rr=ue.MathLibrary.find_look_at_rotation(locn,aim)
            n.key_camera(c,i,i==a,locn,rr,(locn-aim).length())
    found['Distant Soul | '+loc].set_sequence(seq)
    assert n.assets.save_loaded_asset(rig,False);n.save_scene(seq);n.render_settings(label,loc)
    print('TRAVELLING',loc,sorted(changed),len(sections),flush=True)
if __name__=='__main__':
    for loc,who in [('Tunnel','Jay'),('Forest','Lhaeira')]:stage(loc,who)
