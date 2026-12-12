from pathlib import Path
import os
from publish import grade
r=grade.root
source=r/'ForestPreroll'/'001848.exr'
frame=r/'Master'/source.name
assert source.is_file() and frame.is_file()
if not os.path.samefile(source,frame):
    temp=frame.with_suffix('.conform')
    if temp.exists():temp.unlink()
    os.link(source,temp)
    temp.replace(frame)
grade.segment((1824,1872))
grade.assemble()
