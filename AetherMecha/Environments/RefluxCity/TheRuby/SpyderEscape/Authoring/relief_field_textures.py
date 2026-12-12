from pathlib import Path
from PIL import Image
D=Path(__file__).resolve().parents[1]/'Source/Relief'
def get(n):return Image.open(D/'FieldProp'/('Material_'+n+'.png'))
# Retain the photographed grain and wear on a neutral black finish.
get('BaseColor').convert('L').point(lambda v:round(16+38*(v/255)**.88)).convert('RGB').save(D/'T_Rail_IssuedColor.png')
get('Normal').convert('RGB').save(D/'T_Rail_IssuedNormal.png')
Image.merge('RGB',tuple(get(n).convert('L') for n in ('AmbientOcclusion','Roughness','Metallic'))).resize((2048,2048),Image.Resampling.LANCZOS).save(D/'T_Rail_IssuedORM.png')
