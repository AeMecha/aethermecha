"""Check the locked wordmark, the Sixth Alarm frame match, old playback seam and final stereo mix."""
from pathlib import Path
from walker_cues import CUES
import json, subprocess
import numpy as np
from PIL import Image
from scipy.io import wavfile
out=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/BoardingBay')
source=Path(__file__).resolve().parents[1]/'Source'
def frame(i,folder='FramesReview',size=(960,402)):
    with Image.open(out/folder/f'{i:06d}.jpeg') as im:
        im.draft('RGB',size)
        return np.asarray(im.convert('RGB').resize(size),dtype=float)
# Identify the lettering from the clean/titled pair, and verify both ramps on that same mask.
d=abs(frame(1680)-frame(1680,'FramesCleanTail')).max(2)
mask=(d>74);mask[:165]=False;mask[237:]=False
ys,xs=mask.nonzero();center=((xs.min()+xs.max())/2,(ys.min()+ys.max())/2)
assert max(abs(center[0]-479.5),abs(center[1]-200.5))<1.8,center
def opacity(f):return float(abs(frame(f)-frame(f,'FramesCleanTail')).max(2)[mask].mean())
ramp=[opacity(f) for f in (1440,1470,1500,1530,1560,1680,1740,1752,1764,1775)]
assert ramp[0]<8 and all(a+3<b for a,b in zip(ramp[:4],ramp[1:5])),ramp
assert abs(ramp[4]-ramp[5])<12 and abs(ramp[5]-ramp[6])<12
assert all(a>b+4 for a,b in zip(ramp[6:-1],ramp[7:])) and ramp[-1]<9
hold_motion=abs(frame(1600)-frame(1700))[~mask].mean();assert hold_motion>.35
# Decode all 48 original alarm tiles and compare them in display space.
errors=[]
for group in range(6):
    atlas=Image.open(source/f'T_BG_Alarm_{group}.png').convert('RGB')
    for j in range(8):
        x,y=(j%2)*1920,(j//2)*804
        expected=np.asarray(atlas.crop((x,y,x+1920,y+804)).resize((320,134)),dtype=float)
        errors.append(abs(expected-frame(1944+group*8+j,size=(320,134))).mean())
assert max(errors)<1.8,max(errors)
# The camera now pans across hard roof edges and railings. Check continuity
# through the tilt with individual landmarks tracked in both directions.
import cv2
cv2.setNumThreads(2)
before=frame(504,size=(640,268));motion=[];survival=[];reprojection=[]
for f in range(505,696):
    cur=frame(f,size=(640,268))
    motion.append(float(abs(cur-before).mean()))
    gray0=cv2.cvtColor(before.astype('uint8'),cv2.COLOR_RGB2GRAY)
    gray1=cv2.cvtColor(cur.astype('uint8'),cv2.COLOR_RGB2GRAY)
    features=cv2.goodFeaturesToTrack(gray0,220,.007,6.)
    assert features is not None and len(features)>=25,(f,'too few visible landmarks')
    pts,ok,err=cv2.calcOpticalFlowPyrLK(gray0,gray1,features,None,winSize=(27,27),maxLevel=4)
    back,ok2,_=cv2.calcOpticalFlowPyrLK(gray1,gray0,pts,None,winSize=(27,27),maxLevel=4)
    residual=np.linalg.norm(back-features,axis=2).ravel()
    valid=ok.ravel().astype(bool)&ok2.ravel().astype(bool)&(residual<1.5)&(err.ravel()<30)
    count=np.count_nonzero(valid);survival.append(count/len(features))
    assert count>=20 and survival[-1]>.28,(f,count,survival[-1])
    reprojection.append(float(np.median(residual[valid])))
    before=cur
# A missing animation preroll puts her arms in the bind pose for a single
# forest frame. The left-arm silhouette stays continuous through the cut.
arms=[frame(i,size=(640,268))[135:226,95:260] for i in (1848,1849)]
first_pose_change=float((np.max(abs(arms[0]-arms[1]),axis=2)>30).mean())
assert first_pose_change<.055,first_pose_change
r,mix=wavfile.read(source/'OpeningDream_CanopySeal_Mix.wav');assert r==48000 and mix.shape==(83*r,2)
total=np.zeros_like(mix,dtype=np.int32)
for stem,at in [('SW_ReturningGaze_Score',0),('SW_BG_City',0),('SW_BG_Breath',74),('SW_BG_Alarm',81)]:
    size,w=wavfile.read(source/(stem+'.wav'));assert size==r
    total[at*r:at*r+len(w)]+=w.astype(np.int32)
_,old_mix=wavfile.read(source/'OpeningDream_ReturningGaze_Mix.wav')
assert np.array_equal(total,old_mix)
for name,_,first,last,_offset in CUES:
    sr,fx=wavfile.read(source/'Walker'/(name+'.wav'))
    assert sr==r and len(fx)==(last-first)*2000
    total[first*2000:last*2000]+=fx
assert np.array_equal(total,mix) and abs(total).max()<32767
def mono_audio(f):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-'])
    return np.frombuffer(raw,np.float32).reshape(-1,2)
# The vision must still contain the actual performance as the level falls.
r,score=wavfile.read(source/'SW_ReturningGaze_Score.wav')
record=mono_audio('/home/jasonr/Music/AetherMecha/strangeWorld.mp3')
gains=[];encoded_frame_errors=[]
for second in (74,75,76,77,78,79,80):
    first=second*r;span=int(.06*r)
    a=score[first:first+span].astype(float).ravel();b=record[first-4*r:first-4*r+span].astype(float).ravel()
    assert np.corrcoef(a,b)[0,1]>.985,second
    gains.append(float(np.dot(a,b)/np.dot(b,b)/32768.))
assert all(a>b for a,b in zip(gains,gains[1:])) and np.count_nonzero(score[int(80.73*r):])==0,gains
encoded_loader={}
for name in ['AetherMecha_Opening_Dream','AetherMecha_Opening_Dream_Clean']:
    media=out/(name+'.mp4')
    for i in (666,694,699,732,747,762,772,801,807,866,932,1081,1179,1223,1252,1286,1880,1939,1945):
        raw=subprocess.check_output(['ffmpeg','-v','error','-ss',str(i/24.),'-i',str(media),'-frames:v','1','-vf','scale=384:161','-pix_fmt','rgb24','-f','rawvideo','-'])
        im=np.frombuffer(raw,np.uint8).reshape(161,384,3)
        mae=float(np.abs(im-frame(i,size=(384,161))).mean())
        assert mae<6.5,(name,i,mae)
        encoded_frame_errors.append(mae)
    audio=mono_audio(media)[:len(mix)]
    encoded_loader[name]={}
    for sound,_,first,last,_offset in CUES:
        window=slice(first*2000,last*2000)
        bed=old_mix[window].astype(float)/32768.
        present=audio[window]-bed
        expected=mix[window].astype(float)/32768.-bed
        corr=float(np.corrcoef(present.ravel(),expected.ravel())[0,1])
        assert corr>.95,(name,sound,corr)
        encoded_loader[name][sound]=round(corr,5)
    for start,end in [(4,20),(27,40.25),(59,72),(74,80.9),(81,83)]:
        sl=slice(round(start*r),round(end*r))
        a=audio[sl].ravel()[::4];b=mix[sl].ravel()[::4];assert np.corrcoef(a,b)[0,1]>.976,(name,start)
results={'encoded_mech_cues':encoded_loader,'title_center_halfres':center,'title_contrast_through_fades':ramp,'background_change_during_hold':float(hold_motion),'worst_alarm_frame_mean_error_8bit':float(max(errors)),'cloud_orbit_max_mean_frame_change':max(motion),'forest_first_frame_arm_change_fraction':first_pose_change,'minimum_bidirectional_tracking_fraction':min(survival),'worst_median_tracking_error_pixels_at_640px':max(reprojection),'score_gain_at_74_through_80s':gains,'worst_checked_encode_frame_error_8bit':max(encoded_frame_errors),'max_audio_peak_dbfs':float(20*np.log10(abs(total).max()/32768))}
(out/'Verified_Movie.json').write_text(json.dumps(results,indent=2))
print('BLUE_GATE_MOVIES_VERIFIED',results)
