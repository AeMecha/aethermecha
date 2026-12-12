"""Conform the four native render ranges and the approved ending into the full film."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Grooms/CloudWind'))
import finish_cloud as master

root = master.root.parent / 'CinematicLighting'
previous = root.parent / 'SmoothBreeze'
master.grade.root = root
first_hand, after_hand, forest, end = 174, 294, 1848, 1992

def wait_for(test, description):
    deadline = time.monotonic() + 1800
    while not test():
        if time.monotonic() >= deadline:
            raise TimeoutError(description)
        time.sleep(3)

def connect(source, target):
    if target.exists() and target.samefile(source):
        return False
    temporary = target.with_suffix('.linking')
    temporary.unlink(missing_ok=True)
    os.link(source, temporary)
    os.replace(temporary, target)
    return True

def grade_piece(start):
    stop = min(start + 48, end)
    target = root / 'GradeSegments' / f'{start:06}.mov'
    if start >= forest:
        connect(previous / 'GradeSegments' / target.name, target)
        return
    sources = [root / 'Master' / f'{i:06}.exr' for i in range(start, stop)]
    wait_for(lambda: all(f.is_file() and time.time() - f.stat().st_mtime > 2 for f in sources),
             f'Waiting for frames {start} through {stop - 1}')
    if target.exists() and target.stat().st_mtime > max(f.stat().st_mtime for f in sources):
        return
    subprocess.run([sys.executable, __file__, 'segment', str(start), str(stop)], check=True)

def publish():
    for name in ('Master', 'GradeSegments'):
        (root / name).mkdir(parents=True, exist_ok=True)
    for i in range(forest, end):
        name = f'{i:06}.exr'
        connect(previous / 'Master' / name, root / 'Master' / name)
    starts = list(range(0, end, 48))
    hand_pieces = [i for i in starts if i < after_hand and i + 48 > first_hand]
    with ThreadPoolExecutor(4) as workers:
        list(workers.map(grade_piece, [i for i in starts if i not in hand_pieces]))
        log = root / 'Hand.log'
        wait_for(lambda: log.exists() and 'Finished rendering last shot' in log.read_text(errors='ignore')
                 and all((root / 'Hand' / f'{i:06}.exr').is_file() for i in range(first_hand, after_hand)),
                 'Waiting for the hand insert')
        for i in range(first_hand, after_hand):
            name = f'{i:06}.exr'
            if connect(root / 'Hand' / name, root / 'Master' / name):
                (root / 'GradeSegments' / f'{i // 48 * 48:06}.mov').unlink(missing_ok=True)
        list(workers.map(grade_piece, hand_pieces))
    master.grade.assemble()

if __name__ == '__main__':
    if sys.argv[1:2] == ['segment']:
        master.grade.segment(tuple(map(int, sys.argv[2:4])))
    else:
        publish()
