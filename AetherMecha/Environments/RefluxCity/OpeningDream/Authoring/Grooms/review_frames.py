from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Finish'))
import grade
from PIL import Image,ImageDraw
import numpy as np
old=grade.root/'Master';out=grade.root.parent/'GroomEdition'
tests=sys.argv[1]=='test'
frames=[390,1852,1892,1936]
canvas=Image.new('RGB',(1200,4*276),(16,17,20))
draw=ImageDraw.Draw(canvas)
for row,num in enumerate(frames):
    for col,source in enumerate([old,(out/('TestJay' if num<700 else 'TestForest')) if tests else out/'Master']):
        data=grade.graded(source/f'{num:06}.exr',2)
        img=Image.fromarray((np.clip(data,0,1)*255+.5).astype('uint8')).resize((600,251),Image.Resampling.LANCZOS)
        x=col*600;y=row*276
        canvas.paste(img,(x,y+23))
        draw.text((x+8,y+4),('Original' if col==0 else 'Strand groom')+f'    {num/24:.2f} s',fill=(226,229,235))
canvas.save(out/('Motion_Check.jpg' if tests else 'Groom_Film_Comparison.jpg'),quality=94)
