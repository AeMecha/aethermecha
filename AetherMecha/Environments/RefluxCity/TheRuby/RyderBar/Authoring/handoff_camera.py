"""Centimetre marks for the release and reverse three-quarter receiving angle."""
from math import dist

# Both angles stay on the same side of the glass's path, with screen travel to the right.
SERVICE_SHOTS = [
    ('Blue on brass', 240, 261, (73, 1097, 150), (73, 1097, 150),
     (-16, 1132, 133.9), (-16, 1132, 133.9), 52),
    ('Across the rail', 261, 307, (66, 1069, 166), (55, 1065, 158),
     (-10, 1053, 137.7), (-14, 1025, 136.5), 33),
]

def camera_frame(shot,frame):
    name,start,end,a,b,d,e,_=shot
    fraction=min(1.,max(0.,(frame-start)/(end-start-1)))
    fraction=fraction*fraction*(3-2*fraction)
    def move(first,last):
        return tuple(x+(y-x)*fraction for x,y in zip(first,last))
    eye,target=move(a,b),move(d,e)
    focus=move((-17,1147,135),(-17,1120,135)) if name=='Blue on brass' else move((-9,1033,133),(-17,1032,135))
    return eye,target,dist(eye,focus)

