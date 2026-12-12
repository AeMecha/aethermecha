"""Initialize moving parts at their first marks and bring the tunnel out of blackout."""
import unreal as u,json,math
from pathlib import Path
def finish(seq,actors):
    N=seq.get_playback_end();data=json.loads((Path(__file__).resolve().parents[1]/'Source/Ride.json').read_text())[0]
    labels={a.get_actor_label():a for a in actors};V=u.Vector
    def rest(which,p,r):
        ob=labels['Sump runner | '+which];tr=u.Transform();tr.translation=V(*p);tr.rotation=r.quaternion();ob.set_actor_relative_transform(tr,False,True)
    sk=labels['Spyder | on the runner'].skeletal_mesh_component
    state=sk.get_editor_property('animation_data');state.set_editor_property('anim_to_play',u.load_asset('/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Performance/A_Spyder_Saddle'))
    state.set_editor_property('saved_looping',False);state.set_editor_property('saved_playing',False);state.set_editor_property('saved_position',0.);sk.set_editor_property('animation_data',state)
    rest('isolated saddle',data['center'],u.Rotator(roll=data['pitch'],pitch=data['bank'],yaw=0))
    for side,leg in data['feet'].items():
        for part,k,e in [('Upper','hip','knee'),('Lower','knee','ankle'),('Foot','ankle',None)]:
            p=leg[k]
            if e:
                x,y,z=[(q-b)/86 for b,q in zip(p,leg[e])];h=math.sqrt(2*(1-z));r=u.Quat(y/h,-x/h,0,(1-z)/h).rotator()
            else:r=u.Rotator(roll=leg['toe'],pitch=0,yaw=0)
            rest(side+' '+part,p,r)
    for t in list(seq.find_tracks_by_type(u.MovieSceneFadeTrack)):seq.remove_track(t)
    tr=seq.add_track(u.MovieSceneFadeTrack);tr.set_display_name('From the outage into the last service bore');sec=tr.add_section();sec.set_range(-24,N);ch=sec.get_all_channels()[0];ch.set_default(1.);ch.add_key(u.FrameNumber(-24),1.)
    for f in range(4):
        k=f/3;ch.add_key(u.FrameNumber(f),1.-k*k*(3.-2*k),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    for f in range(N-29,N):
        k=(f-N+29)/28;ch.add_key(u.FrameNumber(f),k*k*(3.-2*k),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    # The image is held at full exposure between these two ramps.
    assert u.EditorAssetLibrary.save_loaded_asset(seq,False)

