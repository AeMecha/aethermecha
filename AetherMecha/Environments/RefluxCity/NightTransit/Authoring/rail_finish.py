"""Re-use the city's masonry and plate finishes with condensation along the night line."""
def build(g):
    u,B,E,M,load,save,dream=[g[k] for k in ('u','B','E','M','load','save','dream')]
    for name,source,iron in [('Brick','M_TenementBrick',False),('Bedrock','M_CliffMasonry',False),('Steel','M_Iron',True)]:
        dst=B+'/M_NightWet'+name
        m=load(dst) if E.does_asset_exist(dst) else E.duplicate_asset(dream+'/Materials/'+source,dst)
        previous=M.get_material_property_input_node(m,u.MaterialProperty.MP_ROUGHNESS)
        if isinstance(previous,u.MaterialExpressionCustom) and 'float basin=' in previous.get_editor_property('code'):
            continue
        g['m']=m
        node,custom,prop=g['node'],g['custom'],g['prop']
        texturebase='/Game/AetherMecha/Environments/RefluxCity/JaysQuarters/Textures/T_Q_'
        tex=load(texturebase+('Iron' if iron else 'Concrete')+'Rough')
        # Keep the previous material's albedo and relief; replace the roughness
        # channel with photographed surface grain and gravity-aligned damp patches.
        inputs=dict(P=node(u.MaterialExpressionWorldPosition),N=node(u.MaterialExpressionVertexNormalWS),Grain=node(u.MaterialExpressionTextureObject,texture=tex))
        rough=custom("""
float2 st=float2(abs(N.x)>abs(N.y)?P.y:P.x,P.z);
if(abs(N.z)>.7)st=P.xy;
float micro=Texture2DSample(Grain,GrainSampler,st/155.).r;
float streak=Texture2DSample(Grain,GrainSampler,st/float2(93.,547.)+float2(.29,.63)).r;
float basin=.50+.27*sin(st.x*.011+sin(st.y*.0049))+.18*cos(st.y*.0063-st.x*.0021);
float wet=smoothstep(.28,.72,.35*basin+.65*streak+.22*max(0.,N.z));
return lerp(DRY+micro*.10, DAMP+micro*.12,wet);
""".replace('DRY','.44' if iron else '.66').replace('DAMP','.13' if iron else '.23'),inputs,1)
        prop(rough,'ROUGHNESS');M.recompile_material(m);save(m)
def dress(actor,g,materials):
    c=actor.static_mesh_component
    for key in c.get_material_slot_names():
        target=materials.get(str(key))
        if target:c.set_material(c.get_material_index(key),g['load'](g['B']+'/M_NightWet'+target))

