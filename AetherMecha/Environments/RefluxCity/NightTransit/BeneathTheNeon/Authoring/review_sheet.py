from PIL import Image,ImageDraw
from pathlib import Path
import sys,json
d=Path(__file__).resolve().parents[1]
rows=json.loads((d/'Source/edit.json').read_text());mode=sys.argv[1] if len(sys.argv)>1 else 'Review';files={int(p.stem):p for p in (d/'Frames'/mode).glob('*.jpeg')};files.update({int(p.stem):p for p in (d/'Frames'/mode).glob('*.jpg')})
for start,end in [(0,15),(15,29),(29,43)]:
 sheet=Image.new('RGB',(960,((end-start+2)//3)*197));draw=ImageDraw.Draw(sheet)
 for i,(a,b,name) in enumerate(rows[start:end]):
  possible=[k for k in files if a<=k<b];x=i%3*320;y=i//3*197
  if possible:
   with Image.open(files[min(possible,key=lambda k:abs(k-(a+b)/2))]) as im:sheet.paste(im.resize((320,180)),(x,y))
  draw.text((x+4,y+180),name,fill='white')
 sheet.save('/tmp/beneathneon/'+mode+str(start)+'.jpg')
