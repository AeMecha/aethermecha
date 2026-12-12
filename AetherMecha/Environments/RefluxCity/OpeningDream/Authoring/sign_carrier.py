from pathlib import Path
root=Path(__file__).resolve().parents[1];src=(root.parent/'DreamsTunnel/Authoring/tunnel.py').read_text()
exec(src[:src.index('def arch(')]);out=root/'Source';g=Batch()
box((0,.02,0),(4.14,.14,1.07),'Iron')
g.face([(-2,-.065,-.5),(2,-.065,-.5),(2,-.065,.5),(-2,-.065,.5)],'KilnGate',[(0,0),(1,0),(1,1),(0,1)])
g.save('SM_EnamelSign')

