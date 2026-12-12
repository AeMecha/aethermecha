"""Let floating embers pass the sea portrait without briefly replacing an eye."""
from pathlib import Path
import sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
from geography import mark,body
from optics import camera

def protect_portrait(seq,scene,u):
    first,last=mark(191),mark(204)
    def soften(c,f,value):
        c.add_key(u.FrameNumber(f),float(value),interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    cache={}
    for f in range(first,last):
        pos,aim,lens,iris=camera('waterface',f,(first,last))
        x,y,z,yaw,roll,pitch=body(f)
        forward=(-math.sin(math.radians(yaw)),math.cos(math.radians(yaw)))
        center=u.Vector(x-140*forward[0],y-140*forward[1],z+13)
        cam=u.Vector(*pos);line=(center-cam);depth=line.length()
        cache[f]=(cam,line/depth,depth)
    total=0
    for binding in seq.get_bindings():
        if not binding.get_name().startswith('Amber mote '):continue
        idx=int(binding.get_name().rsplit(' ',1)[1])-1
        if not 305<=idx<382:continue
        actor=scene[binding.get_name()]
        section=binding.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0]
        channels=section.get_all_channels();scale=actor.get_actor_scale3d().x
        # The existing curves are linear, with a two-second spacing.
        curves=[]
        for ch in channels[:3]:
            curve={k.get_time().frame_number.value:k.get_value() for k in ch.get_keys()}
            curves.append(curve)
        weights=[]
        for f in range(first,last):
            a=f-f%48;s=(f-a)/48.
            p=u.Vector(*[(1-s)*curve[a]+s*curve[a+48] for curve in curves])
            cam,axis,depth=cache[f];q=p-cam;t=q.dot(axis)
            if t<=1:
                weights.append(1.);continue
            dist=(q-axis*t).length()*depth/t
            # A shallow-focus ember has a larger disk if it passes near the lens.
            penumbra=9.+min(11.,abs(depth-t)*.055)
            x=max(0.,min(1.,(dist-9.)/penumbra))
            weights.append(.045+.955*x*x*(3.-2.*x))
        if min(weights)>.997:continue
        for ch in channels[6:9]:
            for j in sorted({0,len(weights)-1,*range(0,len(weights),3)}):
                soften(ch,first+j,scale*weights[j])
            soften(ch,first-1,scale);soften(ch,last,scale)
        total+=1
    return total

if __name__=='__main__':
    import unreal as u
    from build_assets import B,load,save
    L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
    assert L.load_level(B+'/L_Nightwood_TidalReach')
    seq=load(B+'/Performance/LS_TheDoor_Ending')
    result=protect_portrait(seq,{a.get_actor_label():a for a in A.get_all_level_actors()},u)
    assert result>0,result
    save(seq)
    print('PORTRAIT_CLEAR',result)
