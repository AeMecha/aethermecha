"""Transfer 06 domestic retrofit. Manufacturing coordinates in m. Keep instrument datums."""
from pathlib import Path
common=Path(__file__).resolve().parents[1]/"Contacts"
exec((common/"fabricate.py").read_text().split("for script in [")[0])

def stud(p,n=Z,r=.0035):
    p=V(p)
    c(p,p+n*.0013,r*1.28,"Rubber",18)
    c(p+n*.0013,p+n*.0023,r,"Zinc",20)
    c(p+n*.0023,p+n*.00248,r*.55,"Black",6)

def pt(a,r,z):
    return V((cos(a)*r,sin(a)*r,z))

def top(s,x,y,z,h=.005,ink="Spare"):
    flat(s,(x,y,z),h,h*.79*len(s),ink)

# The operator stands on +Y at the keyboard. A reclaimed radio keyboard
# has the I key on the right home position, swapped with the semicolon.
code=(common/"devices.py").read_text()
exec(code[code.index("tx = (\n"):code.index("exec(tx, globals())")])
exec(tx[:tx.index("plaque((0.119")]+tx[tx.index("p = V((0.499"):])
exec(code[code.index("annulus("):code.index('part("Deck"')])
plaque((.119,-.963,.7545),X,Y,.566,.184,.014,.019,"Steel")
plaque((.119,-.963,.7642),X,Y,.562,.179,.012,.003,"Rubber")
band((.119,-.963,.766),X,Y,.56,.177,.012,.005,.009,"Frame")
for x in [-.154,.392]:
    for y in [-1.043,-.883]: stud((x,y,.768))
for i in [13,14]:
    b((-.134+i*.0296-.0148,-.963,.766),(.002,.152,.0018),"Steel")
rows=["ESC 1 2 3 4 5 6 7 8 9 0 - + DEL F1 F2 F3 F4","TAB Q W E R T Y U ; O P [ ] RST 7 8 9 /","FN A S D F G H J K L I : ' ENT 4 5 6 *","SFT Z X C V B N M , . ? UP ALT END 1 2 3 -","CTL OPT SYS ALT _ _ _ _ _ _ LT DN RT HME 0 . OK +"]
def cap(i,j,ch):
    x,y=-.134+j*.0296,-1.025+i*.031
    special=j>=14 or len(ch)>1
    p=V((x,y,.776))
    plaque(p-Z*.004,X,Y,.026,.025,.003,.009,"Frame")
    plaque(p+Z*.0026,X,Y,.0245,.0238,.003,.0088,"Steel" if special else "Spare")
    top(ch,x,y-.001,.78312,.006 if len(ch)==1 else .0048,"Porcelain" if special else "Black")
    if ch in ("G","H","I","L","F","J"):
        b((x,y+.008,.7833),(.009,.0015,.00058),"Ochre" if ch in ("G","H","I","L") else "Frame")
    return tuple(p)
for i,row in enumerate(rows):
    for j,ch in enumerate(row.split()):
        if ch not in ("G","H","L","I","_"): cap(i,j,ch)
part("Writing",.00048)
for j,ch in zip((5,6,9,10),"GHLI"):
    part("Key"+ch,.00048,cap(2,j,ch))

# Recessed socket and glass display strip share a perimeter gasket.
def face(x,z,y,w,h,r,d,m):
    plaque((x,y,z),-X,Z,w,h,r,d,m)
def text(s,x,z,y,h,w,m="Spare"):
    letters(s,(x,y,z),-X,h,w,m)
for y,w,h,d,m in [(2.905,.42,.75,.097,"Cast"),(2.854,.398,.733,.009,"Rubber"),(2.837,.39,.724,.028,"Steel"),(2.821,.371,.701,.006,"Frame")]:
    face(-1.88,1.30,y,w,h,.029,d,m)
face(-1.88,1.415,2.814,.321,.19,.017,.01,"Black")
band((-1.88,2.809,1.415),-X,Z,.326,.195,.018,.006,.003,"Steel")
text("PRIVATE   /   06",-1.88,1.453,2.806,.018,.227,"Mint")
text("J.  +  R.",-1.88,1.377,2.806,.022,.127)
for i in range(6):
    face(-1.88,1.565+.009*i,2.817,.17,.004,.001,.004,"Black")
for s in [-1,1]:
    for z in (.988,1.61): stud((-1.88+s*.157,2.818,z),-Y,.0058)
face(-1.825,1.174,2.816,.202,.232,.016,.009,"Rubber")
for i,ch in enumerate("123456789*0#"):
    x,z=-1.763-.062*(i%3),1.252-.052*(i//3)
    face(x,z,2.811,.056,.047,.007,.006,"Black")
    face(x,z,2.807,.051,.042,.006,.006,"Steel")
    face(x,z,2.803,.048,.039,.005,.003,"Spare" if i<9 else "Teal")
    text(ch,x,z,2.8006,.018,.014,"Black" if i<9 else "Porcelain")
    if i==4:face(x,z-.014,2.8003,.014,.0013,.0006,.001,"Frame")
text("RC   04    /   INTERCOM",-1.826,1.018,2.815,.009,.182)
o=V((-1.998,2.818,1.15))
face(o.x,1.174,2.814,.103,.233,.018,.011,"Cast")
for dz,r,m in [(.009,.041,"Rubber"),(.012,.036,"Zinc"),(.014,.032,"Black")]:
    c(o-Y*(dz-.004),o-Y*dz,r,m,64)
hoop(o-Y*.014,X,Z,.031,.0015,"Steel")
text("OPEN",o.x,1.087,2.806,.012,.063,"Porcelain")
text("DOOR",o.x,1.26,2.806,.010,.063)
face(o.x,1.231,2.807,.061,.014,.005,.005,"Black")
tx=(prior/"portal.py").read_text()
exec(tx[tx.index("for i in [-1, 1]:",tx.index("# Solid enclosure")):tx.index('letters("CALL')])
part("Nameplate",0)
p=V((-1.998,2.802,1.15))
spindle(p,-Y,[(-.004,.022),(0,.022),(.001,.0205)],"Steel",52)
for d in [-1,1]:
    for i in [-1,1]:
        beam(p-Y*.0014+Z*.009*i+X*d*.003,p-Y*.0014+X*d*.012,.002,.001,"Porcelain")
part("Release",.00029,tuple(p))
for key,m in [("Locked","Ochre"),("Passing","Mint")]:
    hoop(o-Y*.014,X,Z,.026,.0023,m)
    face(o.x,1.231,2.804,.052,.006,.002,.002,m)
    part(key,.00026,tuple(o))

# A metrology cassette bolted to the existing cradle. Radial lines
# are stationary. The white vernier mark belongs to the moving cap.
tx=(prior/"shop.py").read_text().split('part("SwingTray"')[0]
exec(tx[:tx.index("for y in [0.152")])
exec(tx[tx.index("for j in range(2):\n    wire"):].replace("3.086,","3.091,"))
plaque((3.071,.264,.841),X,Y,.319,.421,.018,.004,"Frame")
band((3.071,.264,.845),X,Y,.32,.423,.019,.005,.003,"Steel")
for x in (2.927,3.212):
    for y in (.073,.456):stud((x,y,.843),Z,.004)
for j,ch in enumerate(["REF","ZERO","TEST","HOLD"]):
    y=.151+j*.072
    p=V((2.937,y,.841))
    plaque((2.954,y,.846),X,Y,.071,.058,.009,.006,"Cast")
    annulus(p,[(.006,.016),(.006,.022),(.014,.022),(.016,.019),(.016,.016)],"Steel",48)
    hoop(p+.015*Z,X,Y,.016,.0016,"Rubber")
    c(p+Z*.005,p+Z*.012,.016,"Black")
    c((2.974,y,.849),(2.974,y,.851),.003,"Mint" if j in (0,2) else "Ink")
    top(ch,2.944,y-.024,.8493,.0056)
    if j!=2: spindle(p,Z,[(.010,.013),(.016,.013),(.018,.012)],"Teal" if j==0 else "Black")
for i,y in enumerate([.152,.263]):
    p=V((3.059,y,.841))
    spindle(p,Z,[(0,.048),(.007,.048),(.009,.043),(.011,.043),(.012,.036),(.050,.036),(.055,.044),(.06,.044)],"Cast")
    for a in range(18):
        d=tau*a/18
        c(p+pt(d,.036,.013),p+pt(d,.036,.05),.0016,"Steel",9)
    spindle(p,Z,[(.058,.046),(.063,.046),(.065,.049),(.068,.049),(.069,.047)],"Steel")
    for j in range(33):
        d=tau*(.083+.834*j/32)
        beam(p+pt(d,.040 if j%4==0 else .044,.0693),p+pt(d,.0475,.0693),.0014,.0006,"Spare")
    c(p+Z*.069,p+Z*.075,.019,"Rubber")
    if i: spindle(p,Z,[(.069,.033),(.076,.033),(.08,.028)],"Frame")
for j in range(3):
    x=3.157+j*.022
    for y in (.103,.294):
        c((x,y,.842),(x,y,.861),.0095,"Zinc",6)
    c((x,.103,.86),(x,.294,.86),.004,"BrushedMetal")
    c((x,.142+j*.023,.86),(x,.184+j*.023,.86),.008,"Red" if j==1 else "Rubber")
plaque((3.097,.39,.846),X,Y,.21,.091,.008,.007,"Steel")
top("DT 7    /    PRESSURE",3.097,.407,.85,.009)
for j in range(20):
    b((3.021+j*.008,.376,.851),(.005,.018,.002),"Teal" if j<12 else "Frame")
part("TestStand",.00043)
p=V((2.937,.295,.841))
spindle(p,Z,[(.007,.014),(.018,.014),(.021,.013),(.022,.012)],"Ochre",40)
hoop(p+Z*.0219,X,Y,.009,.0005,"Copper")
part("TestButton",.00021,tuple(p))
p=V((3.059,.152,.91))
spindle(p,Z,[(.001,.033),(.005,.036),(.016,.036),(.019,.034),(.020,.029)],"Frame",72)
for j in range(52):
    d=tau*j/52
    c(p+pt(d,.036,.005),p+pt(d+.024,.015+ .021,.016),.00135,"Steel",8)
hoop(p+Z*.0173,X,Y,.034,.0009,"Zinc")
c(p+Z*.02,p+Z*.021,.025,"Teal",56)
beam(p+X*.012+Z*.0212,p+X*.032+Z*.0212,.003,.0008,"Porcelain")
c(p+Z*.021,p+Z*.0213,.007,"Black",6)
part("IndexRing",.00024,tuple(p))
(root/"Parts.json").write_text(json.dumps(fab.modules,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/"Controls.blend"),compress=True)
