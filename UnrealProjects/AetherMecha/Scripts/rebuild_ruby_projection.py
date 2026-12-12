"""Rebuild The Ruby's projection meshes in the Unreal Python editor or commandlet.

Edit ProjectionAnatomy/performers.json in the external art tree, then execute
this file in Unreal. RUBY_DANCERS optionally selects comma-separated cast names.
RUBY_ANATOMY_SOURCE overrides the source directory. RUBY_ANATOMY_LIBS can point
to NumPy and SciPy built for the editor's Python. The four projection meshes and
their own dance clips are rebuilt from archived assets.
"""
import json
import os
import sys
from contextlib import contextmanager
from pathlib import Path

import unreal as ue

SCRIPT = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))/'Scripts'
ART = Path(os.environ.get('RUBY_ANATOMY_SOURCE','/mnt/MECHA/AetherMecha/Environments/RefluxCity/TheRuby/ProjectionAnatomy'))
LIBS = Path(os.environ.get('RUBY_ANATOMY_LIBS','/mnt/MECHA/UnrealCache/AetherMecha/ProjectionPython'))
sys.path.insert(0,str(SCRIPT))
if LIBS.is_dir():
    sys.path.insert(0,str(LIBS))
import numpy as np
from scipy.spatial.transform import Rotation
from ruby_projection_anatomy import fit_surface, joint_weights
from ruby_neck_surface import build_collar

CAST = ['Vega','Rue','Lune','Nia']
DEST = '/Game/AetherMecha/Characters/TheRuby/AnimeCast/ProjectionShow/'
SOURCE_MOUNT = '/RubyAnatomySource/'
assets = ue.GeometryScript_AssetUtils
bones = ue.GeometryScript_BoneWeights
queries = ue.GeometryScript_MeshQueries


def read_mesh(skeletal_mesh):
    mesh = ue.DynamicMesh()
    lod = ue.GeometryScriptMeshReadLOD()
    _,result = assets.copy_mesh_from_skeletal_mesh(skeletal_mesh,mesh,
        ue.GeometryScriptCopyMeshFromAssetOptions(),lod)
    if result != ue.GeometryScriptOutcomePins.SUCCESS:
        raise RuntimeError(f'Unable to read {skeletal_mesh.get_name()}')
    return mesh


def write_weights(mesh,index,row):
    entries = []
    for bone in np.flatnonzero(row>.000001):
        entry = ue.GeometryScriptBoneWeight()
        entry.set_editor_property('bone_index',int(bone))
        entry.set_editor_property('weight',float(row[bone]))
        entries.append(entry)
    if not bones.set_vertex_bone_weights(mesh,int(index),entries)[-1]:
        raise RuntimeError('Failed to bind a vertex')


def old_collar_triangles(mesh,p,t,slots):
    center = p[t].mean(1)
    candidates = np.flatnonzero((slots==1)&(abs(center[:,0])<9)&(center[:,2]>130)&(center[:,2]<149))
    patch = []
    for ix in candidates:
        a,b,c,ok = queries.get_triangle_u_vs(mesh,0,int(ix))
        if not ok:
            raise ValueError('Missing portrait texture coordinates')
        u,v = ((a+b+c)/3.).to_tuple()
        if .18<u<.33 and .088<v<.17:
            patch.append(int(ix))
    if not 150<len(patch)<260:
        raise ValueError('Unrecognized original collar in the portrait atlas')
    return np.asarray(patch)


def install_collar(mesh,patch,surface):
    edits = ue.GeometryScript_MeshEdits
    tri_list = ue.GeometryScript_List.convert_array_to_index_list(patch.tolist(),ue.GeometryScriptIndexType.TRIANGLE)
    _,removed = edits.delete_triangles_from_mesh(mesh,tri_list,True)
    if removed!=len(patch):
        raise RuntimeError('Could not remove the old collar')
    p,t,w,uv,lower,upper = surface
    ids = lower.tolist()
    for point,row in zip(p[len(lower):-len(upper)],w[len(lower):-len(upper)]):
        _,index = edits.add_vertex_to_mesh(mesh,ue.Vector(*point),True)
        write_weights(mesh,index,row)
        ids.append(index)
    ids.extend(upper.tolist())
    for tri in t:
        _,index = edits.add_triangle_to_mesh(mesh,ue.IntVector(*(ids[k] for k in tri)),0,True)
        if index<0:
            raise RuntimeError('Unable to join neck rings')
        tex = ue.GeometryScriptUVTriangle(*(ue.Vector2D(*uv[k]) for k in tri))
        if not ue.GeometryScript_UVs.set_mesh_triangle_u_vs(mesh,0,index,tex,True)[-1]:
            raise RuntimeError('Could not texture the new neck')
        if not ue.GeometryScript_Materials.set_triangle_material_id(mesh,index,1,True)[-1]:
            raise RuntimeError('Could not assign the portrait material')


def prepare(name,settings,mesh_name,destination,subdivide):
    src = ue.load_asset(SOURCE_MOUNT+mesh_name)
    dst = ue.load_asset(destination+mesh_name)
    if not src or not dst or src == dst or src.skeleton != dst.skeleton:
        raise ValueError('Invalid source or destination for '+mesh_name)
    mesh = read_mesh(src)
    original_names = [str(b.name) for b in bones.get_all_bones_info(mesh)[-1]]
    if subdivide:
        source_rig = read_mesh(src)
        selection = ue.GeometryScript_MeshSelection.select_mesh_elements_by_material_id(mesh,0)[-1]
        options = ue.GeometryScriptSelectiveTessellateOptions()
        options.set_editor_property('enable_multithreading',False)
        ue.GeometryScript_MeshSubdivide.apply_selective_tessellation(mesh,selection,options,1)
        # The selective tessellator interpolates skin weights but omits the bone table.
        bones.copy_bones_from_mesh(source_rig,mesh)
    info = bones.get_all_bones_info(mesh)[-1]
    names = [str(b.name).lower().replace(' ','-') for b in info]
    if original_names != [str(b.name) for b in info]:
        raise ValueError('Tessellation changed the bind skeleton')
    ref = np.zeros((len(names),4,4))
    ref[:,:3,3] = [b.world_transform.translation.to_tuple() for b in info]
    vertices = queries.get_all_vertex_positions(mesh,False)[1].convert_vector_list_to_array()
    indices = queries.get_all_triangle_indices(mesh,False)[1].convert_triangle_list_to_array()
    p = np.array([v.to_tuple() for v in vertices])
    t = np.array([v.to_tuple() for v in indices])
    slots = np.array(ue.GeometryScript_Materials.get_all_triangle_material_i_ds(mesh)[1].convert_index_list_to_array())
    goal = fit_surface(p,t,slots,names,ref,settings)
    normals = np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]])
    new_normals = np.cross(goal[t[:,1]]-goal[t[:,0]],goal[t[:,2]]-goal[t[:,0]])
    area = (normals*normals).sum(1)
    used = area>1.e-8
    projected = (normals[used]*new_normals[used]).sum(1)/area[used]
    if not np.isfinite(goal).all() or np.min(projected)<=0:
        raise ValueError('Geometry fold detected in '+name)
    weights = np.zeros((len(p),len(names)),np.float32)
    for index in range(len(p)):
        for weight in bones.get_vertex_bone_weights(mesh,index)[1]:
            weights[index,weight.bone_index] = weight.weight
    revised = joint_weights(p,t,slots,weights,names,ref,settings)
    patch = old_collar_triangles(mesh,p,t,slots)
    surface = build_collar(p,t,slots,patch,goal,revised,names)
    used_weights = revised[np.unique(t)]
    if np.min(used_weights)<0 or np.max(abs(used_weights.sum(1)-1.))>.003:
        raise ValueError('Invalid articulated weights for '+name)
    for index in np.flatnonzero(abs(revised-weights).max(1)>1.e-6):
        write_weights(mesh,index,revised[index])
    vector_list = ue.GeometryScript_List.convert_array_to_vector_list([ue.Vector(*xyz) for xyz in goal.tolist()])
    ue.GeometryScript_MeshEdits.set_all_mesh_vertex_positions(mesh,vector_list)
    install_collar(mesh,patch,surface)
    return name,src,dst,mesh


def restore_source_pivots(source, target):
    # Rebuilding an already fitted asset must start with the same bind pose in
    # the mesh description and the runtime reference skeleton. Geometry Script
    # replaces the former independently of the latter.
    src_mod,dst_mod = ue.SkeletonModifier(),ue.SkeletonModifier()
    if not src_mod.set_skeletal_mesh(source) or not dst_mod.set_skeletal_mesh(target):
        raise RuntimeError('Could not inspect projection bind poses')
    changed = False
    for side in ('L','R'):
        n = 'Bip01-'+side+'-UpperArm'
        original = src_mod.get_bone_transform(n,False)
        if (dst_mod.get_bone_transform(n,False).translation-original.translation).length()>.0001:
            if not dst_mod.set_bone_transform(n,original,True):
                raise RuntimeError('Could not restore source pivot '+n)
            changed = True
    if changed and not dst_mod.commit_skeleton_to_skeletal_mesh():
        raise RuntimeError('Could not restore source bind pose')


def fit_dance(name, source_mesh, output_mesh, offset, clearance):
    # Both the mesh reference and the dedicated dance track must move the arm
    # chain. Use original local keys on every rebuild to avoid accumulating offsets.
    clip_name = 'A_Unit%02d_%s_Dance'%(CAST.index(name)+1,name)
    source = ue.load_asset(SOURCE_MOUNT+clip_name)
    target = ue.load_asset(DEST+clip_name)
    if not source or not target or source==target:
        raise ValueError('Invalid dance source for '+name)
    original = ue.SkeletonModifier()
    fitted = ue.SkeletonModifier()
    if not original.set_skeletal_mesh(source_mesh) or not fitted.set_skeletal_mesh(output_mesh):
        raise RuntimeError('Unable to read bind pivots for '+name)
    samples = source.get_editor_property('data_model_interface').get_number_of_keys()
    options = ue.AnimPoseEvaluationOptions()
    options.set_editor_property('should_retarget',False)
    poses = [source.get_anim_pose_at_time(source.get_play_length()*j/(samples-1),options)
             for j in range(samples)]
    pivots_changed = False
    tracks = []
    for letter,sign in [('L',1.),('R',-1.)]:
        bone = 'Bip01-'+letter+'-UpperArm'
        parent = original.get_bone_transform('Bip01-'+letter+'-Clavicle',True)
        delta = Rotation.from_quat(parent.rotation.to_tuple()).inv().apply([sign*offset,0,0])
        move = ue.Vector(*(delta/np.array(parent.scale3d.to_tuple())))
        tr = original.get_bone_transform(bone,False)
        tr.translation = tr.translation+move
        if (fitted.get_bone_transform(bone,False).translation-tr.translation).length()>.0001:
            if not fitted.set_bone_transform(bone,tr,True):
                raise RuntimeError('Unable to fit '+bone)
            pivots_changed = True
        keys = [pose.get_bone_pose(bone,ue.AnimPoseSpaces.LOCAL) for pose in poses]
        stock = Rotation.from_quat([k.rotation.to_tuple() for k in keys])
        additive = Rotation.from_quat(clearance[letter.lower()])
        if len(additive)!=samples:
            raise ValueError('Clearance curve length differs from the dance for '+name)
        rotations = [ue.Quat(*q) for q in (additive*stock).as_quat()]
        tracks.append((bone,[k.translation+move for k in keys],rotations,[k.scale3d for k in keys]))
    tracks.extend(cervical_tracks(poses,clearance))
    if pivots_changed and not fitted.commit_skeleton_to_skeletal_mesh():
        raise RuntimeError('Could not commit shoulder pivots for '+name)
    controller = target.get_editor_property('controller')
    controller.open_bracket('Fit projection pivots and dance clearance',False)
    try:
        for bone,positions,rotations,scales in tracks:
            if not controller.set_bone_track_keys(bone,positions,rotations,scales,False):
                raise RuntimeError('Could not fit animation track '+bone)
    finally:
        controller.close_bracket(False)
    ue.EditorAssetLibrary.set_metadata_tag(output_mesh,'Ruby.AnatomyClavicleCm',str(offset))
    if not ue.EditorAssetLibrary.save_loaded_asset(target,False):
        raise RuntimeError('Could not save fitted dance for '+name)


def cervical_tracks(poses,curves):
    tracks = []
    for key,bone in [('neck','Bip01-Neck'),('head','Bip01-Head'),
                     ('l_clavicle','Bip01-L-Clavicle'),('r_clavicle','Bip01-R-Clavicle')]:
        offsets = curves.get(key+'_local_cm')
        if offsets is None:
            continue
        if len(poses)!=len(offsets):
            raise ValueError('Cervical curve length differs from the dance')
        keys = [pose.get_bone_pose(bone,ue.AnimPoseSpaces.LOCAL) for pose in poses]
        rotation = [k.rotation for k in keys]
        if key+'_rotation' in curves:
            additive = Rotation.from_quat(curves[key+'_rotation'])
            stock = Rotation.from_quat([r.to_tuple() for r in rotation])
            rotation = [ue.Quat(*q) for q in (additive*stock).as_quat()]
        tracks.append((bone,[k.translation+ue.Vector(*d) for k,d in zip(keys,offsets)],
                       rotation,[k.scale3d for k in keys]))
    return tracks


def commit_surface(mesh,dst):
    options = ue.GeometryScriptCopyMeshToAssetOptions()
    options.set_editor_property('enable_recompute_normals',True)
    options.set_editor_property('enable_recompute_tangents',True)
    _,result = assets.copy_mesh_to_skeletal_mesh(mesh,dst,options,ue.GeometryScriptMeshWriteLOD())
    if result != ue.GeometryScriptOutcomePins.SUCCESS:
        raise RuntimeError('Build failed for '+dst.get_name())


@contextmanager
def source_mount():
    world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    binary_dir = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.engine_dir()))/'Binaries/Linux'
    directory = os.path.relpath(ART/'Source',binary_dir)+'/'
    ue.SystemLibrary.execute_console_command(world,'PackageName.RegisterMountPoint '+SOURCE_MOUNT+' "'+directory+'"')
    try:
        yield
    finally:
        ue.SystemLibrary.execute_console_command(world,'PackageName.UnregisterMountPoint '+SOURCE_MOUNT)


def rebuild():
    settings = json.loads((ART/'performers.json').read_text())
    clearance = json.loads((ART/'dance_clearance.json').read_text())
    selected = [s.strip() for s in os.environ.get('RUBY_DANCERS',','.join(CAST)).split(',')]
    if any(n not in CAST for n in selected):
        raise ValueError('Unknown dancer in RUBY_DANCERS')
    with source_mount():
        changes = [prepare(n,settings[n],'SK_Unit%02d_%s'%(CAST.index(n)+1,n),DEST,True) for n in selected]
        editor = ue.get_editor_subsystem(ue.SkeletalMeshEditorSubsystem)
        for name,source,dst,mesh in changes:
            restore_source_pivots(source,dst)
            commit_surface(mesh,dst)
            fit_dance(name,source,dst,settings[name]['clavicle_cm'],clearance[name])
            if not editor.regenerate_lod(dst,3,True,False) or editor.get_lod_count(dst)!=3 or not ue.EditorAssetLibrary.save_loaded_asset(dst,False):
                raise RuntimeError('Could not save all three LODs for '+dst.get_name())
            ue.log('Anatomical mesh saved '+dst.get_name())


if __name__ == '__main__':
    rebuild()
