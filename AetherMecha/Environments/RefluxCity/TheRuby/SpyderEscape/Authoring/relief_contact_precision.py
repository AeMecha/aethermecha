"""Use full-precision bone keys for the two performances sharing fingertip contact."""
import unreal as u
def apply(asset,destination):
    e=u.EditorAssetLibrary
    name='BC_LockNine_HandContact';path=destination+'/'+name
    if e.does_asset_exist(path):
        settings=e.load_asset(path)
    else:
        settings=u.AssetToolsHelpers.get_asset_tools().create_asset(name,destination,u.AnimBoneCompressionSettings,u.AnimBoneCompressionSettingsFactory())
    current=settings.get_editor_property('codecs')
    cls=u.load_class(None,'/Script/Engine.AnimCompress_BitwiseCompressOnly')
    codec=next((c for c in current if c and c.get_class()==cls),None)
    if codec is None:
        codec=u.new_object(cls,outer=settings,name='GripBoneKeys')
        # The bitwise codec retains every key, uses float translations and stores
        # the three independent quaternion components at 32 bits each.
        settings.set_editor_property('codecs',[codec])
        assert e.save_loaded_asset(settings,False)
    if asset.get_editor_property('bone_compression_settings')!=settings:
        asset.set_editor_property('bone_compression_settings',settings)
        asset.set_editor_property('allow_frame_stripping',False)
        assert e.save_loaded_asset(asset,False)
if __name__=='__main__':
    folder='/Game/AetherMecha/Cinematics/RefluxCity/SpyderEscape/Relief'
    for n in (8,9):apply(u.EditorAssetLibrary.load_asset(folder+'/A_SoloThreshold'+str(n)),folder)
    print('EX47 SUCCESS')

