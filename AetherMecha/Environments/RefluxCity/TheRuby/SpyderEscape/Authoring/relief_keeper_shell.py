"""Fit the keeper's cloth hood, open helmet and torso armor to the VRoid in bind space.

The face and expression vertices stay on the original mesh. The soft suit uses its
existing skin weights. Rigid details follow individual head, chest and arm bones.
"""
from math import sin,cos,pi
import bpy,bmesh
from mathutils import Vector

def dress(mesh,face_tree):
    b=bmesh.new();b.from_mesh(mesh.data)
    slots={name:len(mesh.data.materials)+i for i,name in enumerate(('FieldWeave','FieldLeather','FieldPlate','FieldDark','FieldSteel','FieldRed'))}
    for name in slots:mesh.data.materials.append(bpy.data.materials.new(name))
    def is_face(v):
        pt=mesh.matrix_world@v.co
        return face_tree.find(pt)[2]<.00022
    trim=[]
    for v in b.verts:
        pt=mesh.matrix_world@v.co
        if pt.z>1.43 and (not is_face(v) or abs(pt.x)>.092 and pt.z>1.535):trim.append(v)
    bmesh.ops.delete(b,geom=trim,context='VERTS')
    for poly in b.faces:
        verts=[mesh.matrix_world@v.co for v in poly.verts];mid=sum(verts,Vector((0,0,0)))/len(verts)
        if mid.z>1.428 and all(is_face(v) for v in poly.verts):continue
        name='FieldLeather' if mid.z<.38 or abs(mid.x)>.52 else 'FieldWeave'
        poly.material_index=slots[name]
    vg=b.verts.layers.deform.verify()
    def point(pos,bone):
        v=b.verts.new(mesh.matrix_world.inverted()@Vector(pos));v[vg][mesh.vertex_groups[bone].index]=1.;return v
    def surface(rows,slot,reverse=False):
        for upper,lower in zip(rows,rows[1:]):
            for k in range(len(upper)):
                j=(k+1)%len(upper);vs=[upper[k],lower[k],lower[j],upper[j]]
                f=b.faces.new(vs[::-1] if reverse else vs);f.smooth=True;f.material_index=slots[slot]
    H='J_Bip_C_Head';C='J_Bip_C_UpperChest'
    # Molded composite cap with a raised brow and deep occipital protection.
    def cap(t,a,out=0):
        limit=1.89-.57*max(0,cos(a))**1.15
        phi=.012+t*(limit-.012)
        return ((.105+out)*sin(phi)*sin(a),-.003+(.120+out)*sin(phi)*cos(a),1.555+(.139+out)*cos(phi))
    def shell(ts,offset,slot):
        rings=[[point(cap(t,2*pi*k/72,offset),H) for k in range(72)] for t in ts]
        surface(rings,slot,True)
    shell([j/18 for j in range(19)],.004,'FieldPlate')
    shell([.925,.958,.988],.006,'FieldDark')
    shell([.965,.980],.0068,'FieldSteel')
    # Slim ear cups and etched red service indicator, seated against the helmet.
    def ellipsoid(center,radii,bone,slot,seg=28):
        x,y,z=center;rx,ry,rz=radii
        rings=[]
        for j in range(13):
            p=.012+(pi-.024)*j/12
            rings.append([point((x+rx*sin(p)*cos(2*pi*i/seg),y+ry*sin(p)*sin(2*pi*i/seg),z+rz*cos(p)),bone) for i in range(seg)])
        surface(rings,slot)
    for side in (-1,1):
        for x,y,z,rx,ry,rz,slot in [( .095,-.013,1.553,.016,.041,.049,'FieldDark'),(.106,-.013,1.554,.012,.034,.040,'FieldPlate'),(.117,-.008,1.559,.002,.017,.004,'FieldRed')]:
            ellipsoid((side*x,y,z),(rx,ry,rz),H,slot)
        ellipsoid((side*.124,-.002,1.342),(.052,.059,.044),'J_Bip_'+('L' if side<0 else 'R')+'_UpperArm','FieldPlate')
    # The vest is shallow and follows the torso. A beveled border replaces the box straps.
    rows=[]
    for z,rx,ry in [(1.105,.115,.095),(1.125,.137,.11),(1.19,.151,.125),(1.255,.154,.137),(1.293,.146,.139),(1.326,.106,.094),(1.345,.078,.066)]:
        rows.append([point((rx*sin(2*pi*i/40),.018+ry*cos(2*pi*i/40),z),C) for i in range(40)])
    surface(rows,'FieldDark')
    for z,rx,ry in [(1.183,.155,.129),(1.216,.158,.14),(1.25,.158,.144)]:
        rings=[[point((rx*sin(2*pi*i/48),.019+ry*cos(2*pi*i/48),z+v),C) for i in range(48)] for v in (0,.009)]
        surface(rings,'FieldPlate')
    b.normal_update();b.to_mesh(mesh.data);b.free();mesh.data.update()

