"""Cab-sized tread and heel well. Geometry uses metres, the hinge remains the local origin."""
from pathlib import Path
import math
base = Path(__file__).resolve().parents[2]
shared = (base.parent / 'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(shared[:shared.index('def arch(')])
out = base / 'Source' / 'Finish'
out.mkdir(exist_ok=True)

def bevel(poly, top, thickness, radius, side, surface, rim):
    cx = sum(p[0] for p in poly)/len(poly)
    cy = sum(p[1] for p in poly)/len(poly)
    sx = max(abs(x-cx) for x,y in poly)
    sy = max(abs(y-cy) for x,y in poly)
    def ring(inset, height):
        return [(cx+(x-cx)*(1-inset/sx),cy+(y-cy)*(1-inset/sy),top(x,y)+height) for x,y in poly]
    rings=[ring(radius,-thickness),ring(0,-thickness+radius),ring(0,-radius),ring(radius,0)]
    g.face(rings[0][::-1],side)
    for k,(lower,upper) in enumerate(zip(rings,rings[1:])):
        for i in range(len(poly)):
            j=(i+1)%len(poly)
            g.face([lower[i],lower[j],upper[j],upper[i]],rim if k==2 else side)
    g.face(rings[-1],surface)

def rect(x,y,w,h,corner):
    a,b=w*.5,h*.5
    return [(x+dx,y+dy) for dx,dy in [(-a+corner,-b),(a-corner,-b),(a,-b+corner),(a,b-corner),(a-corner,b),(-a+corner,b),(-a,b-corner),(-a,-b+corner)]]

def treadtop(x,y):return .002-.022*x

g=Batch()
outline=[(.025+.80*x,.78*y-.19*x) for x,y in [(-.049,-.071),(-.035,-.091),(.279,-.091),(.303,-.070),(.303,.070),(.279,.091),(-.035,.091),(-.049,.071)]]
bevel(outline,treadtop,.014,.0027,'PressSteel','Grip','RubbedEdge')
for i in range(10):
    x=.008+i*.026
    for side in (-1,1):
        y=side*.036-x*.19
        pts=[(x-.005,y-side*.024),(x+.0005,y-side*.027),(x+.018,y+side*.025),(x+.0125,y+side*.028)]
        if side<0:pts.reverse()
        bevel(pts,lambda x,y:treadtop(x,y)+.003,.003,.00065,'Grip','RubbedGrip','RubbedGrip')
tube((0,-.124,-.011),(0,.124,-.011),.009,'RubbedEdge',36)
g.save('SM_KilnPressedTread')
g=Batch()
bevel(rect(.058,-.026,.53,.283,.019),lambda x,y:-.0425,.035,.0038,'PressSteel','PressSteel','RubbedEdge')
bevel(rect(-.070,0,.15,.146,.015),lambda x,y:.008,.060,.003,'PressSteel','PressSteel','RubbedEdge')
bevel(rect(-.068,0,.134,.137,.015),lambda x,y:.019,.014,.003,'Grip','HeelRubber','Grip')
for sign in (-1,1):
    bevel(rect(0,sign*.107,.062,.018,.004),lambda x,y:.024,.074,.0022,'PressSteel','PressSteel','RubbedEdge')
    tube((0,sign*.111,-.01),(0,sign*.122,-.01),.015,'RubbedEdge',36)
    tube((0,sign*.122,-.01),(0,sign*.127,-.01),.009,'PressSteel',6)
    for x in (-.177,.291):
        y=sign*.115-.026
        tube((x,y,-.043),(x,y,-.040),.013,'Grip',28)
        tube((x,y,-.040),(x,y,-.0358),.008,'RubbedEdge',6)
        tube((x,y,-.0358),(x,y,-.0354),.0033,'Grip',6)
    for j in range(14):
        x=-.141+j*.030
        p=rect(x,sign*.096-.026,.025,.004,.001)
        bevel([(a,b+(a-x)*sign*.58) for a,b in p],lambda x,y:-.040,.0025,.0006,'PressSteel','RubbedEdge','PressSteel')
g.save('SM_KilnHeelWell')
