"""Set sleeves into Al's jacket with a continuous shoulder surface on the seated rig."""
import math
import bpy
import bmesh
import numpy as np

def smooth(a,b,x):
    f=min(1.,max(0.,(x-a)/(b-a)))
    return f*f*(3.-2.*f)

def skin(obj):
    for v in obj.data.vertices:
        x,y,z=obj.matrix_world@v.co
        if z<1.276 or abs(x)>.34:
            continue
        side='J_Bip_'+('L_' if x>0 else 'R_')
        chest=smooth(1.27,1.385,z)
        shoulder=smooth(.092,.205,abs(x))
        upper=smooth(.14,.266,abs(x))
        # The sleeve turns with the upper arm. The lower side panel stays on the ribs.
        follow=shoulder*smooth(1.275,1.393,z+.45*max(0,abs(x)-.18))
        if abs(x)>.234:
            follow+= (1-follow)*smooth(.234,.28,abs(x))
        weights={'J_Bip_C_Chest':(1-chest)*(1-follow),'J_Bip_C_UpperChest':chest*(1-follow),
                 side+'Shoulder':follow*(1-upper),side+'UpperArm':follow*upper}
        for g in list(v.groups):obj.vertex_groups[g.group].remove([v.index])
        for name,weight in weights.items():
            if weight>1e-6:
                vg=obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
                vg.add([v.index],weight,'REPLACE')

def fit_inner_collar(body):
    # Cut the exposed undersuit on the moving neck itself so the nape remains
    # covered even when Al's head turns independently of the outer collar.
    from mathutils import Vector
    mesh=body.data
    slot=len(mesh.materials)
    mesh.materials.append(bpy.data.materials['Al_ShellWelt'])
    bm=bmesh.new();bm.from_mesh(mesh)
    world=body.matrix_world
    normal=Vector((0.,-.65,1.))
    point=Vector((0.,0.,1.540))
    faces=[f for f in bm.faces if mesh.materials[f.material_index].name in ('Al_Skin','Al_Stubble')
           and all(abs((world@v.co).x)<.17 and 1.25<(world@v.co).z<1.60 for v in f.verts)]
    geo=set(faces)
    for f in faces:geo.update(f.edges);geo.update(f.verts)
    bmesh.ops.bisect_plane(bm,geom=list(geo),dist=1e-7,plane_co=world.inverted()@point,
                          plane_no=(world.to_3x3().transposed()@normal).normalized())
    uv=bm.loops.layers.uv.active
    for f in bm.faces:
        p=world@f.calc_center_median()
        if mesh.materials[f.material_index].name not in ('Al_Skin','Al_Stubble') or abs(p.x)>.18 or p.z<1.30:continue
        if (p-point).dot(normal)<=1.e-6:
            f.material_index=slot
            for loop in f.loops:
                x,y,z=world@loop.vert.co
                loop[uv].uv=(math.atan2(x,-y)/(2*math.pi)*2.4,z*8)
    bm.to_mesh(mesh);bm.free()

def tailor(arm):
    fit_inner_collar(bpy.data.objects['Body'])
    obs=bpy.data.objects
    torso=obs['Shell / zipped staff jacket']
    sleeves=[obs['Shell sleeve'],obs['Shell sleeve.001']]
    original=[torso,*sleeves]
    # Coordinates in this asset already include the portrait's torso fit.
    coords=[];faces=[];maps=[];material=[];offsets={}
    def record(ids,uv,mat=0):
        faces.append(ids);maps.append(uv);material.append(mat)
    def copy(obj,keep):
        offset=len(coords);offsets[obj.name]=offset;coords.extend([list(obj.matrix_world@v.co) for v in obj.data.vertices])
        uv=obj.data.uv_layers.active
        for p in obj.data.polygons:
            if keep(p):
                record([v+offset for v in p.vertices],[tuple(uv.data[i].uv) for i in p.loop_indices],
                       int(obj!=torso and min(p.vertices)//56>=12))
        return offset
    # Cut a single armhole in each side, bounded by the armpit, shoulder and two yoke seams.
    bounds=[(11,30),(60,79)]
    def shell_face(p):
        row,col=divmod(min(p.vertices),91)
        return not (8<=row<12 and any(lo<=col<hi for lo,hi in bounds))
    copy(torso,shell_face)
    for side,ob in [(-1,sleeves[0]),(1,sleeves[1])]:
        off=copy(ob,lambda p:min(p.vertices)//56>=5)
        lo,hi=bounds[0 if side==1 else 1]
        border=([8*91+i for i in range(lo,hi+1)]+[j*91+hi for j in range(9,13)]
                +[12*91+i for i in range(hi-1,lo-1,-1)]+[j*91+lo for j in range(11,8,-1)])
        cuff=[off+5*56+i for i in range(56)]
        def angle(i):
            _,y,z=coords[i]
            return math.atan2((z-1.383)/.069,(y+.019)/.10)%(2*math.pi)
        # Polar order on both loops keeps the seam from twisting when the arms bend.
        border.sort(key=angle);cuff.sort(key=angle)
        an=[angle(i) for i in border]+[angle(border[0])+2*math.pi]
        cn=[angle(i) for i in cuff]+[angle(cuff[0])+2*math.pi]
        middle=[]
        for i,j in enumerate(cuff):
            theta=cn[i]
            if theta<an[0]:theta+=2*math.pi
            k=min(len(border)-1,np.searchsorted(an,theta,side='right')-1)
            t=(theta-an[k])/(an[k+1]-an[k])
            p=np.array(coords[border[k]])*(1-t)+np.array(coords[border[(k+1)%len(border)]])*t
            q=np.array(coords[j]);m=(p+q)*.5
            m[2]+=.006*max(0.,math.sin(theta));m[1]+=.003*math.cos(theta)
            middle.append(len(coords));coords.append(m.tolist())
        def join(loop,other):
            i=j=0
            while i<len(loop) or j<len(other):
                x=loop[i%len(loop)];y=other[j%len(other)]
                if j==len(other) or (i<len(loop) and angle(loop[(i+1)%len(loop)])+(2*math.pi if i+1==len(loop) else 0)<angle(other[(j+1)%len(other)])+(2*math.pi if j+1==len(other) else 0)):
                    i+=1;tri=[x,y,loop[i%len(loop)]]
                else:
                    j+=1;tri=[x,y,other[j%len(other)]]
                pts=np.array([coords[k] for k in tri]);cent=pts.mean(0)
                norm=np.cross(pts[1]-pts[0],pts[2]-pts[0])
                outward=np.array([.22*side,(cent[1]+.019)/.10,(cent[2]-1.383)/.070])
                if norm@outward<0:tri.reverse()
                record(tri,[(coords[k][0]*7,angle(k)/math.pi) for k in tri])
        join(border,middle);join(middle,cuff)
    # Fit the visible gray shirt as a sewn insert. It shares the zipper edges
    # with the shell, so its hidden shoulders cannot break through on a gesture.
    panel_weights=[]
    inside_rows=[]
    for row in range(15):
        left=row*91+90;right=row*91
        p=np.array(coords[left]);q=np.array(coords[right]);r=[left]
        width=q[0]-p[0]
        for t in (.15,.32,.46,.484,.50,.516,.54,.68,.85):
            v=p*(1-t)+q*t
            v[1]-=(.002+.048*width)*4*t*(1-t)
            if abs(t-.5)<.018:v[1]-=.0015
            idx=len(coords);coords.append(v.tolist());r.append(idx)
            panel_weights.append((idx,left))
        r.append(right);inside_rows.append(r)
    for row,(a,b) in enumerate(zip(inside_rows,inside_rows[1:])):
        for j in range(len(a)-1):
            record([a[j],a[j+1],b[j+1],b[j]],[(j/8,row/6),((j+1)/8,row/6),((j+1)/8,(row+1)/6),(j/8,(row+1)/6)],3 if j in (4,5) else 2)
    # Continue the neck opening directly into a self-lined stand collar. Its
    # hem shares all 91 vertices with the jacket; there is a single open edge.
    base=[14*91+i for i in range(91)]
    previous=base
    for course in range(1,7):
        loop=[]
        for j,idx in enumerate(base):
            x,y,z=coords[idx]
            # Gentle taper at both front ends leaves clearance under the jaw.
            angle=.50+(2*math.pi-1.)*j/90
            front=max(0.,math.cos(angle));height=.066-.044*front**2
            rise=(.22,.77,1.,.98,.68,.16)[course-1]
            scale=(1.018,1.045,1.053,1.015,1.001,.982)[course-1]
            loop.append(len(coords));coords.append([x*scale,-.009+(y+.009)*scale,z+rise*height])
        for j in range(90):
            record([previous[j],previous[j+1],loop[j+1],loop[j]],[(j/38,0),((j+1)/38,0),((j+1)/38,.2),(j/38,.2)],int(course>=4))
        previous=loop
    # Fold the inner facing beneath the stretch liner. This is a continuous
    # neckline annulus: the lit desk cannot show through behind the nape.
    neckline=previous
    for factor,level in ((.88,1.478),(.66,1.484),(.40,1.489),(.23,1.491)):
        ring=[]
        for idx in base:
            x,y,z=coords[idx];ring.append(len(coords))
            coords.append([x*factor,-.001+(y+.001)*factor,level+.12*(z-1.47)])
        for j in range(90):
            record([neckline[j],neckline[j+1],ring[j+1],ring[j]],[(j/29,0),((j+1)/29,0),((j+1)/29,.23),(j/29,.23)],1)
        neckline=ring
    mesh=bpy.data.meshes.new('Set-in sleeves');mesh.from_pydata(coords,[],faces);mesh.materials.append(bpy.data.materials['Al_ClubShell']);mesh.materials.append(bpy.data.materials['Al_ShellWelt']);mesh.materials.append(bpy.data.materials['Al_Coverall']);mesh.materials.append(bpy.data.materials['Al_CoverallTrim'])
    uv=mesh.uv_layers.new(name='Surface')
    for p,m,t in zip(mesh.polygons,material,maps):
        p.material_index=m;p.use_smooth=True
        for i,q in zip(p.loop_indices,t):uv.data[i].uv=q
    out=bpy.data.objects.new('Ruby shell with inset sleeves',mesh);bpy.context.collection.objects.link(out)
    for obj in original:
        pos=offsets[obj.name]
        for v in obj.data.vertices:
            for g in v.groups:
                name=obj.vertex_groups[g.group].name
                (out.vertex_groups.get(name) or out.vertex_groups.new(name=name)).add([v.index+pos],g.weight,'REPLACE')
    for dest,origin in panel_weights:
        for g in torso.data.vertices[origin].groups:
            out.vertex_groups[torso.vertex_groups[g.group].name].add([dest],g.weight,'REPLACE')
    out.parent=arm;out.modifiers.new('Tailoring','ARMATURE').object=arm
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    # Relax the triangular sleeve insets into a rounded shoulder. The chest
    # opening, embroidered patch and cuffs retain their tailored dimensions.
    reach={}
    for v in bm.verts:
        x,y,z=v.co
        shoulder=smooth(.105,.145,abs(x))*(1-smooth(.258,.31,abs(x)))
        h=smooth(1.293,1.335,z)*(1-smooth(1.462,1.475,z))
        front=smooth(-.178,-.135,y)
        influence=shoulder*h*front
        if influence>.001:reach[v]=influence
    for _ in range(11):
        move={}
        for v,amount in reach.items():
            adjacent=[e.other_vert(v).co for e in v.link_edges]
            mean=sum(adjacent[1:],adjacent[0].copy())/len(adjacent)
            move[v]=v.co.lerp(mean,.58*amount)
        for v,p in move.items():v.co=p
    bm.to_mesh(mesh);bm.free();skin(out)
    neck=out.vertex_groups.get('J_Bip_C_Neck') or out.vertex_groups.new(name='J_Bip_C_Neck')
    for v in mesh.vertices:
        x,y,z=v.co
        if z<=1.478:continue
        follow=.22*smooth(1.478,1.518,z)
        for g in list(v.groups):out.vertex_groups[g.group].add([v.index],g.weight*(1-follow),'REPLACE')
        neck.add([v.index],follow,'REPLACE')
    # Bake uniform curvature into the skinned export, including the collar rim.
    bpy.context.view_layer.objects.active=out
    sub=out.modifiers.new('Round the cloth silhouette','SUBSURF')
    sub.levels=1;sub.render_levels=1
    bpy.ops.object.modifier_move_to_index(modifier=sub.name,index=0)
    bpy.ops.object.modifier_apply(modifier=sub.name)
    under=obs['Work coverall | closed upper']
    bm=bmesh.new();bm.from_mesh(under.data)
    def inside(f):
        x,y,z=under.matrix_world@f.calc_center_median()
        return z>.965
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if inside(f)],context='FACES');bm.to_mesh(under.data);bm.free()
    remove=('Covered zip welt','Dull nickel zip','Stand collar / shell','Collar lining','Collar piping','Underarm gusset','Mechanic sleeve','Bound sleeve cuff','Sleeve double seam','Elastic storm cuff','Double-sewn breast pocket','Hemmed flap','Pocket stitch','Woven service patch','Soft stand collar','Rolled collar edge','Yoke topstitch')
    for ob in list(bpy.context.scene.objects):
        if ob in original or ob.name.startswith(remove):
            bpy.data.objects.remove(ob,do_unlink=True)
        elif ob.type=='MESH' and ob.name.startswith(('The Ruby /','Badge selvedge','Zip facing','Blackened zipper','Work coverall','Covered zip','Dull nickel')):
            skin(ob)

