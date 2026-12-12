"""Build a separate performance cut, retaining the approved geography and set lighting."""
import json,sys
from pathlib import Path
import unreal as ue
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base.parent/'DistantSoulPhosphor/Authoring'))
import stage_walk as w,stage_passage as n
old=n.dest
n.dest=n.root+'/TakeTwo';n.data=base/'Source';n.renders=n.renders.parent/'TakeTwo';n.assets.make_directory(n.dest)
def mouth():
    clip=n.assets.load_asset(n.dest+'/A_Travelling_Lhaeira')
    mesh=n.assets.load_asset('/Game/AetherMecha/Characters/Lhaeira/SK_Lhaeira')
    names=list(map(str,mesh.get_all_morph_target_names()))
    c=clip.controller;c.open_bracket('Soprano line and wordless answers',False)
    nkeys=0
    for key,(times,values) in json.loads((n.data/'Soprano.json').read_text()).items():
        target=next((v for v in names if v.endswith(key)),None)
        if target is None:
            assert key.endswith('Close');continue
        i=ue.AnimationCurveIdentifier();i.set_curve_identifier(target,ue.RawCurveTrackTypes.RCT_FLOAT)
        assert c.set_curve_keys(i,[ue.RichCurveKey(time=t,value=v,interp_mode=ue.RichCurveInterpMode.RCIM_LINEAR) for t,v in zip(times,values)],False),target
        nkeys+=1
    assert nkeys>=5;c.close_bracket(False);assert n.assets.save_loaded_asset(clip,False)
def reframe(loc,start,end,kind):
    shots=w.plan[loc];out=[]
    for a,b,k in shots:
        if a<start:out.append((a,min(start,b),k))
        if b>end:out.append((max(a,end),b,k))
    w.plan[loc]=sorted([*out,(start,end,kind)])
for loc,items in {
        'Tunnel':[(0,377,'tracking'),(785,1370,'verse'),(1410,1705,'tracking')],
        'Forest':[(0,483,'portrait'),(648,1138,'three'),(1138,1507,'portrait'),(3478,3702,'verse')]
        }.items():
    for a,b,k in items:reframe(loc,a,b,k)
for loc in ('Tunnel','Forest'):
    merged=[]
    for a,b,k in w.plan[loc]:
        if merged and b-a<24:
            merged[-1]=(merged[-1][0],b,merged[-1][2])
        else:merged.append((a,b,k))
    assert all(b-a>=24 for a,b,k in merged)
    w.plan[loc]=merged
for loc,who in [('Tunnel','Jay'),('Forest','Lhaeira')]:
    w.stage(loc,who);label=loc+'Reveal';seq=n.assets.load_asset(n.dest+'/LS_'+label)
    seq.set_playback_end(5328);assert n.assets.save_loaded_asset(seq,False)
mouth()
for loc in ['Tunnel','Forest']:
    for original,suffix in [('Beauty','Lead'),('Matte','Key')]:
        label=loc+suffix;n.level(old+'/L_'+loc+original,label)
        name='LS_'+label
        seq=n.assets.load_asset(n.dest+'/'+name) if n.assets.does_asset_exist(n.dest+'/'+name) else n.tools.create_asset(name,n.dest,ue.LevelSequence,ue.LevelSequenceFactoryNew())
        for tr in list(seq.get_tracks()):seq.remove_track(tr)
        for b in list(seq.get_bindings()):b.remove()
        count=229
        seq.set_display_rate(ue.FrameRate(24,1));seq.set_playback_start(0);seq.set_playback_end(count)
        cuts=seq.add_track(ue.MovieSceneCameraCutTrack)
        if loc=='Tunnel':n.key_relay_lights(seq,n.set_relay_lighting())
        points=[];cam=n.camera(seq,cuts,'Wall approach' if loc=='Tunnel' else 'Water approach',0,count,n.travel(loc,0,0)[4])
        for j in range(count):
            u=j/(count-1)
            # Ease both ends of the existing camera path without a change of speed at the splice.
            u=.72*u+.28*u*u*u*(10-15*u+6*u*u)
            pos,rot,focus,quad,_=n.travel(loc,0,u)
            points.append(quad);n.key_camera(cam,j,j==0,pos,rot,focus)
        if suffix=='Lead':(n.data/(loc+'Lead.json')).write_text(json.dumps(points,separators=(',',':')))
        n.save_scene(seq);n.render_settings(label,loc)
print('TAKE_TWO_STAGED',flush=True)
