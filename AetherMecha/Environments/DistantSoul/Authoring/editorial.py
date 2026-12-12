"""The two camera rolls and transitions share the same measured frame clock."""
import json,math
from pathlib import Path
src=Path(__file__).resolve().parents[1]/'Source'
tim=json.loads((src/'timing.json').read_text())
end=math.ceil(tim['duration']*24)
def cue(sec):
 if sec==0:return 0
 return round(24*min(tim['beats'],key=lambda b:abs(b-sec)))
# Orbital relay, liquid threshold, and a soft optical double exposure.
crossings=[
 (14.1,3.5,'veil'),(22.1,3.8,'ripple'),(34.7,4.1,'gate'),(44.8,3.0,'veil'),
 (54.4,3.1,'ripple'),(60.3,3.3,'veil'),(105.6,4.4,'gate'),
 (144.8,4.9,'ripple'),(151.4,3.8,'veil'),(157.1,3.4,'gate'),
 (183.7,3.8,'veil'),(200.0,1.75,'veil'),(209.0,2.2,'ripple'),
 (219.4,2.7,'veil'),(224.3,3.6,'gate'),(234.8,1.45,'veil'),
 (237.0,1.9,'ripple'),(251.9,2.8,'gate'),(255.7,3.25,'veil'),
 (274.2,4.2,'ripple'),(290.2,3.6,'veil'),(311.3,2.8,'ripple'),(315.35,2.9,'veil')]
# A second exposure appears briefly inside the solo shot in these phrases.
echoes=[(7.8,3.8,.22),(92.4,3.9,.20),(98.6,4.1,.35),(130.4,2.9,.23),
 (170.7,3.8,.36),(193.2,3.6,.28),(205.8,2.8,.24),(243.1,3.8,.16),(267.1,4.5,.26),(285.9,3.8,.23)]
tunnel=[(0,'relay'),(5.9,'boots'),(10.4,'follow'),(17.4,'water'),(23.5,'wide'),(29.4,'three'),(36.1,'profile'),(43,'sign'),(48,'departure'),(56.7,'relay'),(63,'tracking'),(68.1,'verse'),(73.8,'portrait'),(80.1,'three'),(85,'face'),(90.6,'verse'),(96.8,'eyes'),(101.0,'profile'),(113,'wide'),(126,'portrait'),(141.3,'relay'),(148.3,'boots'),(155.4,'tracking'),(161.7,'verse'),(165.7,'three'),(169.2,'face'),(175.9,'profile'),(183,'wide'),(195.8,'three'),(201.3,'portrait'),(205.4,'eyes'),(215.8,'relay'),(221,'three'),(229.1,'profile'),(235.2,'portrait'),(241.1,'verse'),(248.3,'wide'),(253.6,'relay'),(262,'tracking'),(271.7,'water'),(278,'portrait'),(282.6,'verse'),(286.8,'eyes'),(297,'wide'),(306,'relay'),(313,'face')]
forest=[(0,'pond'),(9.6,'canopy'),(17.8,'glade'),(24,'root'),(30.8,'pond'),(38.7,'profile'),(46,'wide'),(50.2,'root'),(57.6,'portrait'),(63.1,'canopy'),(73.8,'glade'),(86.7,'pond'),(94.6,'eyes'),(105,'approach'),(110.2,'portrait'),(117,'profile'),(123.5,'eyes'),(129.5,'orbit'),(134.4,'portrait'),(138.7,'pond'),(146.9,'root'),(151.9,'glade'),(161.1,'canopy'),(169.2,'eyes'),(178.4,'pond'),(184.1,'steps'),(187.8,'portrait'),(193.5,'profile'),(197.2,'eyes'),(207.4,'approach'),(211,'portrait'),(215.1,'eyes'),(220.3,'pond'),(225.2,'together'),(230.4,'overjay'),(234.3,'reverse'),(239.0,'duetclose'),(244.6,'overlhaeira'),(248.1,'togetherwide'),(255.9,'wake'),(264.4,'pond'),(269.3,'withdraw'),(276.5,'root'),(284.1,'portrait'),(291.1,'profile'),(296.3,'eyes'),(302.0,'withdraw'),(307.6,'whisper'),(311.1,'pond'),(316.4,'whisper')]
def roll(cuts):
 fr=[cue(s) for s,name in cuts]+[end]
 return [[a,b,name] for a,b,(_,name) in zip(fr,fr[1:],cuts)]
plan=dict(frames=end,speed=json.loads((src/'speeds.json').read_text()),Tunnel=roll(tunnel),Forest=roll(forest),
 transitions=[[cue(t),round(d*24),k] for t,d,k in crossings],echoes=[[cue(t),round(d*24),w] for t,d,w in echoes])
(src/'cut.json').write_text(json.dumps(plan,indent=1))
