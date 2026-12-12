"""Top of the loose ballast, measured in centimetres against the paving datum."""
import numpy as np

def noise(x,y,s):
    ix=np.floor(x);iy=np.floor(y);fx=x-ix;fy=y-iy
    fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy)
    def at(a,b):
        p=np.sin((ix+a)*127.1+(iy+b)*311.7+s)*43758.5453
        return p-np.floor(p)
    return (at(0,0)*(1-fx)+at(1,0)*fx)*(1-fy)+(at(0,1)*(1-fx)+at(1,1)*fx)*fy

def surface(x,y):
    x=np.asarray(x);y=np.asarray(y)
    later=np.clip((y-15)/60,0.,1.)
    tide=(noise(x*.35,y*.42,1)-.45)*13+(noise(x*1.15,y*.94,17)-.5)*4.9
    edge=np.clip((abs(x)-2.5)/2.6,0.,1.)
    return .75+tide+4.4*edge+1.25*later+.65*(noise(x*4,y*4,88)-.5)
