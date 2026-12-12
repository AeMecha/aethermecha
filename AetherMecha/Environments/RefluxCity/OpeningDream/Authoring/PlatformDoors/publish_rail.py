"""Keep the locked bookends, grade the revised city passage and publish the film."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'LightStudy'))
import publish_full_film as cinema
previous=cinema.root.parent/'CloudUpdraft'
root=previous.parent/'PlatformDoors'
cinema.master.grade.root=root
ranges=[(1080,1284),(696,966),(966,1080),(504,696),(1284,1848)]
def grade(start):
    end=min(start+48,1992)
    files=[root/'Master'/f'{i:06}.exr' for i in range(start,end)]
    cinema.wait_for(lambda: all(f.is_file() and time.time()-f.stat().st_mtime>2 for f in files),f'Native frames {start}:{end}')
    out=root/'GradeSegments'/f'{start:06}.mov'
    if not out.exists() or out.stat().st_mtime<max(f.stat().st_mtime for f in files):
        subprocess.run([sys.executable,__file__,'segment',str(start),str(end)],check=True)
def publish():
    for folder in ('Master','GradeSegments'):
        (root/folder).mkdir(parents=True,exist_ok=True)
    for i in [*range(504),*range(1848,1992)]:
        name=f'{i:06}.exr'
        cinema.connect(previous/'Master'/name,root/'Master'/name)
    jobs=[]
    for lo in range(0,1992,48):
        hi=min(lo+48,1992)
        needed=[index for index,(a,b) in enumerate(ranges) if a<hi and lo<b]
        if needed:jobs.append((max(needed),lo))
        else:
            n=f'{lo:06}.mov'
            cinema.connect(previous/'GradeSegments'/n,root/'GradeSegments'/n)
    sweep=[lo for _,lo in jobs if lo<966 and lo+48>891]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(grade,[lo for _,lo in sorted(jobs) if lo not in sweep]))
        log=root/'Sweep.log'
        cinema.wait_for(lambda: log.is_file() and 'Finished rendering last shot' in log.read_text(errors='ignore')
                        and all((root/'Sweep'/f'{i:06}.exr').is_file() for i in range(891,966)), 'Camera sweep')
        for i in range(891,966):
            n=f'{i:06}.exr'
            if cinema.connect(root/'Sweep'/n,root/'Master'/n):
                (root/'GradeSegments'/f'{i//48*48:06}.mov').unlink(missing_ok=True)
        list(pool.map(grade,sweep))
    cinema.master.grade.assemble()
if __name__=='__main__':
    if sys.argv[1:2]==['segment']:
        cinema.master.grade.segment(tuple(map(int,sys.argv[2:4])))
    else:publish()
