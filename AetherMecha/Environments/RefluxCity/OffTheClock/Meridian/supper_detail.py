"""Keep the carton hinge, sector cuts and plate datum. Four irregular peel lobes and a torn eighth."""

from pathlib import Path

common = Path(__file__).resolve().parents[1] / "Contacts"
exec((common / "fabricate.py").read_text().split("for script in [")[0])
pastry = (common / "supper.py").read_text()
utility = pastry[pastry.index("def disk") : pastry.index("# The four bare")]
utility = (
    utility.replace(
        "0.012 * cos(q)", "(.0116+.0011*sin(t*44)+.00072*sin(t*103))*cos(q)"
    )
    .replace("tau / 14 for i in range(14)", "tau / 22 for i in range(22)")
    .replace("range(33)", "range(49)")
    .replace("0.758 * j / 32", "0.758 * j / 48")
)
utility = utility.replace(
    "pt(a - 0.367, radius, h), *arc(h, r), pt(a + 0.367, radius, h)",
    "*arc(h,r),*[pt(a+.367-.734*j/20,radius+(.009*sin(j*pi/20)+.0011*sin(j*3) if radius>.01 else 0),h) for j in range(21)]",
)
utility = utility.replace("0.0145, 0.0147, 0.0029", "0.0155, 0.0147, 0.0032")
exec(utility)


def bubbles(a, lo=0.016):
    # Caramelised blisters, tiny pools of oil, uneven exposed sauce.
    for j in range(62):
        r = rng.uniform(lo, 0.122)
        theta = a + rng.uniform(-0.31, 0.31)
        d = rng.uniform(0.0009, min(0.006, r * 0.095))
        p = pt(theta, r, 0.01785)
        disk(
            p,
            d,
            d * rng.uniform(0.64, 1.13),
            rng.uniform(0.0006, 0.0019),
            rng.choice(["Melt", "AmberOil", "Melt", "Butter", "Mozza", "Butter"]),
            0.18,
        )
        if j % 5 == 0:
            disk(
                p + Z * 0.00118,
                d * 0.62,
                d * 0.48,
                0.001,
                "Char" if j % 30 == 0 else "Toast",
                0.12,
            )
    for j in range(49):
        theta = a + rng.uniform(-0.36, 0.36)
        r = rng.uniform(0.127, 0.142)
        h = 0.015 + (
            0.01 + 0.0016 * cos(24 * theta) + 0.0009 * sin(44 * theta)
        ) * math.sqrt(
            max(0, 1 - ((r - 0.135 - 0.0018 * sin(34 * theta)) / 0.0118) ** 2)
        )
        d = rng.uniform(0.00085, 0.0039)
        disk(
            pt(theta, r, h - 0.00046),
            d,
            d * 0.79,
            d * 0.52,
            rng.choice(["Dough", "Toast", "Char", "Crumb", "Toast"]),
            0.25,
        )


def toasted_edge(theta):
    for k in range(17):
        t=theta-.34+k*.041
        q=pt(t,.143+.0014*sin(13*t),.020+.002*sin(37*t))
        disk(q,.0028+.0006*cos(k),.002,.0014,"Toast" if k%4 else "Crumb",.14)
        if k%3==1:wire([pt(t,.125,.0179),pt(t-.017,.13,.0205),pt(t+.012,.134,.0219)],.0012,"Melt",7)
for j in range(8):
    if j == 5:
        continue
    a = (j + 0.5) * pi / 4
    wedge(a)
    bubbles(a)
    toasted_edge(a)
    if 2 <= j <= 4:
        toppings(a, 0.0185)
part("Stonebaked", 0)
a = 5.5 * pi / 4
state = rng.getstate()
for bite in [False, True]:
    rng.setstate(state)
    first = len(fab.verts)
    wedge(a, 0.041 if bite else 0.004)
    bubbles(a, 0.055)
    toasted_edge(a)
    toppings(a, 0.0185)
    # Identical blister and toasted cheese placement on either side of contact.
    # Keep the cut edge legible from above, including a little pulled mozzarella.
    for s in (-1,1):
        for j in range(9):
            v=.058+j*.0078
            a1=pt(a+s*.36,v,.0168)
            a2=pt(a+s*.361,v+.0078,.0172)
            wire([a1,(a1+a2)*.503-Z*(.0015+.00075*cos(5*j+s)),a2],.0012,"Butter" if j%3 else "Melt")
    if bite:
        for j in range(5):
            q = a - .23 + j*.115
            tip=pt(q,.047+.002*cos(j),.016)
            wire([tip,tip+pt(q,-.003,.00025),tip+pt(q,-.005-.002*cos(j),-.004-.0025*sin(4*j))],.00115,"Mozza")
        for j in range(22):
            ang = j * pi / 21
            disk(
                pt(a + 0.34 * cos(ang), 0.041 + 0.009 * sin(ang), 0.010),
                0.0016,
                0.0017,
                0.0025,
                "Crumb",
            )
    # Let the unsupported end bow beneath the supported crust. Small raised
    # edges where he pinches the base help the tip stay together.
    def sag(x,y,z):
        u=max(0,1-math.hypot(x,y)/.124)
        return x,y,z-.00355*u*u+.0022*((x*sin(a)-y*cos(a))/.05)**2 + .00044*sin(133*x+47*y)
    remap(first,sag)
    part("Bitten" if bite else "Eighth", 0)
for side in (-1,1):
    for sector in range(2):
        def point(u,v):
            # Shared crooked tear seam. Keep the four edges registered until released.
            q=(sector+u)*.5
            a=side*(.009+1.50*q+.045*sin(15*v+.2*side)+.02*sin(27*v)+.011*sin(42*v))
            edge=.113+.007*cos(30*q)+.005*sin(47*q)+.0025*sin(127*q)+.0043*sin(17*q+side)
            inside=.004+.009*sin(8*q+.415*side)**2
            z=.0206+.0011*sin(34*q+15*v)+.0013*cos(31*v-6*q)+.00042*sin(127*q)
            depth=.0046+.0011*cos(29*q+6*v)+.0023*(sin(22*q-15*v)**4)*v**2
            return pt(a,inside+(edge-inside)*v,z),depth
        rows=[]
        for j in range(59):
            pair=[point(j/58,k/40) for k in range(41)]
            rows.append([q for q,h in pair]+[q-Z*h for q,h in reversed(pair)])
        fab.loft(rows,"Melt",True)
        for j in range(85):
            u,v=rng.uniform(.04,.96),rng.uniform(.21,.98)
            p,th=point(u,v)
            d=rng.uniform(.001,.005)
            disk(p-Z*.0007,d,d*.81,.0018,rng.choice(["Butter","AmberOil","Mozza","Toast"]),.17)
            p-=Z*(th+.00093)
            disk(p,d,d*.85,.0021,rng.choice(["Melt","Butter","Mozza","AmberOil","Toast","Butter"]),.15)
            if j%4==0:
                disk(p-Z*.00038,d*.53,d*.44,.00091,"Char" if j%28==0 else "Toast")
        for j in range(9):
            u=.05+j*.107
            a,d=point(u,.91)
            b,_=point(u+.055,.95)
            c=(a+b)*(.555+.037*cos(4*j+side+sector)) - Z*(.0017+.002*sin(2*j+sector))
            wire([a-Z*.002,(a+c)*.5-Z*.002,c,(c+b)*.5+Z*.0006,b-Z*.001],rng.uniform(.00062,.0016),rng.choice(["Mozza","Butter","Melt"]))
        toppings(side*(sector+.5)*pi/4,.021)
        # The lid-facing underside is in view from the couch. Vary bite, density and oil.
        for j,(q,radius) in enumerate([(.22,.75),(.71,.87),(.52,.43)]):
            p,h=point(q+rng.uniform(-.067,.067),radius+rng.uniform(-.05,.05))
            p.z=.01198+.00058*sin(side+j*7+sector)
            r=rng.uniform(.010,.0145)
            disk(p,r*.98,r,.0062,"Salami",.086)
            for k in range(20):
                d=rng.uniform(.00052,.00153)
                disk(p+pt(k,r*rng.uniform(.08,.9),-.0008),d,d*.86,.00152,rng.choice(["RedFat","RedFat","Toast","Char","AmberOil"]))
        part((("Frill","Spill"),("Stretch","Fold"))[int(side>0)][sector].replace("Spill","Peel"),0)
(root/"Bake.json").write_text(json.dumps(fab.modules,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/"Traveller.blend"),compress=True)
