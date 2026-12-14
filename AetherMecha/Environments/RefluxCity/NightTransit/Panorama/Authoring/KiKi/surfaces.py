"""Shot-local face chart, optical accents, and light brown close crop."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *

P = b.PROP


def port(m, k=P.MP_BASE_COLOR):
    return M.get_material_property_input_node(m, k)


def update(m):
    M.recompile_material(m)
    b.save(m)


def master(name, code):
    m = b.dup(PRE + "/M_Cast_" + name, G + "/M_Portrait_" + name)
    port(m).set_editor_property("code", code)
    port(m, P.MP_SPECULAR).r = 0.195 if name == "Skin" else 0.34
    if name == "Iris":
        port(m, P.MP_ROUGHNESS).r = 0.268
    update(m)
    return m


skin = master(
    "Skin",
    """
float d=abs(PortraitUV.x-.5);
float h=PortraitUV.y;
float hair=Stubble*(1.-smoothstep(.11,.29,Albedo.r));
float side=max(.60+.009*smoothstep(.27,.36,d),.71-.87*(d-.11));
float w=Stubble*smoothstep(.104,.152,d)*(1.-smoothstep(.325,.387,d))*(1.-smoothstep(.023,.050,abs(h-side)));
float t=smoothstep(-.024,.024,h-side);
float3 shade=lerp(float3(.57,.315,.208),float3(.116,.061,.037),t);
float3 brown=lerp(float3(.095,.045,.024),float3(.194,.105,.053),1.-smoothstep(.39,.567,h));
float3 base=lerp(Albedo,Albedo*.52+float3(.302,.155,.109),.81*Stubble*smoothstep(.29,.49,Albedo.r));
base=lerp(base,brown*.72+.61*Albedo,hair);
base=lerp(base,shade,w*.87);
float rose=(1.-smoothstep(.044,.090,d))*(1.-smoothstep(.002,.021,abs(h-.758)));
float cheek=exp(-pow(abs(d-.176)*11.,2.)-pow(abs(h-.593)*18.,2.));
base*=lerp(float3(1,1,1),float3(.91,.67,.71),rose);
return Tint*base*lerp(float3(1,1,1),float3(1.02,.914,.915),cheek);
""",
)
iris = master(
    "Iris",
    """
float2 p=float2(frac(Coord.x*2.)-.5,Coord.y-.50);
float under=smoothstep(.245,.685,Coord.y);
float rim=smoothstep(.182,.246,length(p));
float3 ink=Ink*Tint*(.53+1.21*under)*(1.-rim*.30);
float crescent=exp(-pow(abs(length(p)-.165)*31.,2.))*smoothstep(.025,.13,p.y);
return ink+float3(.028,.026,.021)*crescent;
""",
)
hair = b.dup(PRE + "/M_CapFibers", G + "/M_CapFibers")
for node in M.get_inputs_for_material_expression(hair, port(hair, P.MP_ROUGHNESS)):
    if isinstance(node, u.MaterialExpressionConstant):
        node.r = (
            0.49
            if node.get_editor_property("material_expression_editor_y") < 280
            else 0.656
        )
port(hair, P.MP_SPECULAR).r = 0.026
update(hair)


def grade(n):
    mesh = load(G + "/SK_" + n + "_KiKi")
    old = load(PRE + "/SK_" + n + "_Cast")
    palette = {str(s.material_slot_name): s.material_interface for s in old.materials}
    slots = list(mesh.materials)
    for s in slots:
        k = str(s.material_slot_name)
        part = k.split("_")[-1]
        parent = None
        ry = n == "Ryder"
        if part == "Face":
            parent = skin
            tint = (0.91, 0.862, 0.821) if ry else (0.805, 0.751, 0.757)
            controls = {}
        elif part == "Iris":
            parent = iris
            tint = (1.47, 1.29, 1.11) if ry else (1.05, 1.12, 1.25)
            controls = {}
        else:
            specs = {
                "Fade": ((3.85, 3.15, 2.66), 0.714, 0.18),
                "CropFiber": ((7.18, 6.15, 4.75), 0.65, 0.27),
                "BeardFiber": ((3.68, 3.21, 2.49), 0.695, 0.218),
                "Brows": ((2.32, 1.66, 1.24), 0.72, 0.18),
                "Catchlight": ((1.5, 1.54, 1.6), 0.29, 0.31),
                "Mouth": ((0.39, 0.283, 0.235), 0.7, 0.136),
                "Sclera": ((0.78, 0.812, 0.84), 0.39, 0.29),
                "Lens": ((1.0, 0.916, 0.78), 0.162, 0.074),
            }
            if part not in specs or (part == "Brows" and not ry):
                continue
            tint, r, spec = specs[part]
            controls = dict(Roughness=r, Specular=spec)
            if part == "Lens":
                controls.update(OpticalDensity=0.102)
        v = b.dup(palette[k].get_path_name(), G + "/MI_KiKi_" + k)
        if parent:
            M.set_material_instance_parent(v, parent)
        M.set_material_instance_vector_parameter_value(
            v, "Tint", u.LinearColor(*tint, 1)
        )
        for param, value in controls.items():
            M.set_material_instance_scalar_parameter_value(v, param, value)
        M.update_material_instance(v)
        b.save(v)
        s.material_interface = v
    mesh.materials = slots
    b.save(mesh)


for n in SEATS:
    grade(n)
seq, actors = c.clone(PRE, "Study", "Study", "Study")
for n in SEATS:
    sk = actors[n].skeletal_mesh_component
    sk.set_skeletal_mesh_asset(load(G + "/SK_" + n + "_KiKi"))
    sk.set_editor_property("override_materials", [])
    sk.set_forced_lod(1)
actors["Jay fibers"].get_component_by_class(u.GroomComponent).set_material(0, hair)
setup("Study", "Proof", 0, 6, 704, 2)
setup("Study", "FacePath", 0, 6, 1280, 12)
c.save(seq)
