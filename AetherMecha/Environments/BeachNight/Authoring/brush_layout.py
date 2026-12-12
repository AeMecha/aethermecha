"""Salt meadow, dune scrub and a set-back woodland, measured inland from the waterline."""
from math import sin, cos
from random import Random
from coast import shore, height
plants=('SeaGrape','SilverButtonwood','BeachHeather','SeededOats')

def placements():
    r=Random(18044)
    stands={n:[] for n in plants}
    def place(n,d,y,w,h):
        x=shore(y)+d
        stands[n].append((x,y,height(x,y)-1.7,r.uniform(-180,180),w,h))
    # The open wrack line gives way to islands of grass, then to a continuous knee-high meadow.
    for row in range(-72,284):
        for col in range(25):
            y=(row+r.random())*68
            edge=680+115*sin(y*.0017)+74*cos(y*.0039)
            d=edge+(col+r.uniform(-.8,.8))*78
            cover=min(1,.26+col*.11)+.28*sin(y*.009+d*.014)+.17*sin(y*.007-d*.018)
            if r.random()>cover:continue
            low=r.uniform(.65,1.17)
            heather=r.random()<.35+.16*cos(y*.014+d*.008)
            place('BeachHeather' if heather else 'SeededOats',d,y,low*r.uniform(.93,1.54),low*r.uniform(.75,1.24))
    # The first wind-pruned woody hummocks are inland of the dune crest. Tall trunks start behind them.
    for row in range(-23,101):
        for col in range(32):
            y=(row+r.uniform(-.48,.48))*211
            inner=2420+230*sin(y*.0015)+140*cos(y*.0028)
            d=inner+(col+r.uniform(-.48,.48))*183
            b=min(1,max(0,(d-inner)/1640))
            if r.random()>.52+.43*b+.12*sin(d*.003+y*.009):continue
            s=r.uniform(.75,1.19)
            if col<6:
                place('SeaGrape',d,y,s*(.95+1.02*b),s*(.33+.87*b))
            else:
                name='SilverButtonwood' if r.random()<.58 else 'SeaGrape'
                place(name,d,y,s*(.94+1.0*b),s*(.85+1.72*b)*(.88 if name=='SeaGrape' else 1.25))
    return stands
