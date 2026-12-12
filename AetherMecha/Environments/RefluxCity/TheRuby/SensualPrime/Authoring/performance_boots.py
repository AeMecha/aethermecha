"""Refit the original Mindfront boot pattern to the five different dancers.
The vamp and sole keep the source last. Only the length of the shaft is graded
to suit each calf and the outfit's existing hem.
"""
from pathlib import Path
import numpy as np


def shoe_pattern(path):
    xyz=[];uv=[];vi=[];ui=[]
    for line in Path(path).read_text().splitlines():
        fields=line.split()
        if not fields:continue
        if fields[0]=='v':xyz.append(list(map(float,fields[1:4])))
        if fields[0]=='vt':uv.append(list(map(float,fields[1:3])))
        if fields[0]=='f':
            face=[list(map(int,v.split('/')[:2])) for v in fields[1:]]
            for j in range(1,len(face)-1):
                tri=[face[0],face[j],face[j+1]]
                vi.append([a-1 for a,b in tri]);ui.append([b-1 for a,b in tri])
    return tuple(map(np.asarray,(xyz,uv,vi,ui)))

def horizontal_contour(vertices, triangles, height):
    edges=np.concatenate((triangles[:,[0,1]],triangles[:,[1,2]],triangles[:,[2,0]]))
    a,b=vertices[edges[:,0]],vertices[edges[:,1]]
    meet=(a[:,2]-height)*(b[:,2]-height)<0;a,b=a[meet],b[meet]
    return (a+(b-a)*((height-a[:,2])/(b[:,2]-a[:,2]))[:,None])[:,:2]

def fit_pattern(src,vi,original_vertices,old_tri,foot,knee):
    old_boot=np.unique(old_tri)
    dest=np.zeros_like(src);shin=np.zeros(len(src))
    for sign,side in [(-1,'L'),(1,'R')]:
        idx=np.flatnonzero(src[:,0]*sign>0)
        old=original_vertices[old_boot];old=old[old[:,0]*sign>0]
        a=src[idx];joint=foot[side];calf=knee[side]
        floor=old[:,2].min();height=np.ptp(old[:,2])
        unit=np.ptp(old[:,1])/np.ptp(a[:,2])
        h=(a[:,1]-a[:,1].min())*unit;base=h.max();flex=.72*joint[2]
        z=floor+h+np.maximum(h-flex,0.)*(height-base)/(base-flex)
        collar=a[a[:,1]>np.quantile(a[:,1],.92)]
        cuff=(np.quantile(collar[:,[0,2]],.1,axis=0)+np.quantile(collar[:,[0,2]],.9,axis=0))*.5
        u=np.clip((z-joint[2])/(calf[2]-joint[2]),0,1)
        axis=joint[None,:2]+u[:,None]*(calf-joint)[None,:2]
        new=np.column_stack((axis[:,0]+(a[:,0]-cuff[0])*unit,axis[:,1]-(a[:,2]-cuff[1])*unit,z))
        # Centre the sole under the original foot. The cut leather collar must wrap the
        # dressed calf, whose muscle belly sits behind the line of the joint centres.
        low=new[:,2]<floor+.18*height;old_low=old[old[:,2]<floor+.18*height]
        def bounds(a):return np.array([a.min(0),a.max(0)])
        base_shift=bounds(old_low[:,:2]).mean(0)-bounds(new[low,:2]).mean(0)
        new[:,:2]+=base_shift
        pose=np.zeros_like(src);pose[idx]=new
        source_tri=vi[(src[vi[:,0],0]*sign)>0]
        target_tri=old_tri[(original_vertices[old_tri,0].mean(1)*sign)>0]
        plane=floor+.87*height
        shell=bounds(horizontal_contour(pose,source_tri,plane))
        original=bounds(horizontal_contour(original_vertices,target_tri,plane))
        expand=(np.ptp(original,axis=0)+.92)/np.ptp(shell,axis=0)
        mids=shell.mean(0);newcenter=original.mean(0)
        transition=np.clip((z-flex)/(height*.65-flex),0,1)
        transition=transition*transition*(3.-2.*transition)
        widened=(new[:,:2]-mids)*expand+newcenter
        new[:,:2]+=(widened-new[:,:2])*transition[:,None]
        dest[idx]=new
        lo=joint[2]-.11*height;hi=joint[2]+max(5.,.23*height)
        w=np.clip((z-lo)/(hi-lo),0,1)
        shin[idx]=w*w*(3.-2.*w)
    return dest,shin

def restore_footwear(mesh,src_name,root,p,t,slots):
    import unreal as u
    q=u.GeometryScript_MeshQueries;edit=u.GeometryScript_MeshEdits;bw=u.GeometryScript_BoneWeights
    pattern=next((root/'VRoidCast/ClubWardrobe').glob('mindfront_shoes_biker_boots_female/*.obj'))
    src,uv,vi,ui=shoe_pattern(pattern)
    # These are the existing per-costume atlas cells, inset by the original two-texel gutter.
    tile={'Sample1':(.7509765625,.123046875),'Sample2':(.0009765625,.248046875),
          'Sample3':(.8759765625,.123046875),'Sample4':(.8759765625,.123046875),
          'HairSample':(.6259765625,.123046875)}
    left,width=tile[src_name]
    atlas=uv*np.array([width,-width*2])+[left,.998046875]
    lo=atlas.min(0)-.00001;hi=atlas.max(0)+.00001;remove=[]
    for k in np.flatnonzero((slots==1)&(p[t,2].max(axis=1)<46.)):
        a,b,c,ok=q.get_triangle_u_vs(mesh,0,int(k));tex=np.array([v.to_tuple() for v in (a,b,c)])
        if ok and np.all(tex>=lo) and np.all(tex<=hi):remove.append(int(k))
    assert len(remove)==len(vi),(src_name,len(remove),len(vi))
    bones=bw.get_all_bones_info(mesh)[-1];names=[str(b.name) for b in bones]
    def pivots(suffix):
        return {side:np.array(bones[names.index('J_Bip_'+side+'_'+suffix)].world_transform.translation.to_tuple()) for side in ('L','R')}
    goal,shin=fit_pattern(src,vi,p,t[remove],pivots('Foot'),pivots('LowerLeg'))
    pairs,tr=np.unique(np.column_stack((vi.ravel(),ui.ravel())),axis=0,return_inverse=True)
    # UE's imported surfaces use the opposite winding to the OBJ.
    tr=tr.reshape(-1,3)[:,::-1];out=goal[pairs[:,0]]
    normals=np.zeros_like(goal);tri=goal[vi];area=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    for i in range(3):np.add.at(normals,vi[:,i],area)
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-9)
    rm=u.GeometryScript_List.convert_array_to_index_list(remove,u.GeometryScriptIndexType.TRIANGLE)
    _,count=edit.delete_triangles_from_mesh(mesh,rm,True);assert count==len(remove)
    buf=u.GeometryScriptSimpleMeshBuffers()
    buf.vertices=[u.Vector(*v) for v in out];buf.triangles=[u.IntVector(*v) for v in tr.tolist()]
    buf.uv0=[u.Vector2D(*v) for v in atlas[pairs[:,1]]]
    buf.normals=[u.Vector(*v) for v in normals[pairs[:,0]]]
    _,added=edit.append_buffers_to_mesh(mesh,buf,1,True)
    added=np.asarray(added.convert_index_list_to_array());assert len(added)==len(tr) and np.min(added)>=0
    faces=np.array([v.to_tuple() for v in q.get_all_triangle_indices(mesh,False)[1].convert_triangle_list_to_array()])
    assigned=np.zeros(len(out),dtype=int);assigned[tr.ravel()]=faces[added].ravel()
    assert len(np.unique(assigned))==len(out)
    for v,i in enumerate(assigned):
        source_id=pairs[v,0];side='L' if src[source_id,0]<0 else 'R';weight=shin[source_id];weights=[]
        for suffix,val in [('Foot',1.-weight),('LowerLeg',weight)]:
            if val<.00001:continue
            w=u.GeometryScriptBoneWeight();w.bone_index=names.index('J_Bip_'+side+'_'+suffix);w.weight=val;weights.append(w)
        assert bw.set_vertex_bone_weights(mesh,int(i),weights)[-1]
    return dict(source_triangles=len(tr),sole_vertices=int(sum(shin<=.00001)),shaft_vertices=int(sum(shin>=.99999)))

def confirm_sole_binding(asset):
    """Check the saved render LOD, including the foot that influences each sole point."""
    import unreal as u
    mesh=u.DynamicMesh()
    _,ok=u.GeometryScript_AssetUtils.copy_mesh_from_skeletal_mesh(asset,mesh,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
    assert ok==u.GeometryScriptOutcomePins.SUCCESS
    q=u.GeometryScript_MeshQueries
    p=np.array([v.to_tuple() for v in q.get_all_vertex_positions(mesh,False)[1].convert_vector_list_to_array()])
    t=np.array([v.to_tuple() for v in q.get_all_triangle_indices(mesh,False)[1].convert_triangle_list_to_array()])
    slots=np.asarray(u.GeometryScript_Materials.get_all_triangle_material_i_ds(mesh)[1].convert_index_list_to_array())
    weights=u.GeometryScript_BoneWeights
    names=[str(b.name) for b in weights.get_all_bones_info(mesh)[-1]];tested=0
    for side,sign in [('L',-1),('R',1)]:
        ids=np.unique(t[(slots==1)&(p[t,0].mean(1)*sign>0)])
        sole=ids[p[ids,2]<3.1][::3]
        assert len(sole)>100
        for i in sole:
            row=weights.get_vertex_bone_weights(mesh,int(i))[1]
            assert sum(w.weight for w in row if names[w.bone_index]=='J_Bip_'+side+'_Foot')>.99
        tested+=len(sole)
    return tested
