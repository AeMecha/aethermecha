"""Grade the three inspection stills using the film's scene-referred transform."""
import sys,numpy as np
from pathlib import Path
from PIL import Image
d=Path(__file__).resolve().parent;sys.path.insert(0,str(d.parent/'Finish'))
import grade
root=grade.root.parent/'EX47E_Survey';out=root/'Stills';out.mkdir(exist_ok=True)
for name,f in [('Kiln_Gate_Projector',823),('Full_Front',855),('Heat_Exhausts',919)]:
    v=grade.graded(root/'Bay'/f'{f:06}.exr');im=Image.fromarray(np.uint8(np.clip(v,0,1)*255));im.save(out/(name+'.jpg'),quality=95,subsampling=0)
