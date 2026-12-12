from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Finish'))
import grade
original=grade.root
grade.root=grade.root.parent/'GroomEdition'
ranges=[(0,696),(966,1080),(1284,1440),(1776,1944)]
def changed(i):return any(lo<=i<hi for lo,hi in ranges)
if __name__=='__main__':
    for folder in ('Master','GradeSegments'):(grade.root/folder).mkdir(exist_ok=True)
    for i in range(1992):
        if not changed(i):
            src=original/'Master'/f'{i:06}.exr';dst=grade.root/'Master'/src.name
            if not dst.exists():os.link(src,dst)
    for i in range(0,1992,48):
        if not any(changed(n) for n in range(i,min(i+48,1992))):
            src=original/'GradeSegments'/f'{i:06}.mov';dst=grade.root/'GradeSegments'/src.name
            if not dst.exists():os.link(src,dst)
    grade.publish()
