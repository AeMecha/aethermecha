def optics(actors):
    for who in ["Jay", "Ryder"]:
        sk = actors[who].skeletal_mesh_component
        for j, slot in enumerate(sk.skeletal_mesh_asset.materials):
            label = str(slot.material_slot_name)
            n = label.split("_")[-1]
            old = sk.get_material(j)
            if n in (
                "Iris",
                "Face",
                "Catchlight",
                "Fade",
                "CropFiber",
                "Skin",
                "Sclera",
            ):
                print("PORTRAIT", label, old.get_name())
            if who=="Ryder" and n=="Lens":
                print("LENS_SOURCE",old.get_path_name())
                glass=G+"/MI_ServiceAmber"
                if not E.does_asset_exist(glass):
                    amber=b.dup(old.get_path_name(),glass)
                    for key,value in [("OpticalDensity",.244),("Specular",.225),("Roughness",.165)]:
                        M.set_material_instance_scalar_parameter_value(amber,key,value)
                    M.set_material_instance_vector_parameter_value(amber,"Tint",u.LinearColor(2.02,.55,.108,1))
                    M.update_material_instance(amber)
                    save(amber)
                sk.set_material(j,load(glass))
            tone = (
                {"Skin": (.89,.728,.712), "Iris": (0.88, 0.98, 1.11), "Catchlight": (0.81, 0.91, 1.0)}
                if who == "Jay"
                else {
                    "Fade": (2.49, 2.02, 1.65),
                    "CropFiber": (3.48, 2.76, 2.04),
                    "Face": (.921,.836,.812),
                    "Skin": (.922,.719,.714),
                }
            ).get(n)
            if not tone or not isinstance(old, u.MaterialInstanceConstant):
                continue
            target = G + "/MI_Meridian_" + label
            if not E.does_asset_exist(target):
                inst = b.dup(old.get_path_name(), target)
                M.set_material_instance_vector_parameter_value(
                    inst, "Tint", u.LinearColor(*tone, 1)
                )
                if n=="Skin":
                    path=G+"/M_Hands"
                    if not E.does_asset_exist(path):
                        clay=b.dup(old.get_editor_property("parent").get_path_name(),path)
                        M.get_material_property_input_node(clay,P.MP_OPACITY).r=.985
                        M.get_material_property_input_node(clay,P.MP_SPECULAR).r=.163
                        M.get_material_property_input_node(clay,P.MP_ROUGHNESS).set_editor_property("code","return .77-.092*smoothstep(.014,.60,A.r)+.03*(1.-A.b);")
                        M.recompile_material(clay)
                        save(clay)
                    M.set_material_instance_parent(inst,load(path))
                if n in ("Fade", "CropFiber"):
                    M.set_material_instance_scalar_parameter_value(
                        inst, "Roughness", 0.77
                    )
                    M.set_material_instance_scalar_parameter_value(
                        inst, "Specular", 0.098
                    )
                M.update_material_instance(inst)
                save(inst)
            if n in ("Fade","CropFiber","Skin","Face"):
                inst=load(target)
                if n=="Skin":
                    # Reconcile the exposed forearm with the cooler face texture.
                    tone=(.819,.603,.56) if who=="Ryder" else (.87,.71,.687)
                if n=="CropFiber":tone=(3.21,2.52,1.96)
                if n=="Fade":tone=(2.77,2.25,1.77)
                M.set_material_instance_vector_parameter_value(inst,"Tint",u.LinearColor(*tone,1))
                M.update_material_instance(inst)
                save(inst)
            sk.set_material(j, load(target))


def deck_modes(actors):
    finishes.HERE = home
    finishes.MF = G
    for name in screens[2:]:
        if not E.does_asset_exist(G + "/M_" + name):
            tx = finishes.texture("T_" + name)
            m = asset("M_" + name, u.Material, u.MaterialFactoryNew)
            finishes.clear(m)
            sampler = b.expr(
                m, u.MaterialExpressionTextureSample, -680, -99, texture=tx
            )
            node = b.custom(
                m, "return pow(max(0.,rgb),.94)*1.44;", b.RGB, -390, 10, rgb=sampler
            )
            assert M.connect_material_property(node, "", b.PROP.MP_EMISSIVE_COLOR)
            assert M.connect_material_property(
                b.expr(m, u.MaterialExpressionConstant, -260, 252, r=0.29),
                "",
                b.PROP.MP_ROUGHNESS,
            )
            M.recompile_material(m)
            save(m)
        a = A.duplicate_actor(actors["Console"])
        a.set_actor_label(name)
        a.tags = ["Practical"]
        a.static_mesh_component.set_material(0, load(G + "/M_" + name))
        actors[name] = a
