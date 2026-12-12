"""Form each turn-up on the same weighted surface as the exposed arm at the cuff edge."""
from bisect import bisect_right
from mathutils import kdtree
bm=bmesh.new();bm.from_mesh(body.data)
mw=body.matrix_world.copy();imw=mw.inverted()
twill=len(body.data.materials);body.data.materials.append(sew.MATERIALS['FlightTwill'])
knit=len(body.data.materials);body.data.materials.append(sew.MATERIALS['FlightKnit'])
tag=body.vertex_groups.new(name='Elbow turn-ups')
marker=bm.verts.layers.deform.verify()
profile=[(-.070,.006),(-.057,.007),(-.053,.010),(-.051,.014),(-.047,.016),(-.043,.014),(-.041,.011),(-.039,.010),(-.036,.012),(-.034,.016),(-.030,.017),(-.022,.015),(-.017,.013),(-.012,.011),(-.010,.010),(-.008,.012),(-.005,.014),(-.002,.013),(0.,.010),(.0018,.006),(.0028,.003),(.004,.000),(.016,.000)]
knots=[x for x,_ in profile]
for side,stop in [(1,.350),(-1,.355)]:
    def wave(p):
        ang=math.atan2(p.z-1.393,-p.y-.007)
        return .0032*sin(ang+side*.4)+.0015*sin(2*ang)+.0013*side
    def unroll(p,sgn):
        q=p.copy();q.x+=sgn*side*wave(p);return q
    # Flatten the cutting coordinates briefly to give the two rolled edges a slight natural slant.
    for v in bm.verts:
        p=mw@v.co
        if side*p.x>.21:v.co=imw@unroll(p,-1)
    es=[e for e in bm.edges if any(.247<(mw@v.co).x*side<.464 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm,edges=es,cuts=2,use_grid_fill=True)
    for dx,_ in profile:
        normal=V((side,0,0))
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.000001,
            plane_co=imw@V((side*(stop+dx),0,0)),plane_no=(mw.to_3x3().transposed()@normal).normalized())
    for f in bm.faces:
        distance=side*(mw@f.calc_center_median()).x-stop
        if -.13<distance<.004:
            f.material_index=knit if .0018<distance else twill
            f.smooth=True
    for v in bm.verts:
        p=mw@v.co
        if side*p.x<.21:continue
        dx=side*p.x-stop
        q=unroll(p,1)
        if dx<=knots[-1]:
            i=min(len(knots)-2,max(0,bisect_right(knots,dx)-1))
            t=min(1.,max(0.,(dx-knots[i])/(knots[i+1]-knots[i])))
            ease=profile[i][1]*(1-t)+profile[i+1][1]*t
            radial=V((0,q.y+.007,q.z-1.393)).normalized()
            q+=ease*radial
            if knots[0]-.00002<=dx<=.00402:v[marker][tag.index]=1.
        v.co=imw@q
bm.normal_update();bm.to_mesh(body.data);bm.free()
