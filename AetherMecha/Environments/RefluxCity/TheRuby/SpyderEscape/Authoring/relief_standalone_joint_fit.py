"""Soften isolated arm collapses on the exposed civilian and keeper performances."""
import math
import unreal as u

# Frame ranges in the individual 24 fps source performances.
WINDOWS = {
    'A_VR_Resident14': [(368,401)],
    'A_VR_Resident16': [(119,140)],
    'A_Rail_KeeperReport': [(536,555)],
    'A_Rail_LineInsert': [(536,555)],
    'A_SoloKeeperPassage': [(571,591)],
    'A_Watch_Breach1': [(105,202),(570,606)],
}


def unit(v):
    n=math.sqrt(sum(x*x for x in v))
    return tuple(x/max(n,1.e-12) for x in v)


def qmul(a,b):
    x,y,z,w=a; X,Y,Z,W=b
    return (w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W,w*W-x*X-y*Y-z*Z)


def inv(q):return (-q[0],-q[1],-q[2],q[3])


def rotate(q,v):return qmul(qmul(q,(*v,0.)),inv(q))[:3]


def dot(a,b):return sum(x*y for x,y in zip(a,b))


def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def fade(f,lo,hi):
    t=max(0.,min(1.,(f-lo)/4.,(hi-f)/4.))
    return t*t*(3.-2.*t)


def soften(q,axis_in,axis_out,onset,ceiling,weight):
    # Roll about the bone is preserved. Only correct the swing that folds
    # the two limb segments into one another.
    a,b=unit(axis_in),unit(axis_out)
    angle=math.acos(min(1.,max(-1.,dot(a,b))))
    excess=angle-math.radians(onset)
    if excess<=0.:return q
    span=math.radians(ceiling-onset)
    half=.5*(excess-span*(1.-math.exp(-excess/span)))*weight
    axis=unit(cross(b,a))
    return unit(qmul((*[v*math.sin(half) for v in axis],math.cos(half)),q))


def install(seq,folder):
    lib=u.EditorAssetLibrary;ex=u.AnimPoseExtensions;opt=u.AnimPoseEvaluationOptions()
    loc=u.AnimPoseSpaces.LOCAL;world=u.AnimPoseSpaces.WORLD
    swaps={}
    for name,windows in WINDOWS.items():
        src=lib.load_asset(folder+name);assert src,name
        path=folder+'A_LockNineFit_'+name[2:]
        dst=lib.load_asset(path) if lib.does_asset_exist(path) else lib.duplicate_asset(folder+name,path)
        total=round(src.get_play_length()*24)+1
        frames=[ex.get_anim_pose_at_time(src,f/24.,opt) for f in range(total)]
        controller=dst.controller;controller.open_bracket('Comfortable bends on the runner and keeper doubles',False)
        for side in 'LR':
            bones=['J_Bip_'+side+'_'+tag for tag in ('UpperArm','LowerArm','Hand','Middle1')]
            # Smooth only the brief problem windows. Carry the captured shoulder,
            # fingers, grip orientation and the rest of each performance through.
            data=[[ex.get_bone_pose(p,b,loc) for b in bones] for p in frames]
            sources=[[tuple(x.rotation.to_tuple()) for x in row] for row in data]
            tracks={b:([],[],[]) for b in bones[1:3]}
            for f,pose in enumerate(frames):
                amount=max(fade(f,*window) for window in windows)
                fore,hand=sources[f][1:3]
                if amount>0.:
                    smoothed=[]
                    for j in (1,2):
                        original=sources[f][j];samples=[]
                        for off,wt in zip(range(-2,3),(1,4,6,4,1)):
                            q=sources[min(total-1,max(0,f+off))][j]
                            samples.append((q,wt*(1 if dot(q,original)>=0 else -1)))
                        avg=unit([sum(q[k]*wt for q,wt in samples) for k in range(4)])
                        smoothed.append(unit([v+(h-v)*amount for v,h in zip(original,avg)]))
                    upper=tuple(ex.get_bone_pose(pose,bones[0],world).rotation.to_tuple())
                    def segment(j,q):
                        return rotate(q,data[f][j].translation.to_tuple())
                    arm=segment(1,upper);parent=qmul(upper,smoothed[0])
                    corrected=soften(parent,arm,segment(2,parent),129.,141.,amount)
                    fore=qmul(inv(upper),corrected)
                    # A softened elbow should not add another roll to the wrist.
                    palm=qmul(parent,smoothed[1])
                    wrist=soften(palm,segment(2,corrected),segment(3,palm),48.,61.,amount)
                    hand=qmul(inv(corrected),wrist)
                for j,rot in ((1,fore),(2,hand)):
                    tr=data[f][j];bucket=tracks[bones[j]]
                    bucket[0].append(tr.translation);bucket[1].append(u.Quat(*rot));bucket[2].append(tr.scale3d)
            for bone,(p,q,s) in tracks.items():
                assert controller.set_bone_track_keys(bone,p,q,s,False),bone
        controller.close_bracket(False)
        assert lib.save_loaded_asset(dst,False)
        swaps[name]=dst
    for binding in seq.get_bindings():
        for track in binding.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
            for sec in track.get_sections():
                params=sec.params
                if params.animation and params.animation.get_name() in swaps:
                    params.animation=swaps[params.animation.get_name()]
                    sec.params=params

