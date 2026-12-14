"""Service ratchet and indexed test flange. Axial sections in metres."""

from pathlib import Path

exec(
    (Path(__file__).resolve().parent.parent / "Contacts/fabricate.py")
    .read_text()
    .split("for script in [")[0]
)
# Paired oil returns bolted to the near chassis longitudinal. The lower
# diagonal bears against the old loom bracket. No connection to the console.
tray=V((3.14,-.24,.95))
park=V((3.01,-.245,.854))
for y in (-.40,-.205):
    beam((3.107,y,.791),(4.175,y,.791),.044,.081,"Frame")
    beam((3.283,y,.776),(3.904,y,.527),.036,.04,"Steel")
    b((3.921,y,.628),(.039,.097,.351),"Cast")
    for z in (.54,.69,.776):
        c((3.885,y,z),(3.917,y,z),.017,"Zinc",6)
    for x in (3.27,3.72):
        b((x,y,.792),(.061,.057,.097),"Steel")
p=V((3.179,-.305,.872))
plaque(p,X,Y,.186,.328,.022,.103,"Cast")
for z,w in ((.925,.02),(.938,.006),(.945,.010)):
    plaque((p.x,p.y,z),X,Y,.196,.335,.025,w,"Rubber" if w<.009 else "Steel")
for i,y in enumerate([-.412,-.312,-.202]):
    for x in (3.103,3.249):
        c((x,y,.949),(x,y,.957),.009,"Zinc",6)
        c((x,y,.957),(x,y,.9576),.004,"Black",6)
    # A swaged elbow, hose and ferrule, not a run of disconnected tubes.
    q=V((3.271,y,.88))
    spindle(q,X,[(0,.028),(.034,.028),(.034,.023),(.079,.023)],"BrushedMetal",6)
    spindle(q,X,[(.079,.019),(.085,.019),(.09,.025),(.132,.025)],"Zinc",24)
    for v in (.092,.102,.112,.125):
        hoop(q+X*v,Y,Z,.025,.0016,"Cast")
    end=V((3.47+.118*i,-.56,1.338))
    wire([q+.132*X,q+.218*X,q+X*(.205+.118*i)+.222*Z,end-Z*.12,end],.018,"Rubber",20)
    c(end-Z*.061,end+Z*.034,.023,"Zinc",12)
    c(end-Z*.075,end-Z*.062,.022,"Ochre" if i==1 else "Teal")
    a=V((3.085,y,.87))
    c(a,a-X*.016,.031,"Black",24)
    c(a-X*.016,a-X*.031,.023,"Zinc",6)
    c(a-X*.031,a-X*.033,.014,"Steel",24)
# Fluted protective cap for free-hand purchase
cap=V((3.145,-.382,.95))
spindle(cap,Z,[(0,.046),(.012,.046),(.019,.0305),(.061,.0305),(.067,.028)],"Cast")
for i in range(26):
    a=i*tau/26
    q=cap+.0305*(cos(a)*X+sin(a)*Y)
    c(q+Z*.022,q+Z*.058,.003,"Rubber",8)
c(cap+Z*.067,cap+Z*.069,.027,"BrushedMetal")
hoop(cap+.069*Z,X,Y,.021,.002,"Teal")
# Spring clip and saddle below the tool, clear of the working arc
for dy in (0,.066):
    q=park+Y*dy
    beam(q-Z*.031,(3.156,q.y,.797),.023,.024,"Steel")
    c(q-.036*Z,q,.014,"Cast")
    if dy:
        c(q,q+.032*Z,.009,"Zinc")
        b(q+.031*Z,(.032,.018,.006),"Rubber")
annulus(
    tray,
    [(0, 0.009), (0, 0.029), (0.002, 0.029), (0.003, 0.026), (0.003, 0.009)],
    "BrushedMetal",
)
for i in range(6):
    a = i * pi / 3
    o = tray + 0.024 * (X * cos(a) + Y * sin(a))
    c(o + 0.003 * Z, o + 0.004 * Z, 0.002, "Frame", 8)
# Oil witness, embossed pressure limits, replaceable inspection plate.
band((3.181,-.305,.9501),X,Y,.185,.319,.021,.002,.003,"Cast")
for y in (-.406,-.312,-.210):
    o=V((3.052,y,.870))
    hoop(o,Y,Z,.012,.0018,"Black")
    spindle(o,-X,[(0,.011),(.003,.01),(.003,.008),(.005,.008)],"BrushedMetal",28)
    c(o-.005*X,o-.0056*X,.005,"Cast",6)
    b((3.046,y,.87),(.001,.010,.002),"Ochre")
for j in range(6):
    b((3.085,-.305,.827+.005*j),(.006,.262,.002),"Steel")
for j,r in enumerate((.034,.038,.044)):hoop(cap+Z*.011,X,Y,r,.0011,"Zinc" if j==0 else "Steel")
for h,r in ((.064,.028),(.066,.026),(.069,.013)):hoop(cap+Z*h,X,Y,r,.00085,"Frame")
flat("RETURN",(cap.x,cap.y,1.020),.005,.032,"Black")
plaque((3.213,-.37,.951),X,Y,.043,.119,.006,.002,"Frame")
plaque((3.213,-.37,.952),X,Y,.037,.105,.004,.001,"Zinc")
flat("V-04",(3.213,-.339,.953),.007,.028,"Black")
flat("70 BAR",(3.213,-.352,.953),.006,.029,"Black")
for j in range(8):
    b((3.213,-.375-.004*j,.953),(.028 if j%3==0 else .019,.001,.00032),"Frame")
for j in range(4):
    q=tray+X*.038+Y*(.014-j*.012)
    c(q,q+Z*.0009,.0019,"Teal" if j else "Ochre")
part("ServiceRail", 0.00032)
p = tray + Z * 0.003
spindle(p, Z, [(0, 0.011), (0.002, 0.013), (0.012, 0.013), (0.014, 0.011)], "Steel", 6)
c(p + 0.014 * Z, p + 0.016 * Z, 0.007, "Zinc")
b(p + Z * 0.0162, (0.012, 0.002, 0.0004), "Ochre")
part("Adjuster", 0.00023, tuple(p))
# The socket cavity clears the cap and terminates above its witness mark
p = park
annulus(
    p,
    [
        (0, 0.0138),
        (0, 0.016),
        (0.001, 0.017),
        (0.019, 0.017),
        (0.024, 0.013),
        (0.031, 0.013),
        (0.031, 0.006),
        (0.019, 0.006),
        (0.019, 0.0138),
    ],
    "BrushedMetal",
    48,
)
annulus(
    p, [(0.001, 0.0136), (0.001, 0.015), (0.018, 0.015), (0.018, 0.0136)], "Zinc", 6
)
for h in (0.004, 0.006, 0.027, 0.0285):
    hoop(p + Z * h, X, Y, 0.0169 if h < 0.01 else 0.0129, 0.00042, "Steel")
c(p + 0.021 * Z, p + 0.055 * Z, 0.008, "Steel", 4)
b(p + Z * 0.015 - Y * 0.017, (0.002, 0.0006, 0.007), "Ochre")
part("Socket", 0.00015, tuple(p))
p = park
annulus(
    p,
    [
        (0.033, 0.008),
        (0.033, 0.018),
        (0.035, 0.021),
        (0.050, 0.021),
        (0.052, 0.019),
        (0.052, 0.008),
    ],
    "Zinc",
)
annulus(p, [(0.052, 0.008), (0.052, 0.017), (0.054, 0.017), (0.054, 0.008)], "Steel")
c(p + 0.054 * Z, p + 0.057 * Z, 0.0075, "Ochre", 32)
for i in range(8):
    a = i * tau / 8
    q = p + 0.013 * (X * cos(a) + Y * sin(a))
    c(q + Z * 0.054, q + Z * 0.055, 0.00135, "Frame", 6)
q = p + Z * 0.043
plaque(q - X * 0.030, X, Y, 0.047, 0.022, 0.006, 0.014, "Zinc")
b(q - X * 0.025 + Z * 0.009, (0.012, 0.014, 0.005), "Cast")
b(q - X * 0.026 + Z * 0.012 + Y * 0.004, (0.010, 0.015, 0.003), "Teal")
spindle(
    q,
    -X,
    [(0.043, 0.009), (0.069, 0.007), (0.091, 0.009), (0.105, 0.010)],
    "BrushedMetal",
)
spindle(
    q,
    -X,
    [
        (0.092, 0.011),
        (0.096, 0.013),
        (0.101, 0.012),
        (0.148, 0.0114),
        (0.181, 0.0107),
        (0.193, 0.0135),
        (0.198, 0.010),
    ],
    "Rubber",
)
for i in range(19):
    a = i * tau / 19
    n = Y * cos(a) + Z * sin(a)
    c(q - X * 0.103 + n * 0.011, q - X * 0.182 + n * 0.0106, 0.00075, "Frame", 8)
for h in (0.093, 0.098, 0.19, 0.193):
    c(
        q - X * h,
        q - X * (h + 0.0017),
        0.0136,
        "Ochre" if h in (0.098, 0.19) else "Zinc",
    )
c(q - X * 0.198, q - X * 0.200, 0.009, "Steel")
part("Ratchet", 0.00024, tuple(park))
(root / "Machine.json").write_text(json.dumps(fab.modules, indent=2))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(root / "Ratchet.blend"), compress=True)
