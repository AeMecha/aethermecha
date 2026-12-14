from salvage import rigging

F = G
E = b.E
L = u.MaterialEditingLibrary
tools = b.TOOLS
src = home / "Source"


def asset(name, kind, factory):
    path = F + "/" + name
    return (
        u.load_asset(path)
        if E.does_asset_exist(path)
        else tools.create_asset(name, F, kind, factory())
    )


def save(obj):
    assert E.save_loaded_asset(obj, False), obj.get_path_name()


def nested(struct, field, values):
    part = struct.get_editor_property(field)
    for k, v in values.items():
        part.set_editor_property(k, v)
    struct.set_editor_property(field, part)


def materials():
    name = "M_HoneyOak"
    m = asset(name, u.Material, u.MaterialFactoryNew)
    L.delete_all_material_expressions(m)
    m.set_editor_property("shading_model", u.MaterialShadingModel.MSM_HAIR)
    m.set_editor_property("used_with_hair_strands", True)

    def node(cls, x, y):
        return L.create_material_expression(m, cls, x, y)

    attr = node(u.MaterialExpressionHairAttributes, -620, 30)

    def ramp(dark, light, y, property):
        blend = node(u.MaterialExpressionLinearInterpolate, -190, y)
        for j, (value, pin) in enumerate(((dark, "A"), (light, "B"))):
            n = node(
                u.MaterialExpressionConstant3Vector
                if isinstance(value, tuple)
                else u.MaterialExpressionConstant,
                -500,
                y + 80 * j,
            )
            if isinstance(value, tuple):
                n.constant = u.LinearColor(*value, 1)
            else:
                n.r = value
            assert L.connect_material_expressions(n, "", blend, pin)
        assert L.connect_material_expressions(attr, "Seed", blend, "Alpha")
        assert L.connect_material_property(blend, "", property)

    ramp(
        (0.069, 0.032, 0.014),
        (0.221, 0.114, 0.051),
        0,
        u.MaterialProperty.MP_BASE_COLOR,
    )
    ramp(0.472, 0.619, 240, u.MaterialProperty.MP_ROUGHNESS)
    n = node(u.MaterialExpressionConstant, -160, 470)
    n.r = 0.021
    assert L.connect_material_property(n, "", u.MaterialProperty.MP_SPECULAR)
    L.recompile_material(m)
    save(m)
    hidden = asset("M_CloudCardMask", u.Material, u.MaterialFactoryNew)
    L.delete_all_material_expressions(hidden)
    hidden.set_editor_property("blend_mode", u.BlendMode.BLEND_MASKED)
    hidden.set_editor_property("used_with_skeletal_mesh", True)
    n = L.create_material_expression(hidden, u.MaterialExpressionConstant)
    n.r = 0
    assert L.connect_material_property(n, "", u.MaterialProperty.MP_OPACITY_MASK)
    L.recompile_material(hidden)
    save(hidden)
    return m, hidden


def load_groom(mesh, mat):
    name = "GR_Jay_LayeredSweep"
    if not E.does_asset_exist(F + "/" + name):
        task = u.AssetImportTask()
        task.filename = str(src / (name + ".abc"))
        task.destination_path = F
        task.destination_name = name
        task.automated = True
        task.save = True
        task.factory = u.HairStrandsFactory()
        task.options = u.GroomImportOptions()
        cv = u.GroomConversionSettings()
        cv.set_editor_property("rotation", u.Vector())
        cv.set_editor_property("scale", u.Vector(1, 1, 1))
        task.options.set_editor_property("conversion_settings", cv)
        tools.import_asset_tasks([task])
    groom = u.load_asset(F + "/" + name)
    assert groom
    slots = list(groom.get_editor_property("hair_groups_materials"))
    slot = slots[0] if slots else u.HairGroupsMaterial()
    slot.set_editor_property("material", mat)
    groom.set_editor_property("hair_groups_materials", [slot])
    save(groom)
    return groom


mat = (
    load(G + "/M_HoneyOak")
    if E.does_asset_exist(G + "/M_HoneyOak")
    else materials()[0]
)
fresh = (
    load(G + "/GR_Jay_LayeredSweep")
    if E.does_asset_exist(G + "/GR_Jay_LayeredSweep")
    else load_groom(None, mat)
)
mats = {}
for n in b.E.list_assets(source_map, recursive=False):
    if "SM_RM_" in n:
        for slot in load(n).static_materials:
            mats[str(slot.material_slot_name)] = slot.material_interface
items = json.loads((home / "Parts.json").read_text())
items.update(json.loads((home/"Machine.json").read_text()))
items.update(json.loads((home/"Corridor.json").read_text()))
items.update(json.loads((home/"Spring.json").read_text()))
items.update(json.loads((home/"Details.json").read_text()))
for name in ["EntryKit","Nameplate","RailSofa","SwingTray","Bedding"]:
  for slot in load(G0+"/Residence/SM_RM_"+name).static_materials:
    mats[str(slot.material_slot_name)]=slot.material_interface
from deck import screens
for key in ["Kraft","Pulp","Grease","Wool","Cloth","Twine","Welt","Berry"]:
    path=G+"/MI_Local_"+key
    if E.does_asset_exist(path):
        mats[key]=load(path)
        continue
    inst=b.dup(mats[key].get_path_name(),path)
    paper=key in ("Kraft","Pulp","Grease")
    values={"Repeat": 8 if paper else 4.3, "Relief scale":.19 if paper else .57,
            "Minimum roughness": .33 if key=="Grease" else .57 if paper else .68,
            "Roughness spread": .22 if paper else .19}
    for param,val in values.items(): M.set_material_instance_scalar_parameter_value(inst,param,val)
    M.update_material_instance(inst)
    save(inst)
    mats[key]=inst

rigging(b, u, G, mats, [n[6:] for n in items])


exec(compile((home/"palette.py").read_text(),"palette.py","exec"))
def motor_exhaust():
    path=G+"/M_ArmatureVapour"
    if E.does_asset_exist(path):
        return load(path)
    m=b.dup(G0+"/Contacts/M_CoilSmoke",path)
    field=M.get_material_property_input_node(m,P.MP_EMISSIVE_COLOR)
    noise=(pano/"stack_steam.ush").read_text().split("struct Steam {")[1].split("float3 source=")[0]
    field.set_editor_property("code",(home/"billow.ush").read_text().replace("__NOISE__","struct Steam {"+noise))
    M.recompile_material(m)
    b.save(m)
    return m

def dress(actors, part):
    for k, a in list(actors.items()):
        if a.actor_has_tag("Practical"):
            A.destroy_actor(a)
            del actors[k]
    # Set-specific practical spill. Leave the cut, exposure and all house decorations alone.
    for label, gain in [
        ("Inspection harness", 0.71),
        ("Bench task return", 0.77),
        ("Probe", 0.68),
        ("Pinboard", .46), ("Curtain cord", .77), ("Return from the domestic rail", .68),
        ("Door phone", 0.66),
        ("Service landing", 0.86),
        ("Lintel", 0.82),
    ]:
        if label in actors:
            lamp = actors[label].light_component
            lamp.set_intensity(lamp.get_editor_property("intensity") * gain)
    if part == "Delivery":
        for k, gain in [
            ("Garage opening", 0.49),
            ("Out of frame bulkhead", 0.65),
            ("Door phone", 0.31),
        ]:
            if k in actors:
                lamp = actors[k].light_component
                lamp.set_intensity(gain * lamp.get_editor_property("intensity"))
    optics(actors)
    hair = actors["Jay full hair"].get_component_by_class(u.GroomComponent)
    if part=="Previous":
        hair.set_groom_asset(load(G0+"/Foundry/GR_Jay_LayeredSweep"))
    elif part=="Dream":
        hair.set_groom_asset(load("/Game/AetherMecha/Environments/RefluxCity/OpeningDream/Grooms/CloudWind/GR_Jay_CloudLayers"))
    else:
        hair.set_groom_asset(fresh)
    hair.set_material(0, mat)
    for name, col in [
        ("Remote monitor", (0.52, 0.61, 0.88)),
        ("Desk hood", (0.33, 0.51, 0.74)),
    ]:
        if name in actors:
            actors[name].light_component.set_light_color(u.LinearColor(*col, 1))
    actors["DeskLife"].static_mesh_component.set_static_mesh(load(G + "/SM_RM_Writing"))
    if part=="Supper":
        actors["RailSofa"].static_mesh_component.set_static_mesh(load(G+"/SM_RM_Sprung"))
    for n, entry in items.items():
        link={"TestStand":"SwingTray","IndexRing":"IndexRing","TestButton":"TestButton","EntryKit":"EntryKit","Nameplate":"Nameplate"}.get(n[6:])
        if n[6:] in ("Fleet","Bruised","Receipt","Carton","Crease","LeftCatch","RightCatch","Dispatch"):
            link=n[6:]
        if n[6:]=="Impeller":
            for k in range(4): actors["Fan "+str(k)].static_mesh_component.set_static_mesh(load(G+"/"+n))
            continue
        if n[6:]=="Bound":link="Bedding"
        if link:
            actors[link].static_mesh_component.set_static_mesh(load(G+"/"+n))
            continue
        if n[6:]=="Sprung" or (n[6:] in ("PadA","PadB") and part!="Supper"):
            continue
        if n[6:] == "Writing" or (n.endswith("PipeGallery") and part not in ("Delivery","Supper")):
            continue
        a = geo(
            n[6:], G + "/" + n, [100 * v for v in entry["pivot"]], folder="Practical"
        )
        a.tags = ["Practical"]
        actors[n[6:]] = a
    if part=="Supper":
        # Soften the overhead bench practical across the forehead and temple.
        a=actors["Bench above sofa"]
        pos=V(-236,-47,202)
        a.set_actor_location_and_rotation(pos,u.MathLibrary.find_look_at_rotation(pos,V(-178,-190,104)),False,True)
        a.light_component.set_source_height(111)
        a.light_component.set_source_width(138)
        a.light_component.set_intensity(14.0)
        # A spill card at the shelf used to point away from Ryder. Its razor
        # cutoff traversed his forehead as his head passed under the shelf.
        shelf=actors["Reflected shelf task light"]
        pos=V(-224,-104,205)
        shelf.set_actor_location_and_rotation(pos,u.MathLibrary.find_look_at_rotation(pos,V(-191,-112,61)),False,True)
        shelf.light_component.set_source_width(78)
        shelf.light_component.set_source_height(48)
        shelf.light_component.set_intensity(3.7)
        shelf.light_component.set_light_color(u.LinearColor(.59,.74,.85,1))
    if part in ("Delivery","Supper"):
        pizza = json.loads((home / "Bake.json").read_text())
        for k, albedo, r in [
            ("Crumb", (0.772, 0.297, 0.061), 0.52),
            ("Toast", (0.50, 0.142, 0.035), 0.459),
            ("Dough", (0.81, 0.417, 0.133), 0.6),
            ("Char", (0.19, 0.041, 0.009), 0.56),
            ("Salami", (0.475, 0.042, 0.012), 0.29),
            ("Melt", (0.893, 0.508, 0.144), 0.346),
            ("Mozza", (0.904, 0.533, 0.171), 0.337),
            ("Butter", (0.951, 0.704, 0.329), 0.31),
            ("AmberOil", (0.676, 0.273, 0.036), 0.167),
        ]:
            path = G + "/MI_Baked" + k
            if not b.E.does_asset_exist(path):
                m = b.dup(G0 + "/MI_Cloth", path)
                M.set_material_instance_vector_parameter_value(
                    m, "Albedo", b.COLOR(*albedo, 1)
                )
                for parameter, val in [
                    ("Repeat", 12.5),
                    ("Minimum roughness", r),
                    ("Metal", 0.0),
                    ("Roughness spread", 0.215),
                    ("Relief scale", 0.248),
                ]:
                    M.set_material_instance_scalar_parameter_value(m, parameter, val)
                M.update_material_instance(m)
                b.save(m)
            mats[k] = load(path)
        rigging(b, u, G, mats, [n[6:] for n in pizza])
        for n, mesh in [
            ("Seven", "Stonebaked"),
            ("Slice", "Eighth"),
            ("Spill", "Peel"),
        ]:
            actors[n].static_mesh_component.set_static_mesh(load(G + "/SM_RM_" + mesh))
        for n in ["Bitten", "Stretch", "Fold", "Frill"]:
            if n=="Bitten" and part=="Delivery":continue
            a = geo(n, G + "/SM_RM_" + n, (0, 480, 26.65), folder="Practical")
            a.tags = ["Practical"]
            actors[n] = a
    if part in ("Workshop","Study"):
        deck_modes(actors)
        for k in ["Console", "Bench"]:
            a = A.duplicate_actor(actors[k])
            a.set_actor_label(k + "Idle")
            a.tags = ["Practical"]
            a.static_mesh_component.set_material(0, load(G0 + "/M_" + k))
            actors[k + "Idle"] = a
    if part.startswith("Study"):
        for a in actors.values():
            if isinstance(a,u.Light): a.light_component.set_intensity(0)
        for i,(loc,target) in enumerate([((-17,-122,145),(10,-95,76)),((76,-44,131),(10,-92,79)),((266,64,157),(298,24,89)),((338,-23,127),(300,24,90)),((-236,214,157),(-189,281,122)),((-143,228,130),(-201,281,114))]):
            light("Daylight "+str(i),loc,target,(.94,.94,.94),10 if i%2==0 else 5,72,60,185)
    if part in ("Neutral","Previous","Dream"):
        for a in actors.values():
            if isinstance(a, u.Light):
                a.light_component.set_intensity(0)
        for i, loc in enumerate([(-54, -132, 150), (81, -9, 172)]):
            light(
                "Check " + str(i),
                loc,
                (20, -53, 120),
                (0.98, 0.98, 0.98),
                19,
                80,
                80,
                230,
            )
    if part in ("Delivery", "Supper"):
        actors["Wisp"].static_mesh_component.set_material(0,motor_exhaust())
        light(
            "East return",
            (109, 681, 224),
            (-112, 579, 104),
            (0.155, 0.36, 0.65),
            24,
            18,
            80,
            378,
        )
        light("Return grating",(-524,503,167),(-365,579,126),(.23,.57,.65),16,29,11,330)
        light("Gallery hood",(-391,639,249),(-284,566,84),(.46,.38,.27),13,51,9,284)
        for a in A.get_all_level_actors():
            if a.get_actor_label() in ("Return grating","Gallery hood"):
                a.light_component.set_volumetric_scattering_intensity(.87)
            if a.get_actor_label() in ("East return","Return grating","Gallery hood"):
                a.tags = ["Practical"]
