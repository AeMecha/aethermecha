"""Import the separate water surface, ballistic flecks and jacket-bound wetting pass."""
from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_creature_performance_import.py').read_text().split("for layer in ('Bionics'")[0])
mat=make('DrainWaterFilm')
mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
mat.set_editor_property('two_sided',True)
mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
mat.set_editor_property('screen_space_reflections',True)
fr=node(u.MaterialExpressionFresnel,exponent=2.8)
out(color((.089,.143,.155)),'BASE_COLOR');out(scalar(.15),'ROUGHNESS');out(scalar(.72),'SPECULAR')
out(custom('return .145+.47*F;',{'F':fr},1),'OPACITY')
out(custom('return float3(.014,.026,.031)*(.18+1.8*F);',{'F':fr}),'EMISSIVE_COLOR')
M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
for name in ('WaterFan','WaterWake'):ingest('GC_LockNine_'+name,20,[mat])
for name,rgb,rough in [('CabFlecks',(.020,.00044,.0025),.42),('WetHarness',(.025,.00056,.0028),.44)]:
    mat=make(name);mat.set_editor_property('two_sided',True)
    if name=='WetHarness':
        mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        mat.set_editor_property('translucency_lighting_mode',u.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        out(scalar(.91),'OPACITY')
    out(color(rgb),'BASE_COLOR');out(scalar(rough),'ROUGHNESS');out(scalar(.075),'SPECULAR')
    M.set_material_usage(mat,u.MaterialUsage.MATUSAGE_GEOMETRY_CACHE);save(mat)
    for suffix in (('',) if name=='CabFlecks' else ('0','1')):
        ingest('GC_LockNine_'+name+suffix,23,[mat])

