"""The bar's display clock and its continuously retimed action, at 24 fps."""
FIRST = 2112
END = 2452
LENGTH = END - FIRST
RYDER = 14
RYDER_RECORDING = 'Ryder_AzureCloud_Dingo.mp3'
# Dialogue fader trim shared by the film mix and the native audio tracks.
VOICE_TRIM = 10 ** (-1.75 / 20)
POUR = 136
KIKI = 212
ICE = 307
GLIDE = 248
# (start, end, ramp length, extra display frames). Each shoulder eases the speed.
SLOW_PASSES = ((136, 206, 6, 40), (248, 306, 6, 32))
DUCK = [(0,1.),(10,.70),(23,.43),(117,.43),(135,.47),(159,.56),(195,.54),
        (208,.41),(224,.33),(260,.33),(271,.46),(297,.57),(310,.70),(LENGTH-1,1.)]

def action_frame(frame):
    """Integrate two smooth speed ramps. Preserve subframes for hands, glass and groom."""
    def integrated_step(elapsed, ramp):
        if elapsed <= 0:
            return 0.
        if elapsed >= ramp:
            return elapsed-ramp*.5
        t=elapsed/ramp
        return ramp*(t**3-.5*t**4)
    source=float(frame)
    for start,end,ramp,extra in SLOW_PASSES:
        span=end-start-ramp
        source-=extra/span*(integrated_step(frame-start,ramp)-integrated_step(frame-end+ramp,ramp))
    return source

def display_frame(source):
    """Find the instant an action cue reaches the screen."""
    low,high=0.,float(LENGTH)
    for _ in range(34):
        mid=(low+high)*.5
        if action_frame(mid)<source:
            low=mid
        else:
            high=mid
    return (low+high)*.5

def groom_sections(ticks_per_frame):
    # Cache source offsets are Sequencer ticks. Subdivide only the easing shoulders.
    cuts={0,LENGTH}
    for start,end,ramp,_ in SLOW_PASSES:
        cuts.update(range(start,start+ramp+1,2))
        cuts.update(range(end-ramp,end+1,2))
    edges=sorted(cuts)
    return [(i,j,(action_frame(j)-action_frame(i))/(j-i),round(action_frame(i)*ticks_per_frame))
            for i,j in zip(edges,edges[1:])]
