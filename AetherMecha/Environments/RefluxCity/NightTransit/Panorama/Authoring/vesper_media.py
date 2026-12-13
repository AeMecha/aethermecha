"""The VESPER screen uses its production UVs, with Sequencer as its playback clock."""
from pathlib import Path
import unreal as u

DIRECTORY = "/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama"
MEDIA_FOLDER = "Content/Movies/VesperAir"
M = u.MaterialEditingLibrary
E = u.EditorAssetLibrary

def asset(name, cls, factory):
    path = DIRECTORY + "/" + name
    if E.does_asset_exist(path):
        return E.load_asset(path)
    return u.AssetToolsHelpers.get_asset_tools().create_asset(name, DIRECTORY, cls, factory())

def expr(material, cls, x, y, **properties):
    n = M.create_material_expression(material, cls, x, y)
    for k, v in properties.items():
        n.set_editor_property(k, v)
    return n

def custom(material, code, typ, x, y, **inputs):
    n = expr(material, u.MaterialExpressionCustom, x, y, code=code, output_type=typ)
    pins = []
    for label in inputs:
        pin = u.CustomInput()
        pin.set_editor_property("input_name", label)
        pins.append(pin)
    n.set_editor_property("inputs", pins)
    for label, source in inputs.items():
        assert M.connect_material_expressions(source, "", n, label)
    return n

def install(seq):
    src = asset("IMS_VesperAir", u.ImgMediaSource, u.ImgMediaSourceFactoryNew)
    src.set_sequence_path("{project_dir}" + MEDIA_FOLDER)
    assert Path(src.get_sequence_path()).is_dir(), src.get_sequence_path()
    src.frame_rate_override = u.FrameRate(16, 1)
    texture = asset("MT_VesperAir", u.MediaTexture, u.MediaTextureFactoryNew)
    texture.new_style_output = True
    texture.set_editor_property("enable_gen_mips", True)
    texture.set_editor_property("srgb", True)
    texture.auto_clear = True
    texture.clear_color = u.LinearColor(.003,.009,.014,1)
    for obj in (src, texture):
        assert E.save_loaded_asset(obj, False)

    media = next((t for t in seq.get_tracks() if isinstance(t,u.MovieSceneMediaTrack)
                  and str(t.get_display_name()) == "VESPER | atmospheric systems"), None)
    if not media:
        media = seq.add_track(u.MovieSceneMediaTrack)
        media.set_display_name("VESPER | atmospheric systems")
    for old in media.get_sections():
        media.remove_section(old)
    section = media.add_section()
    section.set_range(-96, seq.get_playback_end()+2)
    section.set_pre_roll_frames(24)
    section.media_source = src
    section.media_texture = texture
    section.looping = True

    m = E.load_asset(DIRECTORY + "/M_VesperAirDisplay")
    M.delete_all_material_expressions(m)
    m.set_editor_property("shading_model",u.MaterialShadingModel.MSM_UNLIT)
    uv = expr(m, u.MaterialExpressionTextureCoordinate, -800, 0)
    fit = custom(m, "return float2((UV.x-.465)/.815+.5,(UV.y-.018)/(.815*26.1/28.3));",
                 u.CustomMaterialOutputType.CMOT_FLOAT2,-540,0,UV=uv)
    sample = expr(m, u.MaterialExpressionTextureSample, -280, -80, texture=texture,
                  sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    assert M.connect_material_expressions(fit, "", sample, "UVs")
    screen = custom(m, """
float edge=min(min(UV.y,1.-UV.y), min(UV.x,1.-UV.x));
float active=smoothstep(-.5,.5,edge/max(fwidth(UV.y),.00001));
float rim=exp(-max(0.,-edge)*19.);
return lerp(float3(.006,.027,.035)*(1.+1.7*rim),Pixel.rgb * 5.15,active);
""",u.CustomMaterialOutputType.CMOT_FLOAT3, -20, 0, UV=fit, Pixel=sample)
    assert M.connect_material_property(screen, "", u.MaterialProperty.MP_EMISSIVE_COLOR)
    M.recompile_material(m)
    assert E.save_loaded_asset(m, False)
