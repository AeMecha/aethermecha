"""Kiln Gate local rail position in cm. Smoothly brake, dwell and release."""
def kiln_local_x(t):
    # Integral of a cubic smoothstep velocity ramp. All joins preserve acceleration.
    stop = -800.0
    speed = 339.0
    brake, dwell, release, cruise = 33.0, 44.0, 48.0, 55.0
    def integral(q):
        return q**3 - .5*q**4
    # Hold the local on the brake to the pilot's toe-down cut. Recover its
    # original line speed and position smoothly before leaving the driver.
    if release<t<53.5:
        if t<=50.25:t=release
        else:
            q=(t-50.25)/(53.5-50.25)
            t=release+(53.5-release)*q+(release-50.25)*q*(q-1.)
    if t < brake:
        return stop - speed*((dwell-brake)*.5 + brake-t)
    if t < dwell:
        q=(t-brake)/(dwell-brake)
        return stop + speed*(dwell-brake)*(q-integral(q)-.5)
    if t < release:
        return stop
    if t < cruise:
        return stop + speed*(cruise-release)*integral((t-release)/(cruise-release))
    return stop + speed*((cruise-release)*.5+t-cruise)

def lower_shuttle_x(t):
    # Coast through the open shaft; the terminals hold it during the other shots.
    q=max(0.,min(1.,(t-3.)/55.))
    return -6670.+13320.*q*q*(3.-2.*q)
