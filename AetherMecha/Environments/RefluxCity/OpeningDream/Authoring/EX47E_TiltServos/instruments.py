"""Rear service marking and a paired, pilot-facing overhead instrument console."""
cab=bpy.data.objects['Carriage']
for name in ['Switches','Gauges']:
    key='OH_'+name
    m=bpy.data.materials.new(key);m.use_nodes=True;nt=m.node_tree;sh=nt.nodes.get('Principled BSDF')
    im=bpy.data.images.load(str(out/('T_EX47E_'+key+'.png')));im.pack()
    tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im
    nt.links.new(tx.outputs['Color'],sh.inputs['Base Color']);nt.links.new(tx.outputs['Color'],sh.inputs['Emission Color'])
    sh.inputs['Emission Strength'].default_value=.58;sh.inputs['Roughness'].default_value=.49
for name,col in [('OH_AmberLens',(1.,.33,.024)),('OH_GreenLens',(.13,.71,.27))]:
    m=bpy.data.materials.new(name);m.use_nodes=True;sh=m.node_tree.nodes.get('Principled BSDF')
    sh.inputs['Base Color'].default_value=(*col,1);sh.inputs['Emission Color'].default_value=(*col,1)
    sh.inputs['Emission Strength'].default_value=1.5;sh.inputs['Roughness'].default_value=.25;m.diffuse_color=(*col,1)
# The old rear heat-cassette label had both UV axes oriented as if viewed upside down.
face,=[p for p in cab.data.polygons if cab.data.materials[p.material_index].name=='Warning']
for vi in face.vertices:
    v=cab.data.vertices[vi];v.co.x*=-2.55;v.co.z=.720-2.55*(v.co.z-.720);v.co.y=-.912
cab.data.update()
g=Batch()
rear=[(-.141,.622),(-.129,.605),(.129,.605),(.141,.618),(.141,.824),(.127,.835),(-.126,.835),(-.141,.821)]
panel([(x,.909,z) for x,z in rear],(0,1,0),.007,'Graphite')
for x in (-.133,.133):
    for z in (.626,.814):bolt((x,.909,z),(0,1,0),.0046)
add_batch(cab)
# Two banks straddle the helmet crown. Their working faces incline toward the seated operator.
# Positions are in the stationary carriage basis used by the windshield, seat and pilot.
g=Batch()
for s,bank in [(-1,'Switches'),(1,'Gauges')]:
    origin=V((s*.239,-.346,1.478))
    n=V((-s*.45,.38,-.81)).normalized()
    uaxis=V((1.,0,-s*.45/.81)).normalized();vaxis=n.cross(uaxis).normalized()
    W,H=.228,.1064
    def q(x,y,h=0):
        return origin+uaxis*x+vaxis*y+n*h
    def px(x,y,h=0):
        return q((.5-x/1200.)*W,(.5-y/560.)*H,h)
    def slab(w,h,d,off,mat):
        corners=[(-.5,-.40),(-.46,-.5),(.46,-.5),(.5,-.40),(.5,.40),(.46,.5),(-.46,.5),(-.5,.40)]
        panel([q(x*w,y*h,off) for x,y in corners],n,d,mat)
    # Four roof pickup lugs support each removable, vibration-isolated bank.
    for i in [-1,1]:
        for j in [-1,1]:
            start=q(i*.088,j*.040,-.012)
            hit=cab.ray_cast(V((start.x,-start.y,start.z+.0002)),V((0,0,1)),distance=.28)
            assert hit[0],(s,start)
            end=V((hit[1].x,-hit[1].y,hit[1].z+.003))
            tube(start,end,.009,'Steel',16)
    slab(.241,.119,.014,-.001,'Steel');slab(.234,.112,.004,.001,'Rubber')
    g.face([q(-W/2,-H/2,.002),q(W/2,-H/2,.002),q(W/2,H/2,.002),q(-W/2,H/2,.002)],'OH_'+bank,[(1,0),(0,0),(0,1),(1,1)])
    for x in (-.112,.112):
        for y in (-.050,.050):bolt(q(x,y,.003),n,.0025)
    if bank=='Switches':
        for j,x in enumerate([256,600,944]):
            p=px(x,350,.0025)
            tube(p,p+n*.0024,.009,'Graphite',24);tube(p+n*.0024,p+n*.005,.0068,'Chrome',6)
            tip=p+n*.019+vaxis*(.0065 if j!=1 else -.0065)
            tube(p+n*.0049,tip,.0022,'Chrome',16,.0034)
            tube(tip-n*.0008,tip+n*.0046,.0038,'Graphite' if j!=2 else 'Stripe',16,.0031)
            base=px(x,245,.0026);tube(base,base+n*.004,.0056,'Graphite',24)
            tube(base+n*.004,base+n*.0058,.004,'OH_AmberLens' if j==1 else 'OH_GreenLens',20,.0033)
            if j==2:
                for dx in [-.0105,.0105]:
                    rail([p+uaxis*dx-vaxis*.012,p+uaxis*dx-vaxis*.010+n*.014,p+uaxis*dx+vaxis*.010+n*.014,p+uaxis*dx+vaxis*.012],.0016,'Steel')
    else:
        for x,angle in [(348,221),(852,316)]:
            p=px(x,300,.0026)
            # Two shallow knurled rings frame the scale without covering its zero or limit marks.
            for rad,thick,offset,mat in [(.0291,.0025,.002,'Graphite'),(.0270,.00155,.003,'Steel')]:
                pts=[p+uaxis*(rad*cos(a*tau/60))+vaxis*(rad*sin(a*tau/60))+n*offset for a in range(61)]
                sweep(pts,thick,mat,8)
            a=math.radians(angle);direction=-uaxis*cos(a)-vaxis*sin(a);across=n.cross(direction)
            point=p+direction*.021+n*.003
            needle=[p-direction*.005-across*.0014+n*.003,p-direction*.005+across*.0014+n*.003,point]
            panel(needle,n,.0008,'OH_AmberLens')
            tube(p+n*.0027,p+n*.0053,.0035,'Graphite',24)
add_batch(cab,'Overhead console')
export(cab,'Carriage')
