"""Remove intersecting leather neck bands from the performance meshes and fit their undershirts."""
from pathlib import Path
import sys,unreal as u
folder=Path(__file__).resolve().parent;sys.path[:0]=['/mnt/MECHA/UnrealCache/AetherMecha/ProjectionPython',str(folder)]
import numpy as np
from blink_source import eye_deltas
B='/Game/AetherMecha/Cinematics/RefluxCity/SensualPrime/Cast/Eyelids'
E=u.EditorAssetLibrary;G=u.GeometryScript_AssetUtils;Q=u.GeometryScript_MeshQueries;ed=u.GeometryScript_MeshEdits
def geometry(m):
    p=np.array([v.to_tuple() for v in Q.get_all_vertex_positions(m,False)[1].convert_vector_list_to_array()])
    t=np.array([v.to_tuple() for v in Q.get_all_triangle_indices(m,False)[1].convert_triangle_list_to_array()])
    s=np.array(u.GeometryScript_Materials.get_all_triangle_material_i_ds(m)[1].convert_index_list_to_array())
    return p,t,s
def read(asset):
    m=u.DynamicMesh();_,ok=G.copy_mesh_from_skeletal_mesh(asset,m,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
    assert ok==u.GeometryScriptOutcomePins.SUCCESS;return m
for name in ('Flint','Bram','Vale','Rook','Calder','Orin','Mako','Kestrel'):
    sk=E.load_asset(B+'/SK_Ruby_'+name);m=read(sk);p,t,s=geometry(m)
    slot=[str(item.material_slot_name) for item in sk.materials].index('Oiled straps')
    # The two narrow isolated ring rows have no shared vertices with the harness.
    xyz=p[t];sel=(s==slot)&(np.abs(xyz[:,:,0]).max(axis=1)<9)&(xyz[:,:,2].min(axis=1)>150)&(xyz[:,:,2].max(axis=1)<155)
    ids=np.flatnonzero(sel)
    if not len(ids):continue
    assert len(ids)==64,(name,len(ids))
    rm=u.GeometryScript_List.convert_array_to_index_list(ids.tolist(),u.GeometryScriptIndexType.TRIANGLE)
    _,n=ed.delete_triangles_from_mesh(m,rm,True);assert n==len(ids)
    _,ok=G.copy_mesh_to_skeletal_mesh(m,sk,u.GeometryScriptCopyMeshToAssetOptions(),u.GeometryScriptMeshWriteLOD());assert ok==u.GeometryScriptOutcomePins.SUCCESS
    m=read(sk);p,t,s=geometry(m);d=eye_deltas('Ruby_'+name,p,t,s,folder.parents[1])
    for i in np.flatnonzero(np.linalg.norm(d,axis=1)>.0001):
        assert ed.set_vertex_position(m,int(i),u.Vector(*(p[i]+d[i])),True)[-1]
    opt=u.GeometryScriptCopyMorphTargetToAssetOptions();opt.set_editor_property('overwrite_existing_target',True)
    _,ok=G.copy_morph_target_to_skeletal_mesh(m,sk,'RubyBlink',opt,u.GeometryScriptMeshWriteLOD());assert ok==u.GeometryScriptOutcomePins.SUCCESS
    assert E.save_loaded_asset(sk,False)
    print('FITTED COLLAR',name,n)
# The former V of painted skin reads as a layer breaking through the hood.
# Dye just the exposed front chest area selected by the existing skin mask.
M=u.MaterialEditingLibrary;cast='/Game/AetherMecha/Characters/TheRuby/AnimeCast/Materials/'
base=E.load_asset(cast+'M_Ruby_ClubwearSkinTone');out=M.get_material_property_input_node(base,u.MaterialProperty.MP_BASE_COLOR)
if not (isinstance(out,u.MaterialExpressionCustom) and 'Ruby undershirt' in out.get_editor_property('code')):
    shader=M.create_material_expression(base,u.MaterialExpressionCustom)
    params=[]
    for k in ('Original','P','Skin','Use'):
        v=u.CustomInput();v.set_editor_property('input_name',k);params.append(v)
    shader.set_editor_property('inputs',params);shader.set_editor_property('output_type',u.CustomMaterialOutputType.CMOT_FLOAT3)
    assert M.connect_material_expressions(out,'',shader,'Original')
    toggle=M.create_material_expression(base,u.MaterialExpressionScalarParameter);toggle.set_editor_property('parameter_name','LinedNeck');toggle.set_editor_property('default_value',0.)
    M.connect_material_expressions(toggle,'',shader,'Use');M.connect_material_property(shader,'',u.MaterialProperty.MP_BASE_COLOR)
else:
    shader=out
# The foundry atlas stores the shirt V below the separate neck island.
# Select its actual UV island; left/right body space differs across the source rigs.
uv=next((n for n in M.get_inputs_for_material_expression(base,shader) if isinstance(n,u.MaterialExpressionTextureCoordinate)),None) or M.create_material_expression(base,u.MaterialExpressionTextureCoordinate)
M.connect_material_expressions(uv,'',shader,'P')
def inputs(n):
    for child in M.get_inputs_for_material_expression(base,n):
        if child:
            yield child
            yield from inputs(child)
surface=next(child for child in inputs(M.get_inputs_for_material_expression(base,shader)[0]) if isinstance(child,u.MaterialExpressionTextureSampleParameter2D) and str(child.get_editor_property('parameter_name'))=='Roughness metal skin')
assert M.connect_material_expressions(surface,'B',shader,'Skin')
shader.set_editor_property('code',"""// Ruby undershirt, inside the open hood
float2 uv=frac(P.xy);float sel=smoothstep(.413,.421,uv.y)*(1.-smoothstep(.507,.515,uv.y))*(1.-smoothstep(.042,.055,abs(uv.x-.5)));
float rib=.83+.17*sin(uv.x*3400.+.12*sin(uv.y*130.))*sin(uv.y*390.);
return lerp(Original,float3(.018,.017,.024)*rib,sel*Use*saturate(Skin*2.));""")
M.recompile_material(base);assert E.save_loaded_asset(base,False)
for name in ('Flint','Bram','Vale','Rook','Calder','Orin','Mako','Kestrel'):
    m=E.load_asset(cast+'MI_Ruby_'+name+'_Clubwear')
    M.set_material_instance_scalar_parameter_value(m,'LinedNeck',1.)
    assert E.save_loaded_asset(m,False)
print('EX47 SUCCESS')
