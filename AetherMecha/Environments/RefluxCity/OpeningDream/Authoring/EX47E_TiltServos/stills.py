"""Grade the close views with the same display transform as the feature."""
from pathlib import Path
import sys,numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'Finish'))
import grade
root=grade.root.parent/'EX47E_TiltServos';out=root/'Stills';out.mkdir(exist_ok=True)
for name,folder,f in [('Lamp_Tilt_Drive','Detail',843),('Overhead_Controls','Detail',847),('Rear_Warning_Plate','Detail',851),('Departure','Bay',855)]:
    img=Image.fromarray(np.uint8(np.clip(grade.graded(root/folder/f'{f:06}.exr'),0,1)*255))
    img.save(out/(name+'.jpg'),quality=95,subsampling=0)
