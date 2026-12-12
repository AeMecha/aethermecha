"""Transfer contact poses into Jay's native bind frame and animate the two recorded takes."""
from pathlib import Path
from scipy.spatial.transform import Rotation as R
import gzip,json,struct,subprocess,sys
import numpy as np

src=Path(__file__).resolve().parents[1]/'Source'
tunnel=src.parents[2]/'DreamsTunnel'
sys.path.insert(0,str(tunnel/'Authoring'))
import vocal_phones,align_voice,sung_mouth
ref=json.loads((tunnel/'Source/joints.json').read_text())['ref']
flip=R.from_euler('z',180,degrees=True)
def dialog(label,recording,words):
 work=src/label;work.mkdir(exist_ok=True)
 wav=work/'vocal.wav'
 subprocess.run(['ffmpeg','-v','error','-y','-i',recording,'-ac','1','-ar','16000',str(wav)],check=True)
 models=Path.home()/'.cache/aethermecha/jay-dreams'
 if not (work/'asr').exists():(work/'asr').symlink_to(models/'asr',target_is_directory=True)
 (work/'sung_guide.json').write_text(json.dumps([[w,None,None,None,None] for w in words.upper().split()]))
 (work/'face_curves.json').write_text('{}')
 align_voice.cache=work;align_voice.source=work;vocal_phones.cache=work;sung_mouth.source=work
 align_voice.word_anchors();sung_mouth.refine()
 return json.loads((work/'face_curves.json').read_text())
alarm=dialog('Alarm','/home/jasonr/Documents/waking_up_dialog_2.ogg',"Ah shit I'm gonna be late Oh I really stretched it this time Okay")
repair=dialog('Terminal','/home/jasonr/Documents/Jay_scene_1.ogg', "I don't understand what's going on here Everything appears to be functioning correctly but for some reason the signal is being jammed But by what")
def envelope(t,centres):
 result=np.zeros(len(t))
 for at in centres:
  w=np.where(t<at,.035,.061)
  result=np.maximum(result,np.exp(-.5*((t-at)/w)**2))
 return result
for name in ['Berth','Stand','Speak','Repair']:
 d=json.load(gzip.open(src/(name+'.json.gz')))
 names=d['names'];old=d['ref'];pose=np.asarray(d['samples']);n=len(pose)
 world={};tracks={}
 for idx,bone in enumerate(names):
  if bone=='Root':
   world[bone]=R.from_quat(np.tile(ref[bone][2][3:],(n,1)));continue
  parent=ref[bone][0]
  if parent not in world:continue
  # The two avatars' native component axes differ by a half-turn. Carry that
  # once at the hips and preserve each target bone's actual length and scale.
  w=R.from_quat(pose[:,idx,3:7])*R.from_quat(old[bone][3:7]).inv()*flip*R.from_quat(ref[bone][2][3:])
  pos=np.tile(ref[bone][1][:3],(n,1))
  if bone=='J_Bip_C_Hips':pos=world[parent].inv().apply(pose[:,idx,:3])*.01
  tracks[bone]=(pos,(world[parent].inv()*w).as_quat());world[bone]=w
 assert all('J_Bip_'+s in tracks for s in ('C_Hips','C_Head','L_Hand','R_Hand','L_Foot'))
 t=np.arange(n)/24
 if name in ('Berth','Stand'):
  face=alarm;at=4-(334/24 if name=='Stand' else 0.)
 else:face=repair;at=2.5
 curves={}
 for k,(ts,vs) in face.items():
  v=np.interp(t-at,ts,vs,left=0,right=0) if name!='Repair' else np.zeros(n)
  curves[k]=sung_mouth.simplify(t,v*.92)
 if name=='Berth':
  # Eyes closed in the first snooze; let the second blink fall open on the pillow.
  eye=1-np.clip((t-3.91)/.46,0,1);eye=np.maximum(eye,envelope(t,[4.56,5.11,8.3,11.75,13.1]))
 else:eye=envelope(t,([1.26,4.91,9.04,12.57] if name=='Stand' else [1.10,3.87,8.44,11.7,15.97,19.11,23.74,28.4,31.9]))
 curves['Fcl_EYE_Close']=sung_mouth.simplify(t,eye)
 with gzip.open(src/(name+'.motion.gz'),'wb') as f:
  hdr=json.dumps(dict(frames=n,fps=24,bones=list(tracks),curves=curves)).encode()
  f.write(struct.pack('<I',len(hdr)));f.write(hdr)
  for pos,q in tracks.values():f.write(np.asarray(np.c_[pos,q],dtype='<f4').tobytes())
 print('STAGED PERFORMANCE',name,n,len(tracks))
