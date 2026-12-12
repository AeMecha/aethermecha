"""Cue the feeder trip and the battery lamps against distance walked in the film."""
from bisect import bisect_left
from math import cos, pi

# Metres along the bore, side of the tunnel, height of the caged lens in cm.
beacons = [(35.9,-1,224),(43.4,1,166),(49.4,-1,262),(54.8,1,147),
           (62.8,-1,191),(70.9,1,157),(76.7,-1,211),(83.9,1,162),(90.7,-1,198)]

def ease(lo, hi, x):
    v=max(0.,min(1.,(x-lo)/(hi-lo)))
    return v*v*(3.-2.*v)

def battery_depth(y):
    return 1.-.965*ease(5550.,8350.,y)

def supply(positions):
    end=len(positions)-1
    quarter=bisect_left(positions,positions[-1]*.25)
    # Each trip has an irregular reset and a distinct dark hold. Long intervals
    # between trips let Jay reappear and finish a phrase before the next one.
    trips=[(0.,.46,.012),(.99,.58,0.),(3.55,.78,0.),(9.7,.65,.004),
           (20.3,.93,0.),(35.1,.52,.018),(48.5,1.02,.001),(65.3,.81,.006),(78.8,1.1,0.)]
    outages={}
    cueframes={0,end,*range(0,end,12)}
    for offset,hold,minimum in trips:
        hit=quarter+round(offset*24); recover=hit+round(hold*24)
        marks=[(hit-5,1.),(hit-2,.61),(hit-1,.81),(hit+1,minimum),
               (recover,minimum),(recover+3,.25),(recover+6,.68),(recover+11,1.)]
        for (a,va),(b,vb) in zip(marks,marks[1:]):
            for k in range(a,b+1):
                if 0<=k<=end:outages[k]=va+(vb-va)*(k-a)/(b-a)
        cueframes.update(f for f,_ in marks if 0<=f<=end)
    def levels(frame):
        p=positions[frame]/positions[-1]
        mains=(1.-.35*ease(.10,.26,p))*(1.-ease(.27,.496,p))*outages.get(frame,1.)
        battery=ease(.397,.493,p)*(1.-.96*ease(.66,.985,p))
        spill=battery*(.72+.28*cos(positions[frame]*2.*pi/825.))
        # A final, narrower reflection fades with the last bank of lights.
        cheek=ease(.75,.926,p)*(1.-.88*ease(.935,1.,p))
        return mains,battery,spill,cheek
    return sorted(cueframes),levels

def simplify(frames,values,tolerance=.00065):
    """Preserve required blackout holds while omitting collinear intensity keys."""
    keep={0,len(frames)-1}
    def split(a,b):
        if b-a<2:return
        factor=(values[b]-values[a])/(frames[b]-frames[a])
        err,i=max((abs(values[k]-values[a]-factor*(frames[k]-frames[a])),k) for k in range(a+1,b))
        if err>tolerance:
            keep.add(i);split(a,i);split(i,b)
    split(0,len(frames)-1)
    return [(frames[i],values[i]) for i in sorted(keep)]
