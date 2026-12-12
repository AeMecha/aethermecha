"""Ten-metre riveted plate-girder modules and their bearing shoes."""
from pathlib import Path
base=Path(__file__).resolve().parents[1]
lib=(base.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(lib[:lib.index('def arch(')])
out=base/'Source';g=Batch()
for side in (-1,1):
    y=side*1.72
    box((0,y,-.32),(9.99,.10,.64),'Graphite')
    for z in [-.016,-.66]:
        box((0,y,z),(9.995,.30,.068),'Edge')
    for j in range(5):
        x=-4+j*2.
        for xx in (x-.96,x+.96):
            box((xx,y+side*.075,-.34),(.074,.13,.62),'Graphite')
        for z in [-.10,-.52]:
            for dx in [-.79,-.68,.68,.79]:
                tube((x+dx,y+side*.052,z),(x+dx,y+side*.083,z),.027,'Edge',8)
        tube((x-.85,y,-.60),(x+.85,y,-.13),.043,'Graphite',6)
    cable([(-5,side*1.88,-.89),(-3.1,side*1.88,-.96),(-1.1,side*1.88,-.92),(1,side*1.88,-1.),(3,side*1.88,-.93),(5,side*1.88,-.89)],.041,'Carbon',8)
    for x in [-4.93,-1.0,3.0]:
        box((x,y+side*.135,-.83),(.06,.37,.45),'Oxide')
for x in [-4.86,-2.43,0,2.43,4.86]:
    box((x,0,-.46),(.15,3.54,.21),'Graphite')
g.save('SM_NightViaduct')

