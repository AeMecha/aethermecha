"""24 fps picture edit. Each interval is half-open in its respective source."""
from relief_cues import TOTAL as PERFORMANCE,SHOTS
ADDITIONS=[(235,68,'The third flash'),(377,82,'Something beneath the pipe'),(485,71,'Beyond the arc'),(700,86,'No answer from the gallery'),(763,82,'Other side of the laminate')]
EDIT=[];INTERCUTS=[];start=ipos=last=0
for at,length,title in ADDITIONS:
 EDIT.append(('Performance',last,at,start));start+=at-last
 EDIT.append(('Intercuts',ipos,ipos+length,start));INTERCUTS.append((ipos,ipos+length,title));ipos+=length;start+=length;last=at
EDIT.append(('Performance',last,PERFORMANCE,start))
LENGTH=start+PERFORMANCE-last
def program(frame):return frame+sum(length for at,length,_ in ADDITIONS if at<=frame)
STORY_SHOTS=sorted([(program(s[0]),s[2]) for s in SHOTS]+[(p,INTERCUTS[i][2]) for i,(_,_,_,p) in enumerate([x for x in EDIT if x[0]=='Intercuts'])])
