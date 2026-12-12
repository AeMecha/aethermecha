"""Partner phrases in centimetres and degrees, in the dancer's anatomical frame."""
from math import sin,cos,pi

STEPS=('FigureEight','BodyWave','SideRock','ArmVeil')

def phrase(style,p,echo):
    # The answer trails the lead. All harmonics return to the same pose on count sixteen.
    a=2*p+(.38 if echo else 0.);b=2*a;beat=8*p
    if style=='FigureEight':
        pelvis=(7*sin(b),3.7*sin(2*b),-4.5+.9*cos(2*b))
        hips=(4*cos(2*b),7.8*sin(b),11*sin(2*b+.3))
        chest=(-3.4*cos(2*b-.38),-5.3*sin(b-.34),-6.8*sin(2*b-.62))
    elif style=='BodyWave':
        pelvis=(3*sin(a),4.2*cos(b),-6.+2.3*sin(b))
        hips=(8.5*cos(b),3.4*sin(a),4.5*sin(a))
        chest=(9.2*cos(b-1.38),-3.8*sin(a-.4),-4.5*sin(a-.5))
    elif style=='SideRock':
        pelvis=(9.2*sin(b),1.6*sin(beat),-6+2.0*cos(2*b))
        hips=(2.8*cos(2*b),8.6*sin(b),6.4*cos(b))
        chest=(-2.8*cos(2*b-.5),-6.7*sin(b-.35),-7*cos(b-.55))
    else:
        pelvis=(4.8*sin(a),3.1*sin(b+.4),-4.+1.3*cos(b))
        hips=(3.8*cos(b),6.2*sin(a),8.3*sin(a+.8))
        chest=(3.2*sin(b-.45),-4.8*sin(a-.3),-7.8*sin(a+.38))
    return pelvis,hips,chest

def hand_phrase(style,p,side,echo):
    a=2*p+(.38 if echo else 0.);b=2*a;v=side
    if style=='FigureEight':
        # Low hands frame the hips, then one palm traces a diagonal ribbon to the sternum.
        lift=.5+.5*cos(a+v*pi*.5)
        return v*(24+8*cos(b)+6*lift),16+11*lift+5*sin(b+v),4+34*lift,[v*.94,-.33,-.42],[v*.14,.43,-.42+.75*lift]
    if style=='BodyWave':
        lift=.5+.5*cos(b-1.05)
        return v*(19+7*sin(a+v)),19+11*lift+v*3*sin(b),8+36*lift+v*7*sin(a),[v*.85,-.26,-.52],[v*.15,.56,.25-.68*lift]
    if style=='SideRock':
        lift=.5+.5*v*sin(b-.45)
        return v*(22+16*lift),14+8*cos(b-.35)+8*lift,4+21*lift+4*sin(2*b),[v*.89,-.38,-.53],[v*.68,.24,-.31+.46*lift]
    # Alternate a bent arm above the hairline with an open hand below the collarbone.
    lift=.5+.5*v*sin(a)
    return v*(23+12*sin(pi*lift)-6*lift),13+8*cos(a-.5)+6*(1-lift),14+57*lift,[v*.9,-.22,.25+.70*lift],[v*-.45,.36,.8-.95*lift]

def foot_phrase(style,p,side,echo):
    a=2*p+(.38 if echo else 0.);weight=max(0.,-side*sin(2*a))**3
    if style=='SideRock':
        return side*(6+6*weight),side*3.5+2.5*weight,3.1*weight
    if style=='FigureEight':return side*(5.8+1.4*weight),side*3.2+2*weight,1.4*weight
    if style=='BodyWave':return side*(6.1+.5*weight),side*5+.9*weight,.65*weight
    return side*(6+1.5*weight),side*4.5+1.9*weight,1.55*weight
