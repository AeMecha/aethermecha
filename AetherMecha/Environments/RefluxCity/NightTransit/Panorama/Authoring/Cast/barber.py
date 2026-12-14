"""Grade Ryder's undercoat over a narrow strip of his cheek UVs. The rigged strands remain sharp."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from stagekit import *


def feather():
    mat = load(G + "/M_Cast_Skin")
    existing = M.get_material_property_input_node(mat, b.PROP.MP_BASE_COLOR)
    body = existing.get_editor_property("code")
    if "float cheekline" in body:
        print("WARMTH_READY undercoat")
        return
    coord = b.expr(mat, u.MaterialExpressionTextureCoordinate, -1140, 700)
    pins = list(existing.get_editor_property("inputs"))
    uv = u.CustomInput()
    uv.set_editor_property("input_name", "PortraitUV")
    pins.append(uv)
    existing.set_editor_property("inputs", pins)
    assert M.connect_material_expressions(coord, "", existing, "PortraitUV")
    code = (
        body.split("return Tint")[0]
        + """
    // This boundary belongs to Ryder's face chart. Fall back to the existing base at the lip and at the ears.
    float u0=abs(PortraitUV.x-.50);
    float cheekline=max(.601+.005*smoothstep(.27,.35,u0),.709-.88*(u0-.112));
    float distanceY=PortraitUV.y-cheekline;
    float w=Stubble*smoothstep(.102,.146,u0)*(1.-smoothstep(.34,.395,u0))*(1.-smoothstep(.022,.041,abs(distanceY)));
    float t=smoothstep(-.029,.022,distanceY);
    float3 shade=lerp(float3(.57,.304,.206),float3(.07,.034,.023),t);
    float speckle=frac(52.982*frac(dot(floor(PortraitUV*1600.),float2(.06711056,.00583715))));
    shade*=1.-.34*smoothstep(.54,.99,speckle)*sin(3.14159*t);
    return Tint*lerp(under,shade,w*.9);
    """
    )
    existing.set_editor_property("code", code)
    M.recompile_material(mat)
    b.save(mat)
    print("WARMTH_READY undercoat")


feather()
