"""Write frame-accurate editorial and musical cues, including their positions within each original."""
import json,csv
from pathlib import Path
s=Path(__file__).resolve().parents[1]/'Source'
d=json.loads((s/'timeline.json').read_text());m=json.loads((s/'markers.json').read_text())
def tc(f):
    secs,frames=divmod(f,24);minute,sec=divmod(secs,60)
    return f'{minute:02}:{sec:02}:{frames:02}'
rows=[]
def add(f,kind,name,clip='',start=0,level=''):
    rows.append([f,tc(f),kind,name,clip,round((f-start)/24,3) if clip else '',level])
for label,f in m:
    clip=('SensualPrime_DJ.mp3' if d['speech']<=f<d['song'] else ('SensualPrime.mp3' if f>=d['song'] else ''))
    if f==d['outage']:add(f,'Edit',label,'Power_Down.wav',d['outage'])
    else:add(f,'Edit',label,clip,d['speech'] if clip.startswith('SensualPrime_DJ') else d['song'])
for f,tag,strength in d['reactions']:add(f,'Crowd',tag,'SensualPrime_DJ.mp3',d['speech'],strength)
for section,t in [('Recorded laugh begins',11.9),('Recorded laugh releases',14.97),('Last spoken word ends',54.68)]:
    add(d['speech']+round(t*24),'Voice',section,'SensualPrime_DJ.mp3',d['speech'])
for f in d['beats']:add(f,'Beat','Red pulse','SensualPrime.mp3',d['song'])
for f,strength in d['kicks']:add(f,'Kick','Red accent','SensualPrime.mp3',d['song'],strength)
add(d['end'],'Edit','End of black hold')
with (s/'Sensual_Prime_Cues.csv').open('w',newline='') as out:
    w=csv.writer(out);w.writerow(['master_frame','MM:SS:FF at 24 fps','type','cue','recording','seconds_in_recording','strength']);w.writerows(sorted(rows))
