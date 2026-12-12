from pathlib import Path
import subprocess as sp,json
base=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream')
prior=base/'EX47E_DeckFit';new=base/'AzureGate'
master='AetherMecha_Opening_Dream_10bit.mov';movie='AetherMecha_Opening_Dream.mp4';excerpt='Azure_Gate_Departure.mp4'
def packets(p,select):
    return sp.check_output(['ffprobe','-v','error','-select_streams',select,'-show_packets','-show_data_hash','sha256','-show_entries','packet=data_hash','-of','csv=p=0',str(p)],text=True).splitlines()
def pcm(p):
    return sp.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c:a','pcm_s24le','-f','hash','-hash','sha256','-'])
for name,fr in [(master,1944),(movie,1944),(excerpt,318)]:
    vs,au=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(new/name)]))['streams']
    assert int(vs['nb_frames'])==fr and (vs['width'],vs['height'],vs['r_frame_rate'])==(3840,1608,'24/1')
    assert float(vs['duration'])==float(au['duration'])==fr/24 and au['channels']==2
    print(name,fr,'frames',au['duration'],'seconds',flush=True)
a,b=packets(prior/master,'v:0'),packets(new/master,'v:0')
ranges=[(504,696,'Descent'),(966,1080,'Approach'),(1080,1284,'Platform'),(1440,1776,'Reveal')]
assert len(a)==len(b)==1944
for i in range(1944):
    changed=next((folder for lo,hi,folder in ranges if lo<=i<hi),None)
    if changed:assert (new/'Master'/f'{i:06d}.exr').samefile(new/('Gate'+changed)/f'{i:06d}.exr')
    else:assert a[i]==b[i],i
assert all(a[i]!=b[i] for i in [588,1031,1135,1242,1683])
assert packets(prior/movie,'a:0')==packets(new/movie,'a:0')
assert pcm(prior/master)==pcm(new/master)
print('The 1098 approved frames outside the station shots and the entire approved stereo mix match exactly.',flush=True)
for p in (new/movie,new/excerpt):
    sp.run(['ffmpeg','-v','error','-nostdin','-xerror','-threads','8','-i',str(p),'-f','null','-'],check=True)
print('Both viewing files decoded in full.',flush=True)
