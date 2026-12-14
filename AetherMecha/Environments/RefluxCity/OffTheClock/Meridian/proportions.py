"""Bone-local longitudinal scaling. Shared by offline FK and Unreal track writer."""


def axis_scale(name):
    digit = name.rsplit("_", 1)[-1]
    if digit[:-1] not in ("Index", "Middle", "Ring", "Little", "Thumb"):
        return 1.0
    if digit[-1] == "1":
        return 0.95 if digit.startswith("Thumb") else 0.87
    # Correct the long terminal pad separately, preserving joint radii.
    if digit[-1] == "3" and not digit.startswith("Thumb"):
        return 0.77
    return 1.0


def digit_length(name):
    if name.endswith("3_end"):
        return axis_scale(name[:-4]) * axis_scale(name[:-5] + "1")
    if name.endswith(("2", "3")):
        return axis_scale(name[:-1] + "1")
    return 1.0

def section(name):
    # X and Z are radial. Y runs along the phalanx. Preserve the broad
    # thumb pad and break the old continuous cylinder across the last joint.
    digit=name.rsplit("_",1)[-1]
    if digit[:-1] not in ("Index","Middle","Ring","Little","Thumb"):
        return 1.,1.
    j=int(digit[-1])-1
    if digit.startswith("Thumb"):
        return [(1.01,1.01),(.99,.98),(.95,.97)][j]
    return [(1.019,1.016),(.949,.963),(.929,.946)][j]
