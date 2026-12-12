"""The two camera rolls and transitions share the same measured frame clock."""
import json,math
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'Source'
tim=json.loads((src/'timing.json').read_text())
end=math.ceil(tim['duration']*24)
drums=json.loads((src/'drums.json').read_text())
def cue(sec):
 if sec==0:return 0
 candidates=[(abs(t-sec)-.036*min(1.6,p),t) for t,p in drums if abs(t-sec)<.205]
 return round(24*(min(candidates)[1] if candidates else min(tim['beats'],key=lambda b:abs(b-sec))))
# Orbital relay, liquid threshold, and a soft optical double exposure.
crossings=[
 (14.1,3.4,'veil'),(22.7,3.1,'ripple'),(34.7,3.8,'gate'),(44.8,2.8,'veil'),
 (54.4,3.1,'ripple'),(60.3,3.3,'veil'),(105.8,2.5,'gate'),
 (143.7,3.3,'ripple'),(149.3,1.9,'veil'),(157.3,3.2,'gate'),
 (176.4,2.1,'veil'),(200.2,1.3,'veil'),(210.15,.9,'ripple'),
 (219.5,2.2,'veil'),(224.6,2.85,'gate'),
 (266.2,3.4,'ripple'),(280.78,.58,'veil'),(283.95,.60,'veil'),
 (286.56,.67,'veil')]
echoes=[(8.5,3.1,.26),(81.9,5.8,.95),(101.3,8.8,.97),(132.3,3.1,.23),
 (171.,2.3,.25),(194.6,3.4,.21),(205.9,2.4,.22),(269.7,3.4,.25)]
tunnel=[(0,'relay'),(5.9,'boots'),(10.4,'follow'),(17.4,'water'),(23.5,'wide'),(29.4,'three'),(36.1,'profile'),(43,'sign'),(48,'tracking'),(56.7,'relay'),(63,'tracking'),(68.1,'verse'),(73.8,'portrait'),(79.8,'portrait'),(85,'face'),(90.6,'verse'),(96.8,'eyes'),(101.0,'profile'),(113,'wide'),(126,'portrait'),(141.3,'relay'),(148.3,'boots'),(155.4,'tracking'),(161.7,'verse'),(165.7,'three'),(169.2,'face'),(175.9,'profile'),(183,'wide'),(195.8,'three'),(201.3,'portrait'),(205.4,'eyes'),(215.8,'breach'),(221,'breach'),(229.1,'profile'),(235.2,'portrait'),(241.1,'verse'),(248.3,'wide'),(253.6,'relay'),(262,'tracking'),(268.4,'breach'),(273.6,'follow'),(278,'portrait'),(282.6,'verse'),(286.8,'eyes'),(297,'wide'),(306,'relay'),(313,'face')]
forest=[(0,'pond'),(9.6,'canopy'),(17.8,'glade'),(24,'root'),(30.8,'pond'),(38.7,'profile'),(46,'wide'),(50.2,'root'),(57.6,'portrait'),(63.1,'canopy'),(73.8,'profile'),(86.7,'pond'),(94.6,'portrait'),(105,'steps'),(109.6,'portrait'),(117,'profile'),(123.5,'eyes'),(129.5,'orbit'),(134.4,'portrait'),(138.7,'ruins'),(147.2,'arcade'),(153.4,'steps'),(161.1,'canopy'),(169.2,'ruins'),(176.8,'portrait'),(182.4,'arcade'),(185.4,'steps'),(187.8,'portrait'),(193.5,'profile'),(197.2,'eyes'),(207.4,'approach'),(211,'portrait'),(215.1,'eyes'),(220.3,'arcade'),(225.2,'together'),(229.5,'portrait'),(232.45,'duetclose'),(235.72,'overjay'),(239.0,'duetclose'),(243.25,'portrait'),(245.0,'together'),(248.1,'togetherwide'),(250.6,'portrait'),(257.6,'togetherwide'),(262.85,'ruins'),(269.3,'withdraw'),(276.5,'portrait'),(284.1,'profile'),(291.1,'profile'),(296.3,'eyes'),(302.0,'withdraw'),(307.6,'whisper'),(311.1,'ruins'),(315.7,'withdraw')]
def roll(cuts):
 fr=[cue(s) for s,name in cuts]+[end]
 return [[a,b,name] for a,b,(_,name) in zip(fr,fr[1:],cuts)]
plan=dict(frames=end,speed=json.loads((src/'speeds.json').read_text()),Tunnel=roll(tunnel),Forest=roll(forest),
 transitions=[[cue(t),round(d*24),k] for t,d,k in crossings],echoes=[[cue(t),round(d*24),w] for t,d,w in echoes])
(src/'cut.json').write_text(json.dumps(plan,indent=1))
