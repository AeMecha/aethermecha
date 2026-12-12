"""Map the approved vocal attribution to time-locked solo, duet and answering shots."""
import json, math
from pathlib import Path

source = Path(__file__).resolve().parents[1] / 'Source'
performance = source.parents[1] / 'DistantSoulUndergrowth/Source'
phrases = json.loads((performance / 'phrases.json').read_text())
FPS = 24

def frame(t):
    return round(FPS*t)

def make_score():
    transitions = []
    state = 'Jay'
    def change(start, finish, target):
        nonlocal state
        assert state != target and start < finish
        first,last=frame(start), frame(finish)
        if transitions: assert first > transitions[-1]['last'], (first,transitions[-1])
        transitions.append(dict(first=first,last=last,source=state,target=target))
        state = target
    # Distant, wordless soprano answers the tunnel theme. All instrumental
    # passages use one location at a time, with full-frame optical dissolves.
    for a,b,target in [(6.9,9.0,'Lhaeira'),(15.8,17.8,'Jay'),(28.8,30.65,'Lhaeira'),
                       (39.2,40.75,'Jay'),(51.9,54.0,'Lhaeira'),(60.65,62.65,'Jay')]:
        change(a,b,target)
    def start_duet(index,lead):
        begin=phrases[index]['begin']
        change(begin-lead,begin,'Both')
    def end_duet(index,tail,solo):
        stop=phrases[index]['end']
        change(stop,stop+tail,solo)
    start_duet(2,1.18);end_duet(2,.58,'Jay')
    start_duet(6,.91);end_duet(7,1.05,'Lhaeira')
    for a,b,target in [(143.25,144.88,'Jay'),(148.05,149.65,'Lhaeira'),
                       (155.65,157.35,'Jay'),(176.62,178.33,'Lhaeira'),
                       (199.49,201.12,'Jay'),(209.75,210.55,'Lhaeira'),
                       (219.02,220.72,'Jay')]:
        change(a,b,target)
    start_duet(29,1.33);end_duet(29,.54,'Lhaeira')
    start_duet(31,.76);end_duet(31,.56,'Lhaeira')
    start_duet(33,.66);end_duet(33,.48,'Lhaeira')
    start_duet(35,.66);end_duet(35,.48,'Lhaeira')
    start_duet(37,.73);end_duet(38,.55,'Lhaeira')
    for a,b,target in [(264.70,266.65,'Jay'),(271.6,273.0,'Lhaeira'),
                       (275.62,277.02,'Jay'),(280.27,280.96,'Lhaeira'),
                       (283.54,284.23,'Jay'),(286.11,286.87,'Lhaeira')]:
        change(a,b,target)
    return dict(fps=FPS,frames=7674,opening='Jay',transitions=transitions)

def state_at(score,i):
    current=score['opening']
    for tr in score['transitions']:
        if i<=tr['first']: break
        if i<tr['last']:
            return tr['source'],tr['target'],(i-tr['first'])/(tr['last']-tr['first'])
        current=tr['target']
    return current,current,0.

if __name__=='__main__':
    score=make_score()
    for p in phrases:
        middle=frame((p['begin']+p['end'])/2)
        assert state_at(score,middle)[:2]==(p['singer'],p['singer']),p
    (source/'voice_edit.json').write_text(json.dumps(score,indent=2))
    print('Verified lyric centres',len(phrases),'duet entrances',sum(tr['target']=='Both' for tr in score['transitions']))
