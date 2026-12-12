"""Rest-space hair and beard boundaries shared by the UV baker and the groom."""
import numpy as np


def smooth(low, high, values):
    k = np.clip((values-low)/(high-low), 0., 1.)
    return k*k*(3.-2.*k)


def temple_height(angle):
    # A persistent central forelock, two recessed corners, and a short point in front of each ear.
    a = np.abs(angle)
    angles = [0., .23, .44, .71, .86, 1.05, 1.17, 1.30, 1.49, 1.79, 1.97, 2.22, 2.55, np.pi]
    heights = [1.674, 1.677, 1.695, 1.707, 1.701, 1.661, 1.643, 1.590, 1.632, 1.631, 1.612, 1.585, 1.573, 1.565]
    idx = np.minimum(np.searchsorted(angles, a, side='right')-1, len(angles)-2)
    x, z = np.asarray(angles), np.asarray(heights)
    k = smooth(x[idx], x[idx+1], a)
    return z[idx] + (z[idx+1]-z[idx])*k + .0008*np.sin(7.*angle)


def beard_growth(x, y, z):
    x = np.abs(x)
    # Cheek line rises from the corner of the mouth toward the sideburn.
    cheek = 1.550 + .041*smooth(.020, .089, x) + .0008*np.sin(137*x)
    side = smooth(.021, .038, x)*(1.-smooth(cheek-.005, cheek+.003, z))
    chin = (1.-smooth(1.527, 1.536, z)) * (1.-smooth(.034, .058, x))
    soul_patch = np.exp(-(x/.014)**2) * (1.-smooth(1.529, 1.536, z))
    upper_lip = 1.5534 - .0075*smooth(.010, .034, x)
    moustache = np.exp(-((z-upper_lip)/.0045)**4)*(1.-smooth(.026, .038, x))
    moustache *= .55+.45*smooth(.0015, .006, x)
    mask = np.maximum.reduce([side, chin, soul_patch, moustache])
    mask *= 1.-smooth(.076,.094,x)*smooth(-.027,-.012,y)*smooth(1.556,1.565,z)
    mask *= 1.-smooth(-.059,-.028,y)*(1.-smooth(1.507,1.528,z))
    # Cut cleanly around ears, the throat and the wet lip.
    mask *= (1.-smooth(-.022, .004, y)) * smooth(1.476, 1.502, z)
    lips = (1.-smooth(.020, .031, x))*(1.-smooth(.0039,.0064,np.abs(z-1.5418)))
    return np.clip(mask*(1.-lips), 0., 1.)
