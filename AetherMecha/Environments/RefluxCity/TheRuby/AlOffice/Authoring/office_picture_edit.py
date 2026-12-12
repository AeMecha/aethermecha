"""Source and delivery time for the doorway cut, at 24 frames per second."""
from pathlib import Path

OUT_FRAME = 6 * 24
IN_FRAME = 10 * 24
REMOVED = IN_FRAME - OUT_FRAME
AMBIENCE = ('RackFans','RubyBeyondDoor')

def edit_frame(source):
    if source <= OUT_FRAME:
        return source
    return max(OUT_FRAME,source-REMOVED)

def source_frame(edit):
    return edit if edit < OUT_FRAME else edit+REMOVED

def retained_spans(lo,hi):
    if lo < OUT_FRAME:
        yield lo,min(hi,OUT_FRAME)
    if hi > IN_FRAME:
        yield max(lo,IN_FRAME),hi

def sound_name(name):
    return name+'_DoorEdit' if name in AMBIENCE else name

def write_doorway_ambience(folder):
    import numpy as np
    from scipy.io import wavfile
    for name in AMBIENCE:
        rate,pcm=wavfile.read(folder/(name+'.wav'))
        assert rate==48000 and len(pcm)==52*rate
        join=OUT_FRAME*(rate//24);source=IN_FRAME*(rate//24)
        edited=np.concatenate((pcm[:join],pcm[source:]))
        # Cross only the ambience, using the incoming handle before the splice.
        length=round(.075*rate)
        fraction=(.5-.5*np.cos(np.linspace(0,np.pi,length))).reshape((-1,)+(1,)*(pcm.ndim-1))
        outgoing=pcm[join-length:join].astype(float)
        incoming=pcm[source-length:source].astype(float)
        edited[join-length:join]=np.rint(outgoing*(1-fraction)+incoming*fraction).astype(pcm.dtype)
        wavfile.write(folder/(sound_name(name)+'.wav'),rate,edited)


if __name__=='__main__':
    write_doorway_ambience(Path(__file__).resolve().parents[1]/'Source/Arrival')
