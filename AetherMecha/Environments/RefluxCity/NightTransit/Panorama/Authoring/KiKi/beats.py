"""Manual speech and reaction score at 24 fps. Timing in the original coach frame numbers."""

import math

# A, I, U, E, O, closure, rounded lip protrusion, lower lip to teeth
SOUNDS = {
    "_": (0, 0, 0, 0, 0, 0.79, 0, 0),
    "m": (0, 0, 0, 0, 0, 1, 0, 0),
    "f": (0, 0.25, 0, 0.08, 0, 0, 0, 0.6),
    "s": (0, 0.51, 0, 0.124, 0, 0, 0, 0),
    "t": (0, 0.26, 0, 0.12, 0, 0, 0, 0),
    "sh": (0, 0.08, 0.39, 0.09, 0, 0, 0.53, 0),
    "th": (0.048, 0.31, 0, 0.13, 0, 0, 0, 0.07),
    "i": (0, 0.54, 0, 0.27, 0, 0, 0, 0),
    "e": (0.052, 0.21, 0, 0.46, 0, 0, 0, 0),
    "ai": (0.48, 0, 0, 0.14, 0, 0, 0, 0),
    "ah": (0.355, 0, 0, 0.08, 0, 0, 0, 0),
    "a": (0.27, 0.04, 0, 0.03, 0, 0, 0, 0),
    "r": (0.048, 0, 0.34, 0, 0.055, 0, 0.39, 0),
    "w": (0, 0, 0.59, 0, 0.049, 0, 0.82, 0),
    "oo": (0, 0, 0.44, 0, 0.16, 0, 0.68, 0),
    "o": (0.04, 0, 0.11, 0, 0.29, 0, 0.41, 0),
    "er": (0.091, 0.13, 0.16, 0.13, 0, 0, 0.21, 0),
    "breath": (0.044, 0, 0, 0.074, 0, 0, 0, 0),
}
# Transitions start just before their acoustic events. Holds on closures survive shutter sampling.
R = [
    (715, "th"),
    (717, "t"),
    (719, "ai"),
    (721, "i"),
    (722.5, "m"),
    (724, "m"),
    (725.7, "i"),
    (727, "s"),
    (729, "r"),
    (732, "ai"),
    (734, "ah"),
    (737, "i"),
    (739, "t"),
    (742, "_"),
    (871, "_"),
    (873, "breath"),
    (875, "s"),
    (878, "a"),
    (880, "sh"),
    (882, "i"),
    (884, "s"),
    (886, "t"),
    (889, "ai"),
    (892, "e"),
    (894, "i"),
    (896, "f"),
    (898, "f"),
    (901, "breath"),
    (905, "_"),
    (908, "m"),
    (910, "m"),
    (912, "a"),
    (913, "t"),
    (914.5, "e"),
    (916, "i"),
    (918, "w"),
    (921, "e"),
    (925, "i"),
]
J = [
    (715, "_"),
    (742, "_"),
    (745, "r"),
    (748, "a"),
    (752, "ai"),
    (756, "e"),
    (760, "i"),
    (764, "t"),
    (766, "s"),
    (770, "_"),
    (773, "_"),
    (775, "i"),
    (778, "oo"),
    (780, "t"),
    (782, "o"),
    (784, "w"),
    (786, "i"),
    (789, "oo"),
    (791, "r"),
    (793.5, "ai"),
    (795.5, "i"),
    (797, "t"),
    (799, "er"),
    (802, "_"),
    (808, "m"),
    (809.5, "m"),
    (811, "a"),
    (813, "t"),
    (815, "o"),
    (817, "t"),
    (819, "e"),
    (820, "t"),
    (821, "m"),
    (822.25, "m"),
    (825, "ai"),
    (827, "t"),
    (828, "w"),
    (829.5, "e"),
    (831, "t"),
    (832, "s"),
    (834, "a"),
    (835, "m"),
    (836, "m"),
    (837.75, "ah"),
    (839, "th"),
    (840, "er"),
    (841, "t"),
    (844, "ai"),
    (846, "i"),
    (847, "t"),
    (848, "e"),
    (850, "s"),
    (852, "th"),
    (853.5, "e"),
    (854.8, "er"),
    (856, "f"),
    (857.25, "f"),
    (859.5, "er"),
    (861, "e"),
    (863, "s"),
    (866, "s"),
    (867, "t"),
    (870, "_"),
    (925, "_"),
]


def smooth(x):
    t = max(0.0, min(1.0, x))
    return t * t * (3 - 2 * t)


def mark(f, start, peak, release, end):
    return smooth((f - start) / (peak - start)) * smooth((end - f) / (end - release))


def speech(f, score):
    if f <= score[0][0]:
        return SOUNDS[score[0][1]]
    for (x, a), (y, b) in zip(score, score[1:]):
        if f <= y:
            t = smooth((f - x) / (y - x))
            return tuple(i + (j - i) * t for i, j in zip(SOUNDS[a], SOUNDS[b]))
    return SOUNDS[score[-1][1]]


def expression(f, jay):
    def beat(*v):
        return mark(f, *v)

    a, i, u, e, o, shut, purse, labial = speech(f, J if jay else R)
    blink = sum(
        0.998 * math.exp(-(((f - x) / (1.25 if f < x else 2.0)) ** 2))
        for x in ([741, 804, 887] if jay else [752, 837, 902])
    )
    if jay:
        # The slow 'right', a breath, then the private joke he cannot help smiling at.
        smile = (
            0.1
            + 0.40 * beat(726, 751, 759, 775)
            + 0.54 * beat(764, 794, 803, 824)
            + 0.61 * beat(822, 847, 865, 895)
        )
        arch = (
            0.43 * beat(733, 746, 750, 770)
            + 0.58 * beat(788, 797, 803, 818)
            + 0.36 * beat(815, 823, 826, 842)
        )
        left = 0.9 * smile
        right = (
            0.48 * smile
            + 0.24 * beat(779, 795, 804, 816)
            + 0.21 * beat(842, 857, 867, 878)
        )
        l, r = 0.13 + arch, 0.09 + arch * 0.4 + 0.09 * beat(834, 850, 855, 871)
        heavy = 0.045 + 0.088 * beat(792, 798, 802, 812)
    else:
        # He commits to 'right', looks down and swallows a grin, then concedes on the exhale.
        smile = (
            0.075
            + 0.27 * beat(710, 728, 737, 751)
            + 0.55 * beat(750, 767, 778, 813)
            + 0.37 * beat(825, 854, 864, 884)
            + 0.21 * beat(884, 898, 901, 912)
        )
        arch = (
            0.39 * beat(705, 723, 727, 738)
            + 0.66 * beat(736, 746, 751, 762)
            + 0.55 * beat(768, 788, 796, 818)
            + 0.4 * beat(849, 860, 865, 886)
        )
        left = 0.45 * smile + 0.125 * beat(764, 779, 788, 801)
        right = smile
        l, r = 0.095 + 0.37 * arch, 0.08 + arch
        heavy = (
            0.084 + 0.082 * beat(754, 768, 777, 794) + 0.097 * beat(874, 895, 897, 910)
        )
    return dict(
        MTH_A=a,
        MTH_I=i,
        MTH_U=u,
        MTH_E=e,
        MTH_O=o,
        MTH_Close=shut,
        MTH_Up=0.0,
        Act_Purse=purse,
        Act_Press=shut * 0.74,
        Act_Labial=labial,
        Act_Jaw=min(1.0, 1.62 * (a + o) + 0.67 * e + 0.32 * u),
        Act_CornerL=left,
        Act_CornerR=right,
        Act_CheekL=left * 0.74,
        Act_CheekR=right * 0.74,
        Act_ArchL=l,
        Act_ArchR=r,
        BRW_Fun=0.18 + 0.32 * smile,
        BRW_Sorrow=0.036 if jay else 0.125,
        EYE_Close=heavy + (1 - heavy) * blink,
        EYE_Fun=0.57 * smile * (1 - blink),
    )


def body(f, bone, jay):
    def beat(*v):
        return mark(f, *v)

    roll = (
        0.38 * beat(747, 761, 765, 781)
        - 0.23 * beat(780, 790, 795, 811)
        + 0.32 * beat(841, 855, 860, 877)
    )
    if jay:
        focus = beat(769, 796, 835, 872)
        nod = (
            3.5 * focus
            + 2.3 * beat(740, 753, 758, 773)
            - 2.4 * beat(789, 800, 804, 815)
            + 2.25 * beat(813, 824, 828, 844)
            - 1.5 * beat(858, 868, 871, 893)
        )
        turn = -13.1 * focus - 4.1 * beat(846, 858, 866, 890)
        lean = -3.7 * beat(742, 781, 809, 853) + 1.65 * beat(841, 863, 872, 895)
        glance = (
            -0.75 - 3.55 * beat(798, 806, 817, 825) + 1.9 * beat(839, 841, 860, 866),
            0,
            -5.8 * beat(770, 775, 805, 809)
            + 5.0 * beat(802, 807, 819, 823)
            - 8.7 * beat(817, 822, 836, 841)
            - 7.2 * beat(843, 848, 871, 877),
        )
        breath = (
            0.45 * beat(756, 771, 775, 788)
            + 0.48 * beat(789, 804, 807, 828)
            - 0.28 * beat(833, 858, 866, 882)
        )
    else:
        away = beat(751, 767, 775, 805)
        nod = (
            2.4 * beat(712, 728, 732, 743)
            - 4.45 * away
            - 1.7 * beat(820, 838, 844, 857)
            + 1.22 * beat(850, 867, 875, 885)
            - 3.2 * beat(883, 900, 903, 920)
        )
        turn = (
            -6.8 * away
            + 2.3 * beat(784, 802, 819, 840)
            - 5.3 * beat(860, 888, 897, 918)
        )
        lean = 2.9 * beat(743, 770, 782, 816) - 2.34 * beat(853, 877, 892, 915)
        glance = (
            -3.6 * beat(748, 753, 777, 782)
            - 3.3 * beat(851, 855, 862, 866)
            - 3.85 * beat(893, 897, 903, 912),
            0,
            -6.3 * beat(749, 754, 774, 781)
            + 2.9 * beat(782, 787, 797, 813)
            - 5.1 * beat(862, 867, 898, 906),
        )
        breath = (
            -0.41 * beat(718, 735, 740, 762)
            + 0.57 * beat(753, 775, 781, 812)
            + 0.57 * beat(842, 865, 870, 884)
            - 0.49 * beat(876, 898, 904, 918)
        )
    if "Eye" in bone:
        return glance
    if "Chest" in bone:
        return (breath, roll, 0.09 * turn)
    if "Neck" in bone:
        return (0.32 * nod, 0.29 * lean, turn * 0.32)
    return (0.68 * nod, 0.71 * lean, 0.59 * turn)
