"""Match the recording's independently transcribed words to its embedded lyric sheet."""
from pathlib import Path
from difflib import SequenceMatcher
import json,re

cache=Path.home()/'.cache/aethermecha/jay-dreams'
src=Path(__file__).resolve().parents[1]/'Source'
def tokens(dtw=False):
 data=json.loads((cache/('sung_dtw.json' if dtw else 'sung_transcript.json')).read_text())
 recorded=[]
 for segment in data['transcription']:
  chars=[];times=[];endtimes=[]
  for tok in segment['tokens']:
   if tok['id']>=50257:continue
   s=tok['text'].replace('’',"'").upper()
   chars.extend(s);times.extend([tok['t_dtw']*.01 if dtw else tok['offsets']['from']*.001]*len(s));endtimes.extend([tok['t_dtw']*.01 if dtw else tok['offsets']['to']*.001]*len(s))
  for m in re.finditer("[A-Z]+(?:'[A-Z]+)*",''.join(chars)):
   recorded.append((m.group(),times[m.start()],endtimes[m.end()-1],segment['offsets']['from']*.001,segment['offsets']['to']*.001))
 return recorded
def build():
 words=re.findall("[A-Z']+",(cache/'words.txt').read_text().upper())
 rec=tokens();observed=[r[0] for r in rec]
 # The singer reprises "like a memory" after the first printed chorus.
 idx=next(i for i in range(3,len(observed)) if observed[i-3:i+3]==['LIKE','A','MEMORY','LIKE','A','MEMORY'])
 k=next(i for i in range(2,len(words)) if words[i-2:i+1]==['LIKE','A','MEMORY'])+1
 words[k:k]=observed[idx:idx+3]
 guide=[[w,None,None,None,None] for w in words]
 matched=[]
 for start,at,n in SequenceMatcher(None,words,observed,autojunk=False).get_matching_blocks():
  for i in range(n):
   j=at+i;word,a,b,line_start,line_end=rec[j]
   # The transcript's phrase boundaries are independent of the letter model.
   # In sections containing instrumental lead-ins, let the acoustic estimator
   # find the entrance anywhere in that line instead of timing the silence.
   if line_end-line_start>5.8:
    lo,hi=line_start,line_end
   else:
    lo=max(line_start-.12,a-.45);hi=min(line_end+.18,b+.45)
   guide[start+i][1:3]=[round(lo,3),round(hi,3)];matched.append(start+i)
 # Cross-attention peaks generally fall late in the word. Reject repeated
 # timestamps and implausible peaks outside independently decoded phrases.
 timed=tokens(True)
 for first,at,number in SequenceMatcher(None,words,[x[0] for x in timed],autojunk=False).get_matching_blocks():
  for k in range(number):
   j=at+k;w=first+k
   word,peak,last,_,_=timed[j];prev=timed[max(0,j-1)][2]
   following=timed[min(j+1,len(timed)-1)][1]
   lo,hi=guide[w][1:3]
   if (following-last<.025 or last-prev<.045 or last<0 or (lo is not None and not lo-1.25<last<hi+1.4)):continue
   onset=max(prev-.045,peak-.91)
   guide[w][3:]=[round(onset,3),round(last,3)]
 (src/'sung_guide.json').write_text(json.dumps(guide,separators=(',',':')))
 print('TRANSCRIPT MATCHES',len(matched),'of',len(words),'words')
if __name__=='__main__':build()
