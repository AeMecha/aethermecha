from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import *
if early:
    for name, d in [('Study_Front', (0, -1, 0)), ('Study_Profile', (-1, 0, 0))]:
        shot(name, (0, -.008, 1.615), d, .495, (650, 650))
else:
    for name, d in [('Front', (0, -1, 0)), ('Back', (0, 1, 0)), ('FacingLeft', (1, 0, 0)),
                    ('FacingRight', (-1, 0, 0))]:
        shot(name, (0, -.018, .925), d, 1.99, (750, 1100))
    shot('Face', (0, -.025, 1.60), (.12, -1, .045), .486, (980, 1000))
    shot('Portrait', (0, -.026, 1.52), (.28, -1, .055), .70, (950, 1030))
    shot('Boot', (.054, -.033, .182), (.60, -1, .28), .425, (840, 860))
    hand = arm.pose.bones['J_Bip_L_Hand']
    point = arm.matrix_world @ hand.head
    shot('Glove', point + Vector((.015, -.01, -.024)), (.75, -1, .15), .24, (820, 820))
