from pathlib import Path
import unreal as u
here=Path(__file__).resolve().parent
exec((here/'relief_overrun_import.py').read_text().split("tex=imp(")[0])
mat=make('SurfaceFilm');mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT);mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);mat.set_editor_property('two_sided',True)
clock=asset('MPC_LockNineAtmosphere');tm=node(u.MaterialExpressionCollectionParameter,collection=clock,parameter_name='FilmSeconds')
op=custom('float l=sin(UV.y*817.+3.*sin(UV.x*62.+T*.54)+1.6*sin(UV.x*45.-UV.y*16.));float v=.07+.22*pow(saturate(l),11.)*(.4+.6*sin(UV.x*19.+UV.y*52.)*sin(UV.x*19.+UV.y*52.)); return v;',{'UV':node(u.MaterialExpressionTextureCoordinate),'T':tm},1)
out(op,'OPACITY');out(color((.09,.16,.205)),'EMISSIVE_COLOR');save(mat)
print('EX47 SUCCESS')
