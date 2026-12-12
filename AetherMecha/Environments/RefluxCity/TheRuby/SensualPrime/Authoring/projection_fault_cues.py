"""Display-frame cues for the two early warnings from Unit 04, at 24 fps."""
FIRST_LOOK = 2664
CONSOLE_CUT = 2852
SECOND_LOOK = 5184
HANDS_CUT = 5252
BACK_TO_FIRE = 5326
# Each run alternates a sideways loss of registration, a missing scan, and a settling image.
# Pairs recur at the console a few frames later as light on Jay's hands.
SLIPS = ((2782, 1.), (2795, -.68), (2821, .63),
         (5202, -.8), (5215, 1.), (5247, -.6), (5278, .8), (5291, -.65))

