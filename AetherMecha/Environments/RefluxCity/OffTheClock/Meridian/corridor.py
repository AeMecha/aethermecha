"""A short service return past the existing landing. All lengths in metres."""
from pathlib import Path
exec((Path(__file__).resolve().parent.parent / "Contacts/fabricate.py").read_text().split("for script in [")[0])
# Two parallel return pipes with insulated sections beyond the yellow stripe.
for i,(y,z,r) in enumerate([(5.99,2.07,.095),(6.04,1.80,.048)]):
    c((-5.66,y,z),(-1.69,y,z),r,["Steel","Teal"][i])
    for x in [-5.31,-4.72,-3.03,-2.44,-1.74]:
        c((x,y,z),(x+.036,y,z),r+.017,"Zinc")
        c((x+.036,y,z),(x+.059,y,z),r+.002,"Rubber")
    c((-5.66,y,z),(-5.66,y,.04),r,"Cast")
for x in [-4.73,-3.04,-2.45]:
    b((x,6.12,1.85),(.079,.095,3.70),"Cast")
    b((x,6.01,1.68),(.065,.37,.055),"Steel")
    for z in ((.54,.64,1.02) if x==-4.73 else ()):
        c((-5.37,5.89,z),(-1.68,5.89,z),.023,"Steel")
    for k in range(3):
        b((x,6.05,.39+k*.058),(.081,.052,.032),"Ochre")
for i,x in enumerate([-3.95,-1.49,.79]):
    b((x,6.62,2.57),(.76,.28,.14),"Frame")
    b((x,6.47,2.52),(.55,.031,.043),"Spare" if i==0 else "Mint")
    for dx in [-.295,.295]:
        c((x+dx,6.56,2.61),(x+dx,6.56,3.91),.015,"Black")
for x in [-4.4,-3.91]:
    b((x,4.21,1.9),(.22,.24,3.8),"Cast")
    for z in (.31,2.11,2.37):
        b((x,4.21,z),(.26,.27,.047),"Zinc")
for z in [2.32,2.45]:
    c((-5.6,4.4,z),(-1.98,4.4,z),.049,"Steel")
for i in range(11):
    b((-5.54,4.3+.125*i,1.34),(.083,.037,2.68),"Steel")
b((-5.65,4.97,1.77),(.08,.75,.082),"Mint")
# Glancing views through the service return, ties and splash curb.
for idx,x in enumerate((-2.12,-3.74,-5.21)):
    beam((x,6.08,2.52),(x,5.42,3.41),.063,.075,"Cast")
    for y in (4.52,5.86):
        b((x,y,.089),(.115,.16,.17),"Steel")
        c((x,y,.12),(x,y,.97),.025,"Frame")
        c((x,y,.90),(x,y,.933),.026,"Ochre")
    for z in (.59,.96):
        c((x,5.86,z),(x+1.45,5.86,z),.023,"BrushedMetal")
    for j in range(9):
        b((x+j*.18,5.54,.011),(.155,.38,.022),"Cast")
        b((x+j*.18,5.54,.024),(.083,.029,.004),"Rubber")
for i in range(4):
    y=4.7+.119*i
    wire([(-5.88,y,2.8),(-4.18,y,2.42+.033*i),(-2.66,y,2.61),(-1.57,y,2.38)],.024,"Black")
for j in range(8):
    b((-5.4,4.32+.126*j,1.79),(.049,.056,1.13),"Cast")
part("PipeGallery",.0024)
(root/"Corridor.json").write_text(json.dumps(fab.modules,indent=2))
