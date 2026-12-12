"""Optional singer-attributed lyric track using the performance's measured cue times."""
from pathlib import Path
import json
lines="""Another morning underneath the stone,
Another place I'm learning to call home.
I dreamed these streets so long ago,
Now here I am, and I don't know.
And there you are behind my eyes,
A stranger from another life.
Your crimson gaze, your midnight hair,
I wonder if you're really there.
Through my travels, through my dreams,
I thought I saw you there.
A distant soul beyond the trees,
A warmth upon the air.
Oh, my distant soul,
Can you hear me too?
How strange to miss a stranger,
Who might be dreaming you.
The dance floor shakes the workshop walls,
The neon flickers through the halls.
I see your face in broken light,
And dream of finding you tonight.
And dream of finding you tonight.
I see a world of iron towers,
Beyond the woodland's ancient flowers.
And somewhere in those distant skies,
A stranger dreams behind my eyes.
If I could reach beyond this place,
Would I remember your sweet face?
If I could cross the veil tonight,
Would you be waiting in the light?
I dreamed a world I'd never known!
I dreamed a soul beyond my own!
Across the darkness, through the years,
A distant song is drawing near!
If you're a dream,
don't disappear!
If I'm a dream,
then hold me near!
A thousand worlds could lie between
The waking life and sleeping dream!
sleeping dream!
Another morning in the cold,
Another story left untold.
I don't know who you are…
But I know you're out there.
The fire fades, the morning glows,
I felt you near, and now you go.
Oh, my distant soul…
Will you remember me?
Don't wake just yet.""".splitlines()
def write(src,target):
 p=json.loads((src/'phrases.json').read_text())
 def stamp(t):
  ms=round(1000*t);s,frac=divmod(ms,1000);m,s=divmod(s,60);h,m=divmod(m,60)
  return f'{h:02d}:{m:02d}:{s:02d},{frac:03d}'
 cues=[]
 for i,(phrase,line) in enumerate(zip(p,lines,strict=True)):
  import re
  assert ' '.join(re.findall("[A-Z]+(?:'[A-Z]+)*",line.upper()))==phrase['text'],line
  who=phrase['singer'] if phrase['singer']!='Both' else 'Jay & Lhaeira'
  a=phrase['begin']-.05;b=min(phrase['end']+.22,p[i+1]['begin']-.06 if i+1<len(p) else 310.5)
  cues.append(f'{i+1}\n{stamp(a)} --> {stamp(b)}\n[{who}] {line}\n')
 target.write_text('\n'.join(cues),encoding='utf8')

def optional_captions(movie):
 """The MOV muxer enables its first text track. Leave the user the playback choice."""
 import struct
 with movie.open('r+b') as file:
  def boxes(begin,end):
   out={};pos=begin
   while pos+8<=end:
    file.seek(pos);size,tag=struct.unpack('>I4s',file.read(8));head=8
    if size==1:size=struct.unpack('>Q',file.read(8))[0];head=16
    if size==0:size=end-pos
    assert size>=head and pos+size<=end
    out.setdefault(tag,[]).append((pos+head,pos+size));pos+=size
   return out
  moov=boxes(0,movie.stat().st_size)[b'moov'][0];count=0
  for track in boxes(*moov)[b'trak']:
   fields=boxes(*track);media=boxes(*fields[b'mdia'][0]);hdlr=media[b'hdlr'][0][0]
   file.seek(hdlr+8);handler=file.read(4)
   if handler not in (b'sbtl',b'subt',b'text'):continue
   info=boxes(*boxes(*media[b'minf'][0])[b'stbl'][0]);entry=info[b'stsd'][0][0]
   file.seek(entry+12)
   if file.read(4)!=b'tx3g':continue
   start=fields[b'tkhd'][0][0];file.seek(start);version,flags=struct.unpack('>B3s',file.read(4))
   file.seek(start+1);file.write((int.from_bytes(flags,'big')&~1).to_bytes(3,'big'));count+=1
  assert count==1
