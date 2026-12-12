"""The blue signs along the line and their reach into each coach, in centimetres."""
import math
SIGNS=((-305.,475.),(3480.,690.),(4520.,530.),(8050.,660.))
def blue_at(x):
    return max(math.exp(-((x-center)/width)**2) for center,width in SIGNS)
def shader_blue():
    terms=['exp(-pow(abs(P.x-(%.2f))/%.2f,2.0))'%(x,r) for x,r in SIGNS]
    return 'max(max('+terms[0]+','+terms[1]+'),max('+terms[2]+','+terms[3]+'))'

