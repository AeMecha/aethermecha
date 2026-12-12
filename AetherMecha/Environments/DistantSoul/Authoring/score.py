"""Time the printed duet to the recorded vocal and export a performance for each singer."""
from pathlib import Path
from difflib import SequenceMatcher
import sys,json,re,subprocess
import numpy as np
src=Path(__file__).resolve().parents[1]/'Source'
tmp=Path('/tmp/distant-soul')
source_scripts=src.parents[1]/'RefluxCity/DreamsTunnel/Authoring'
sys.path.insert(0,str(source_scripts))
import align_voice,vocal_phones,sung_mouth
track='/home/jasonr/Music/AetherMecha/Distant Soul.mp3'
tags=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format_tags','-of','json',track]))['format']['tags']['lyrics-eng']
lines=[];label=''
for line in tags.splitlines():
 if line.startswith('['):
  label=line[1:].split(' —')[0].rstrip(']')
  singer='Both' if 'DUET' in line else 'Lhaeira' if 'FEMALE' in line or 'LHAEIRA ONLY' in line else 'Jay'
  continue
 word=re.findall("[A-Z]+(?:'[A-Z]+)*",line.upper())
 if word:lines.append(((label,singer),word))
# The record repeats the last words of Jay's third verse before the handoff.
at=next(i for i,(_,words) in enumerate(lines) if words[:3]==['AND','DREAM','OF'])
lines.insert(at+1,(('Verse 3','Jay'),['FINDING','YOU','TONIGHT']))
w=[x for _,line in lines for x in line];guide=[[x,None,None,None,None] for x in w]
rec=[]
if (tmp/'sung_transcript.json').exists():
 for seg in json.loads((tmp/'sung_transcript.json').read_text())['transcription']:
  token=''.join(t['text'] for t in seg['tokens'] if t['id']<50257)
  for word in re.findall("[A-Z]+(?:'[A-Z]+)*",token.upper()):
   rec.append((word,seg['offsets']['from']/1e3,seg['offsets']['to']/1e3))
 for i,j,n in SequenceMatcher(None,w,[v[0] for v in rec],autojunk=False).get_matching_blocks():
  if n<3:continue
  for k in range(n):guide[i+k][1:3]=rec[j+k][1:]
# Isolate long instrumental gaps and echoed phrases that confuse speech recognition.
anchors={0:(66.8,71.95),7:(100.5,104.9),8:(109.,114.),15:(132.0,136.3),
16:(161.7,165.6),19:(172.,175.5),20:(176.8,181.2),21:(184.4,190.2),
29:(224.3,228.5),30:(227.,232.65),36:(247.7,254.2),37:(276.5,280.7),
45:(306.8,311.3),46:(314.,319.5)}
offset=0
for i,(_,words) in enumerate(lines):
 if i in anchors:
  for k in range(offset,offset+len(words)):guide[k][1:3]=anchors[i]
 offset+=len(words)
(src/'sung_guide.json').write_text(json.dumps(guide))
align_voice.source=src;align_voice.cache=tmp
align_voice.word_anchors()
timed=json.loads((src/'word_times.json').read_text())
idx=0;sections=[]
for role,words in lines:
 a=timed[idx][1];b=timed[idx+len(words)-1][2]
 print(role,round(a,2),round(b,2),' '.join(words),flush=True)
 sections.append(dict(section=role[0],singer=role[1],text=' '.join(words),begin=a,end=b,confidence=float(np.mean([q[3] for q in timed[idx:idx+len(words)]]))))
 idx+=len(words)
(src/'phrases.json').write_text(json.dumps(sections,indent=2))
if '--timing' in sys.argv:sys.exit()
vocal_phones.cache=tmp;sung_mouth.source=src;(src/'face_curves.json').write_text('{}')
sung_mouth.refine()
