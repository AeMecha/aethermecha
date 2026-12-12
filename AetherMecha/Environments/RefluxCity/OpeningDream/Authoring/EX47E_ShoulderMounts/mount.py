"""Measured centre of the load-bearing top pressing, in the carriage coordinate system."""
TOP=[(.683,-.145),(.788,-.212),(1.088,-.205),(1.185,-.122),(1.158,.202),(1.060,.264),(.776,.254),(.699,.181)]
cross=[x*b-y*a for (x,y),(a,b) in zip(TOP,TOP[1:]+TOP[:1])]
def coordinate(axis):
    return sum((p[axis]+q[axis])*w for p,q,w in zip(TOP,TOP[1:]+TOP[:1],cross))/(3*sum(cross))
# 10.6 cm is the outboard offset of the finished EX-47E shoulder pressing.
X=coordinate(0)+.106
# Forward bias along the centreline clears the leading edge at maximum down-tilt.
Y=coordinate(1)-.102
Z=1.871
def pivot(side):return ((-1 if side=='Port' else 1)*X,Y,Z)
# Keep a short reach from the starboard controls and give the projected relief a clear central sightline.
PROJECTOR=(.145,-.704,.900)
GLASS={'Windshield':((.047,.080,.090),.445),'GlassInner':((.059,.095,.102),.095)}
