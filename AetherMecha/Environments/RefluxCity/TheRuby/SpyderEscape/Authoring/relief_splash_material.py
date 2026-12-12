"""Silver liquid carrying warm orange emission across the torn deck."""
import unreal as u
def splash_finish():
    E=u.EditorAssetLibrary;M=u.MaterialEditingLibrary
    folder='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
    path=folder+'/M_LockNine_HotAlloy'
    mat=E.load_asset(path) if E.does_asset_exist(path) else u.AssetToolsHelpers.get_asset_tools().create_asset('M_LockNine_HotAlloy',folder,u.Material,u.MaterialFactoryNew())
    M.delete_all_material_expressions(mat);mat.set_editor_property('two_sided',True)
    def rgb(v):
        n=M.create_material_expression(mat,u.MaterialExpressionConstant3Vector);n.constant=u.LinearColor(*v,1.);return n
    def scalar(v):
        n=M.create_material_expression(mat,u.MaterialExpressionConstant);n.r=v;return n
    rim=M.create_material_expression(mat,u.MaterialExpressionFresnel);M.connect_material_expressions(scalar(3.1),'',rim,'ExponentIn')
    tint=M.create_material_expression(mat,u.MaterialExpressionLinearInterpolate)
    for node,socket in [(rgb((2.9,.57,.045)),'A'),(rgb((1.48,1.14,.77)),'B'),(rim,'Alpha')]:
        assert M.connect_material_expressions(node,'',tint,socket)
    for a,prop in [(rgb((.64,.46,.29)),'BASE_COLOR'),(tint,'EMISSIVE_COLOR'),(scalar(.24),'ROUGHNESS'),(scalar(.84),'METALLIC'),(scalar(.55),'SPECULAR')]:
        assert M.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+prop))
    M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);M.recompile_material(mat);assert E.save_loaded_asset(mat,False);return mat

