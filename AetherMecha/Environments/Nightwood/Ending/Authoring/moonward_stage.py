"""Materials and shot visibility for the flowering inland meadow."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build_assets import B, E, SETS, imp, load, plain, prop, expr, custom, scalar, constant, done, params, save, u
from geography import N, RETURN

SC=B+'/Scenery/'
forms=(('Lantern flowers, spiral fronds and star rosettes','SM_MoonwardFlora',('Blade','Calyx','Lamp')),
       ('Flowering turf on the outer meadow','SM_MoonwardPastures',('Turf',)),
       ('Windflower colonies on the distant rises','SM_MoonwardColonies',('Colony',)))
def materials():
    for _,asset,_ in forms:
        imp(asset,'.fbx',vertex_colors=True)
    wave='''
    float phase=dot(P.xy,float2(.0026,.0017))-.77*T;
    float wind=sin(phase-.53*V.r)+.48*sin(.46*phase+.0018*P.y-.14*T)+.16*sin(.005*P.y-1.08*T);
    float b=V.r*(7.*wind+2.);return float3(.77*b,.63*b,-.016*b*b);'''
    palette='''
    float3 cool=lerp(float3(.12,1.15,1.05),float3(.32,.67,1.1),saturate(V.g*1.8));
    float3 petal=lerp(cool,float3(.98,.29,1.33),smoothstep(.30,.86,V.g));
    float phase=sin(.0019*P.x+.0023*P.y-.64*T);
    float air=smoothstep(1850.,25000.,distance(P,Cam));
    '''
    for key, surface, emission in (
        ('Blade',(.012,.058,.055),'petal*(.026+.72*pow(V.b,2.1))'),
        ('Calyx',(.043,.056,.099),'petal*(.075+1.44*pow(V.b,1.6))'),
        ('Lamp',(.18,.22,.20),'lerp(petal,float3(.68,.95,.81),.32)*(.85+1.63*V.b)'),
        ('Colony',(.025,.052,.068),'lerp(petal,float3(.18,.34,.43),.48)*(.18+.62*V.b)')):
        m=plain('M_Moonward'+key)
        V=expr(m,u.MaterialExpressionVertexColor);P=expr(m,u.MaterialExpressionWorldPosition);T=params(m)
        info=dict(V=V,P=P,T=T,Cam=expr(m,u.MaterialExpressionCameraPositionWS))
        prop(m,constant(m,surface),'BASE_COLOR');prop(m,scalar(m,.48),'ROUGHNESS')
        prop(m,custom(m,palette+'float3 c='+emission+'; return c*(.95+.05*phase)*lerp(1.,.28,air);',info),'EMISSIVE_COLOR')
        prop(m,custom(m,wave,dict(V=V,P=P,T=T)),'WORLD_POSITION_OFFSET');done(m)
    turf=plain('M_MoonwardTurf');turf.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    noise=(SETS/'BeachNight/Authoring/noise.ush').read_text()
    drift='''
    float2 uv=float2(dot(P.xy-float2(435,4275),float2(.891,.454)),dot(P.xy-float2(435,4275),float2(-.454,.891)));
    float2 q=uv*.00005;float basin=F.fb(q);float broad=F.fb(float2(q.x*4.+basin*2.9,q.y*1.1));
    float stripe=F.fb(float2(q.x*19.+basin*8.,q.y*4.+broad*3.));
    float blooms=smoothstep(.54,.77,stripe)*smoothstep(.42,.66,broad);
    float air=smoothstep(54000.,151000.,length(P.xy-Cam.xy));
    float3 turf=lerp(float3(.015,.043,.049),float3(.044,.088,.095),basin);
    float3 band=lerp(float3(.039,.116,.119),float3(.115,.077,.154),broad);
    return lerp(turf+band*blooms,float3(.044,.062,.083),.66*air);'''
    prop(turf,custom(turf,noise+drift,dict(P=expr(turf,u.MaterialExpressionWorldPosition),Cam=expr(turf,u.MaterialExpressionCameraPositionWS))),'EMISSIVE_COLOR');done(turf)

def install(seq):
    actors=u.get_editor_subsystem(u.EditorActorSubsystem)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    known={a.get_actor_label():a for a in actors.get_all_level_actors()}
    for label,asset,slots in forms:
        mesh=load(SC+asset)
        a=known.get(label) or actors.spawn_actor_from_object(mesh,u.Vector(0,0,0))
        a.set_actor_label(label);a.set_folder_path('Ecology/Moon meadow');a.tags=['TidalReach']
        c=a.static_mesh_component
        for i,k in enumerate(slots):c.set_material(i,load(SC+'M_Moonward'+k))
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_cast_shadow(False)
        c.set_editor_property('bounds_scale',1.09)
        # Keep the addition local to the return inland even in long-lens coastal coverage.
        b=next((b for b in seq.get_bindings() if a in seq.locate_bound_objects(b,world)),None) or seq.add_possessable(a)
        for old in b.find_tracks_by_type(u.MovieSceneVisibilityTrack): b.remove_track(old)
        s=b.add_track(u.MovieSceneVisibilityTrack).add_section();s.set_range(0,N)
        ch=s.get_all_channels()[0];ch.set_default(False);ch.add_key(u.FrameNumber(0),False);ch.add_key(u.FrameNumber(RETURN),True)

if __name__=='__main__':
    materials()
    lev=u.get_editor_subsystem(u.LevelEditorSubsystem);assert lev.load_level(B+'/L_Nightwood_TidalReach')
    seq=load(B+'/Performance/LS_TheDoor_Ending');install(seq);save(seq);assert lev.save_current_level()
    print('MOONWARD_SAVED')
