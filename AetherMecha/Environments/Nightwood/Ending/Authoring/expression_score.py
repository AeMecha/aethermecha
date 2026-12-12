"""A phrase-level facial performance for the coastal and woodland reels."""
import bisect, gzip, json, math, struct, sys
from pathlib import Path
import unreal as u
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import B,load,save
from geography import ROOT,NW,timing
# A lift on a question, a little tension around the eyes at the darker verses,
# and a release at the end of a line. Horizontal and vertical eyelines in degrees.
poses={
 'quiet':(.10,.09,.02,.03, 1,-1), 'listen':(.20,.07,.02,.37, -4,3),
 'dream':(.36,.19,.00,.16, 3,2), 'warm':(.08,.50,.00,.08, -1,1),
 'lonely':(.64,.04,.00,.06, -3,-4), 'search':(.28,.06,.24,.39, 5,2),
 'afraid':(.32,.00,.48,.28, -4,0), 'resolve':(.16,.12,.48,.08, 1,3),
 'recall':(.26,.32,.03,.06, 3,-2), 'ask':(.41,.12,.02,.42, 0,3),
 'release':(.35,.19,.00,.01, -1,-4)}
phrases=[(0,'quiet'),(8,'listen'),(15,'dream'),(19,'recall'),(23,'listen'),(26,'warm'),(30,'lonely'),(34,'dream'),(36,'ask'),(41,'release'),(49,'quiet'),(57,'listen'),(61,'search'),(65,'ask'),(70,'resolve'),(74,'afraid'),(80,'listen'),(85,'recall'),(90,'dream'),(94,'warm'),(100,'resolve'),(106,'ask'),(109,'release'),(120,'quiet'),(134,'listen'),(143,'recall'),(149,'warm'),(154,'listen'),(159,'warm'),(166,'lonely'),(171,'afraid'),(177,'resolve'),(184,'listen'),(191,'ask'),(198,'dream'),(206,'warm'),(213,'resolve'),(218,'listen'),(224,'ask'),(230,'lonely'),(236,'listen'),(242,'search'),(248,'dream'),(253,'release'),(262,'quiet'),(272,'listen'),(279,'dream'),(284,'warm'),(290,'recall'),(297,'resolve'),(302,'lonely'),(307,'ask'),(312,'release'),(316,'listen'),(321,'warm'),(328,'lonely'),(335,'dream'),(341,'quiet'),(345,'ask'),(351,'release'),(354,'quiet')]
times=[t for t,p in phrases]
def phrase(t):
    i=max(0,min(len(times)-2,bisect.bisect_right(times,t)-1))
    k=max(0.,min(1.,(t-times[i])/(times[i+1]-times[i])));k=k*k*(3.-2.*k)
    a,b=[poses[phrases[j][1]] for j in (i,i+1)]
    return [v+(w-v)*k for v,w in zip(a,b)]
mesh=load(B+'/Performance/SK_Lhaeira_MoonTide')
anim=load(B+'/Performance/A_Lhaeira_Littoral');skeleton=anim.get_editor_property('skeleton')
ctrl=anim.controller
names=list(map(str,mesh.get_all_morph_target_names()))
channels={'BRW_Sorrow':(.58,0,0,0),'BRW_Joy':(0,.60,0,0),'BRW_Angry':(0,0,.45,0),'BRW_Surprised':(0,0,0,.55),
          'EYE_Sorrow':(.34,0,0,0),'EYE_Joy':(0,.30,0,0),'EYE_Angry':(0,0,.26,0),'EYE_Surprised':(0,0,0,.36),
          'MTH_Up':(0,.14,0,0),'MTH_Down':(.07,0,0,0)}
ctrl.open_bracket('Lhaeira | phrase acting and eyes',False)
for channel,weights in channels.items():
    k=next(n for n in names if n.endswith('Fcl_'+channel))
    ident=u.AnimationCurveIdentifier();ident.set_curve_identifier(k,u.RawCurveTrackTypes.RCT_FLOAT)
    if not u.AnimationLibrary.does_curve_exist(anim,k,u.RawCurveTrackTypes.RCT_FLOAT):assert ctrl.add_curve(ident,4,False)
    skeleton.add_curve_meta_data(k);skeleton.set_curve_meta_data_morph_target(k,True)
    keys=[];values=[]
    for i in range(math.ceil(timing['duration']*6)+1):
        t=i/6;state=phrase(t)
        voice=timing['voice'][min(len(timing['voice'])-1,round(t*len(timing['voice'])/timing['duration']))]
        v=sum(x*y for x,y in zip(weights,state))*(.9+.10*voice)
        keys.append(u.RichCurveKey(time=t,value=v,interp_mode=u.RichCurveInterpMode.RCIM_LINEAR));values.append(v)
    assert ctrl.set_curve_keys(ident,keys,False);print('FACIAL_RANGE',channel,min(values),max(values))
ref=json.loads((NW/'Source/cast_motion.json').read_text())['target']
with gzip.open(ROOT/'Source/coast.motion.gz','rb') as f:
    n=json.loads(f.read(struct.unpack('<I',f.read(4))[0]))['frames']
for side in 'LR':
    bone='J_Adj_'+side+'_FaceEye';local=ref[bone][1];worldq=u.Quat(*ref[bone][2][3:]);rest=u.Quat(*local[3:])
    rot=[]
    for i in range(n):
        t=i/30;*_,yaw,pitch=phrase(t+.16)
        # Face forward lies on +Y. Use a small shared fixation drift for both eyes.
        delta=u.Rotator(roll=pitch+.30*math.sin(t*.48),yaw=yaw+.39*math.sin(t*.67)).quaternion()
        rot.append(rest*u.Quat(-worldq.x,-worldq.y,-worldq.z,worldq.w)*delta*worldq)
    ctrl.add_bone_curve(bone,False)
    assert ctrl.set_bone_track_keys(bone,[u.Vector(*local[:3])]*n,rot,[u.Vector(1,1,1)]*n,False)
ctrl.close_bracket(False)
save(anim);save(skeleton)
print('EXPRESSION_SCORE_READY',n,anim.get_play_length())
