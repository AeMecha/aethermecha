"""Blender inspection of the production starboard shin, in its local joint frame."""

import bpy, bmesh, json, os
from pathlib import Path
from mathutils import Vector, Matrix

root = Path(__file__).resolve().parent
out = root.parents[1] / "Renders/Research/EX47E_Shin"
out.mkdir(exist_ok=True, parents=True)
scene = bpy.context.scene


def original():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = (
        root.parents[1]
        / "Environments/RefluxCity/OpeningDream/Source/EX47E_Industrial/EX47E_Industrial.blend"
    )
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = ["ShinStarboard"]
    ob = dst.objects[0]
    bpy.context.collection.objects.link(ob)
    ob.animation_data_clear()
    ob.parent = None
    for constraint in list(ob.constraints):
        ob.constraints.remove(constraint)
    ob.matrix_world = Matrix.Identity(4)
    return ob


def inspection(ob, tag, wire_source=None):
    sc = bpy.context.scene
    deps = bpy.context.evaluated_depsgraph_get()
    evaluated = bpy.data.meshes.new_from_object(ob.evaluated_get(deps))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = ob.data.uv_layers[0]
    coords = [l.uv.copy() for l in uv.data]
    boundaries = sum(e.is_boundary for e in bm.edges)
    nonmanifold = sum(not e.is_manifold for e in bm.edges)
    bm.normal_update()
    inconsistent = sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
    evaluated.calc_loop_triangles()
    info = {
        "base_vertices": len(ob.data.vertices),
        "base_faces": len(ob.data.polygons),
        "render_triangles": len(evaluated.loop_triangles),
        "uv_layers": [l.name for l in ob.data.uv_layers],
        "uv_range": [[min(c[k] for c in coords), max(c[k] for c in coords)] for k in (0, 1)],
        "boundary_edges": boundaries,
        "nonmanifold_edges": nonmanifold,
        "winding_disagreements": inconsistent,
        "bounds_m": [
            [min(v.co[k] for v in evaluated.vertices), max(v.co[k] for v in evaluated.vertices)]
            for k in range(3)
        ],
        "modifiers": [m.type for m in ob.modifiers],
    }
    (out / (tag + "_geometry.json")).write_text(json.dumps(info, indent=2))
    bm.free()
    sc.render.engine = "BLENDER_WORKBENCH"
    s = sc.display.shading
    s.light = "STUDIO"
    s.color_type = "MATERIAL"
    s.show_shadows = True
    s.show_cavity = True
    s.cavity_type = "WORLD"
    s.show_specular_highlight = True
    s.background_type = "WORLD"
    sc.world = bpy.data.worlds.new("Inspection grey")
    sc.world.color = (0.075, 0.082, 0.09)
    camera = bpy.data.objects.new("Inspection", bpy.data.cameras.new("Inspection"))
    sc.collection.objects.link(camera)
    focus = Vector((0, 0, -0.43))
    camera.location = focus + Vector((1.60, 3.0, 0.70))
    camera.rotation_euler = (focus - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    camera.data.ortho_scale = 1.53
    sc.camera = camera
    sc.render.resolution_x = 900
    sc.render.resolution_y = 1000
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"

    def snap(mode):
        sc.render.filepath = str(out / (tag + "_" + mode + ".png"))
        bpy.ops.render.render(write_still=True)

    snap("Solid")
    s.color_type = "SINGLE"
    s.single_color = (0.5, 0.51, 0.52)
    snap("Clay")
    s.color_type = "MATERIAL"
    # Draw the actual polygon cage, without triangulating its quads for the overlay.
    cage = bpy.data.objects.new("Editable edges", (wire_source or ob.data).copy())
    sc.collection.objects.link(cage)
    ink = bpy.data.materials.new("Technical ink")
    ink.diffuse_color = (0.008, 0.013, 0.017, 1)
    clay = bpy.data.materials.new("Wire underlay")
    clay.diffuse_color = (0.61, 0.63, 0.67, 1)
    for slot in ob.material_slots:
        slot.link = "OBJECT"
        slot.material = clay
    for slot in cage.material_slots:
        slot.link = "OBJECT"
        slot.material = ink
    mod = cage.modifiers.new("Cage", "WIREFRAME")
    mod.thickness = 0.0018
    mod.offset = 1.0
    mod.use_even_offset = False
    snap("Wire")


if __name__ == "__main__":
    inspection(original(), "Original")
