"""Export the lip and chin surface displacements used to attach the facial groom."""
from pathlib import Path
import bpy
import numpy as np

face = bpy.data.objects['Face']
keys = face.data.shape_keys.key_blocks
def coords(key):
    return np.array([face.matrix_world @ v.co for v in key.data], dtype='f')
rest = coords(keys[0])
ids = sorted({i for poly in face.data.polygons if face.material_slots[poly.material_index].name=='Spyder_Face' for i in poly.vertices})
ids = [i for i in ids if abs(rest[i,0])<.11 and 1.49<rest[i,2]<1.59 and rest[i,1]<-.055]
delta = [coords(next(k for k in keys if k.name.endswith('Fcl_MTH_'+target)))[ids]-rest[ids] for target in 'AIUEO']
np.savez_compressed(Path(__file__).resolve().parents[1]/'Source/RecognitionBeardSkin.npz',rest=rest[ids],delta=delta)
