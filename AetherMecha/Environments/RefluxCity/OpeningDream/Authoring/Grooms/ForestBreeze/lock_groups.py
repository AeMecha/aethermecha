"""Read each source strip's original rig assignment in strand-export order."""
import bpy,sys
from pathlib import Path
groups=['Back','Left','Right','FrontL','FrontR']
lines=[]
for obj in sorted(bpy.context.scene.objects,key=lambda o:o.name):
    if obj.type!='MESH':continue
    if obj.name.startswith('Mantle lock'):count=173
    elif obj.name.startswith('Face lock'):count=125
    elif obj.name.startswith('Fine fringe'):
        lines.extend([6]*74)
        continue
    else:continue
    weights={}
    for v in obj.data.vertices:
        for link in v.groups:
            n=obj.vertex_groups[link.group].name
            if n.startswith('LH_Lock_'):
                key=n.split('_')[2]
                weights[key]=weights.get(key,0)+link.weight
    lines.extend([groups.index(max(weights,key=weights.get))]*count)
for j in range(18):lines.extend([5]*(74 if j%3 else 42))
lines.extend([7]*(47*102))
assert len(lines)==21840,len(lines)
Path(sys.argv[-1]).write_bytes(bytes(lines))
