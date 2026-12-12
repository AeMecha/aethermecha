from math import sin,cos,exp,tanh
def shore(y):
    return -395+.145*y+85*sin(y*.0011)+440*(1-cos(y*.00086))+38*sin(y*.00041)
def height(x,y):
    d=x-shore(y)
    if d<0: return 0.
    flat=.028*min(d,680)+1.1*sin(x*.009+y*.008)*min(1,d/200)
    bank=max(0,min(1,(d-620)/450)); bank=bank*bank*(3-2*bank)
    seat_rise=7.2*exp(-((x+41)/53)**2-((y+11)/36)**2)
    sand_ridge=5.03*(1.+.15*tanh((x+42.)/15.))*exp(-((x+42.)/46.)**4-((y-46.)/23.)**4)
    return flat+sand_ridge+seat_rise+bank*(35+21*sin(y*.002+x*.003)+14*cos(y*.005-x*.001)+75*exp(-((d-1390-180*sin(y*.002))/385)**2))
