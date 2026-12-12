"""Framed front windshield, glazed side doors and pressed roof of the enclosed pump cab."""
def fabricate(model):
    import bpy
    box,rod,mat,pt=[model[k] for k in ('box','rod','mat','pt')]
    def panel(name,points,finish,thickness=.7,edge=.32):
        mesh=bpy.data.meshes.new(name);mesh.from_pydata([pt(p) for p in points],[],[list(range(len(points)))])
        mesh.update();obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);mat(obj,finish)
        s=obj.modifiers.new('Sheet thickness','SOLIDIFY');s.thickness=thickness*.01
        b=obj.modifiers.new('Soft rolled edge','BEVEL');b.width=edge*.01;b.segments=3
    def seam(a,b,width=1.8):rod(a,b,width,'Seal',n=12)
    def rail(a,b,width=2.55):rod(a,b,width,'Iron',n=16)
    for sign in (-1,1):
        def s(x,y,z):return (sign*x,y,z)
        sill=[s(50,-40,28),s(53,18,26),s(49,58,30),s(46,67,65),s(51,17,80),s(49,-39,89)]
        panel('Stamped door inner',sill,'Coal',2)
        panel('Door skin',[s(51,-38,38),s(54,15,32),s(50,55,39),s(48,58,61),s(53,12,73),s(51,-35,80)],'Oxide',1.4)
        panel('Recessed service cover',[s(52,-30,43),s(54,6,40),s(54,14,65),s(52,-30,72)],'Iron')
        for y in [-26,-17,-8]:rod(s(52.8,y,51),s(53.2,y+4,63),1.05,'Seal',n=12)
        for a,b in zip(sill,sill[1:]+sill[:1]):rail(a,b,1.6)
        aft=s(49,-39,89);post=s(42,-31,147);header=s(39,31,144);nose=s(46,67,65)
        pts=[aft,post,header,nose,s(51,17,80)]
        panel('Laminated side glass',pts,'Canopy',.62)
        for a,b in zip(pts,pts[1:]+pts[:1]):seam(a,b,2.45);rail(a,b,1.65)
        rail(s(50,-6,82),s(41,-9,147),1.45)
        panel('Rolled rear quarter',[aft,post,s(30,-52,136),s(36,-56,82)],'Iron',1.8)
        rail(s(36,-56,46),s(30,-52,136),2.8)
        for z in (59,73):rod(s(52,-27,z),s(52,-21,z+1),2,'Alloy',n=14)
        box(s(53,2,69),(2.5,12,2.1),'Seal',.65)
        rod(s(49,30,72),s(47,48,68),.62,'Amber',n=12)
        rod(s(15,29,141),s(32,29,141),.47,'Amber',n=12)
        for y,z in ((-37,86),(16,76),(50,61),(-27,136)):
            rod(s(47,y,z),s(50,y,z),1.5,'Alloy',n=6)
    wind=[(-46,67,65),(46,67,65),(39,31,144),(-39,31,144)]
    panel('Front windshield',wind,'Canopy',.68)
    for a,b in zip(wind,wind[1:]+wind[:1]):seam(a,b,2.35);rail(a,b,1.65)
    panel('Scuttle shell',[(-46,67,65),(46,67,65),(41,72,42),(33,66,27),(-33,66,27),(-41,72,42)],'Iron',1.8)
    panel('Sill strike plate',[(-29,71.3,47),(29,71.3,47),(33,68.4,59),(-33,68.4,59)],'Coal',.8)
    panel('Rear bulkhead',[(-36,-56,45),(36,-56,45),(36,-56,83),(30,-52,136),(-30,-52,136),(-36,-56,83)],'Coal',2.)
    # Carry the rear skin into both side sills and overlap the cast base below
    # the floor. The center plate alone leaves two large openings by the seat.
    for side in (-1,1):
        def aft(x,y,z):return (side*x,y,z)
        corner=[aft(49,-39,89),aft(36,-56,82),aft(36,-56,43),aft(50,-40,26)]
        panel('Folded rear corner',corner,'Iron',1.65)
        lower=[aft(50,-40,27),aft(36,-56,45),aft(35,-56,16),aft(45,-40,13)]
        panel('Quarter panel return',lower,'Iron',1.6)
        panel('Rear sill flange',[aft(50,-40,29),aft(53,18,27),aft(49,58,31),aft(42,55,16),aft(49,10,15),aft(45,-40,13)],'Coal',1.5)
        rail(aft(36,-56,16),aft(36,-56,82),1.35)
    panel('Rear undertray',[(-36,-56,48),(36,-56,48),(35,-56,16),(31,-48,7),(-31,-48,7),(-35,-56,16)],'Iron',2.)
    panel('Floor to transom',[(-35,-56,16),(35,-56,16),(43,-38,13),(-43,-38,13)],'Coal',1.8)
    # The formed hatch stands proud of the bulkhead. Its broken highlights give
    # a rearward camera a readable metal surface between the two quarter panels.
    hatch=[(-26,-54.4,129),(26,-54.4,129),(31,-57.6,87),(30,-58.1,53),(25,-58.1,47),(-25,-58.1,47),(-30,-58.1,53),(-31,-57.6,87)]
    hatch=[(x,y-2.5,z) for x,y,z in hatch]
    panel('Rear maintenance hatch',hatch,'Iron',1.7,.6)
    for a,b in zip(hatch,hatch[1:]+hatch[:1]):seam(a,b,1.0)
    for x in (-20,20):
        box((x,-60.1,78),(4,3,23),'Alloy',.7)
        box((x,-61.7,77),(1.6,1,8),'Seal',.35)
    for x in (-12,0,12):
        box((x,-59.3,107),(10.8,2.2,1.3),'Oxide',.36)
    roof=[(-30,-52,136),(-42,-31,147),(-39,31,144),(-31,38,144),(31,38,144),(39,31,144),(42,-31,147),(30,-52,136)]
    panel('Cab roof with forward drip edge',roof,'Iron',2.3,.55)
    for a,b in zip(roof,roof[1:]+roof[:1]):rail(a,b,1.6)
    for x in (-27,-16,16,27):rod((x,-34,146),(x,21,145),1.,'Coal',n=12)

