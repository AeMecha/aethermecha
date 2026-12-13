import unreal as u, json
from pathlib import Path

p = Path(__file__).resolve().parent
base = "/Game/AetherMecha/Cinematics/RefluxCity/NightTransit/Panorama/"
meshes = {}
for name in (
    "SM_CisternLeases",
    "SM_PenstockArcade",
    "SM_ReturnViaduct",
    "SM_UpperCondenser",
    "SM_TwinReturn",
    "Condenser04/SM_C04_Retrofit",
    "Condenser04/SM_C04_Wheel",
):
    sm = u.load_asset(base + name)
    ss = u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    meshes[name] = dict(
        lod0_tris=sm.get_num_triangles(0),
        slots=[str(i.material_slot_name) for i in sm.static_materials],
        lods=ss.get_lod_count(sm),
        uvs=ss.get_num_uv_channels(sm, 0),
        bounds=list((sm.get_bounds().box_extent * 2).to_tuple()),
    )
(p / "Unreal_inventory.json").write_text(json.dumps(meshes, indent=2))
