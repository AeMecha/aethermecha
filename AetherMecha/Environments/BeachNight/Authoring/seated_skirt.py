"""Fit the existing linen panel and its rolled hem over the seated thighs."""
from math import pi, sin, cos
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from neoma_seat import pose_legs,sand

def fit_skirt(arm,body):
    update=bpy.context.view_layer.update
    vertical=.085-arm.data.bones['J_Bip_C_Hips'].head_local.z
    previous={b.name:b.matrix_basis.copy() for b in arm.pose.bones}
    arm.data.pose_position='POSE'
    for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
    update()
    pose_legs(arm,bpy.context.scene,vertical,update)
    tree_parts=[]
    for ob in (body,bpy.data.objects['Inner lining | short drawers']):
        evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        vs=[ob.matrix_world@v.co for v in evaluated.data.vertices]
        # Exclude the arms and upper back from the lap's collision surface.
        original=[(ob.matrix_world@v.co).z for v in ob.data.vertices]
        assert len(original)==len(vs)
        faces=[tuple(f.vertices) for f in evaluated.data.polygons if max(original[i] for i in f.vertices)<.96]
        tree_parts.append(BVHTree.FromPolygons(vs,faces))
    for b in arm.pose.bones:b.matrix_basis=previous[b.name]
    arm.data.pose_position='REST'
    update()
    def skin(x,y):
        h=sand(x,y)-vertical
        for tree in tree_parts:
            # The lateral envelope lets the cloth bridge the gap between both thighs and
            # descend along their outer contours without imprinting every skin feature.
            for shift in (-.09,-.06,-.04,-.022,0,.022,.04,.06,.09):
                hit=tree.ray_cast(Vector((x+shift,y,1.085)),Vector((0,0,-1)),.48)[0]
                if hit is not None:h=max(h,hit.z+.004-abs(shift)*.53)
        return h
    def smooth(v):
        v=max(0.,min(1.,v))
        return v*v*(3.-2.*v)
    panel=bpy.data.objects['Gathered skirt | linen']
    hem=bpy.data.objects['Rolled skirt hem']
    assert len(panel.data.vertices)==161*33 and len(hem.data.vertices)==180*7
    original=[panel.matrix_world@v.co for v in panel.data.vertices]
    def place(p,a,v):
        w=smooth((v-.145)/.64)
        front=max(0.,cos(a))
        ry=.156
        x=(.25+.005*cos(17*a+.41*v))*sin(a)
        y=-.021-(ry+.006*cos(19*a-.31*v))*cos(a)
        y-=.264*front**.76
        # Continue the flare all the way to the hem. Early gathering follows the bodice.
        walk=max(0.,(v-.145)/.855)**1.08
        x=p.x*(1.-walk)+x*walk
        y=p.y*(1.-walk)+y*walk
        low=skin(x,y)
        folds=.0015+.0028*(1+cos(17*a+.65*v))+.0019*sin(9*a-.87*v)**2
        # The cloth falls under gravity until it meets the lap or the sand.
        clearance=low+folds
        z=max(p.z,clearance)+max(.0,.015-abs(p.z-clearance))**2/.06+.004*w*(1.-v)
        return Vector((x,y,z))
    pins=[(panel.vertex_groups.get('J_Bip_C_Hips') or panel.vertex_groups.new(name='J_Bip_C_Hips')),
          (hem.vertex_groups.get('J_Bip_C_Hips') or hem.vertex_groups.new(name='J_Bip_C_Hips'))]
    def pin(ob,vert,group):
        for g in list(vert.groups):ob.vertex_groups[g.group].remove([vert.index])
        group.add([vert.index],1.,'REPLACE')
    inv=panel.matrix_world.inverted()
    rings=[]
    for j in range(33):
        row=[]
        for i in range(161):
            v=panel.data.vertices[j*161+i];p=original[v.index]
            q=place(p,(i/160-.5)*2*pi,j/32) if j>=5 else p
            if j>=8:pin(panel,v,pins[0])
            v.co=inv@q;row.append(q)
        rings.append(row)
    def across(row,u):
        ix=(u%1)*160
        i=int(ix)
        return row[i].lerp(row[i+1],ix-i)
    inv=hem.matrix_world.inverted()
    for j in range(180):
        u=j/180
        mid=across(rings[-1],u)
        tangent=(across(rings[-1],u+.002)-across(rings[-1],u-.002)).normalized()
        normal=tangent.cross(mid-across(rings[-2],u)).normalized()
        side=tangent.cross(normal).normalized()
        for k in range(7):
            angle=2*pi*k/7
            v=hem.data.vertices[j*7+k]
            v.co=inv@(mid+.00185*(normal*cos(angle)+side*sin(angle)))
            pin(hem,v,pins[1])
    panel.data.update();hem.data.update()
