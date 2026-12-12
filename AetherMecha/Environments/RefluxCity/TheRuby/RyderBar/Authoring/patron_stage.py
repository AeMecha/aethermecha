"""Seat the existing Harlan and Ivo performances at their original rail marks."""
import math,json,unreal as u
def stage(g):
    S,B,actors,seq,base,spawn,bind,sec,key,load,visible,motion,floating,end,first,xr=[g[n] for n in ('S','B','A','seq','base','spawn','bind','sec','key','load','visible','motion','floating','end','first','xr')]
    V=u.Vector;world={o.get_actor_label():o for o in actors.get_all_level_actors()};parent={str(b.get_display_name()):b for b in base.get_bindings()}
    for role,name,miner in [('Smoker','Miner 06 - Harlan','Harlan'),('Beer','Miner 05 - Ivo','Ivo')]:
        o=world[name];an=load(B+'/Performance/A_'+miner+'_AtTheRail')
        track=bind(o).add_track(u.MovieSceneSkeletalAnimationTrack);s=sec(track);p=s.params;p.animation=an;s.params=p
        for t in parent[name].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack):
            for section in t.get_sections():
                a,b=section.get_start_frame(),section.get_end_frame()
                if a>=first+end or b<=first:continue
                ch=section.get_all_channels()[0]
                for f,v in [(max(a,first)-1,1.),(max(a,first),0.),(min(b,first+end)-1,0.),(min(b,first+end),1.)]:
                    if a<=f<b:ch.add_key(u.FrameNumber(f),v,interpolation=u.MovieSceneKeyInterpolation.CONSTANT)
        samples=json.loads((S/(role+'_Prop.json')).read_text())
        positions=[(p['base'][0]-xr,*p['base'][1:]) for p in samples];rots=[]
        for p in samples:
            x,y,z=p['axis'];pitch=-math.degrees(math.acos(min(1,max(-1,z))));yaw=math.degrees(math.atan2(y,x))
            rots.append((0,pitch,yaw))
        for n,mesh in ([('Harlan | rolled tobacco','Cigarette'),('Harlan | live ash','Ember')] if role=='Smoker' else [('Ivo | amber house lager','Pint')]):
            obj=spawn(u.StaticMeshActor,n,samples[0]['base']);c=obj.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(load(B+'/Patrons/SM_Rail_'+mesh));obj.set_actor_enable_collision(False);visible(obj)
            sizes=[]
            for p in samples:
                k=p['scale'];rad=.78+.28*p['glow'] if mesh=='Ember' else 1.
                sizes.append((k*rad,k*rad,k*(9.05/7.1 if role=='Smoker' else 1.)))
            motion(obj,positions,rots,sizes)
        if role=='Smoker':
            # A separate oxidizing face keeps the glow visible from the lengthwise camera angle.
            burn=spawn(u.StaticMeshActor,'Harlan | exposed coal at the tip',samples[0]['tip'])
            burn.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE);burn.static_mesh_component.set_static_mesh(load('/Engine/BasicShapes/Sphere'))
            burn.static_mesh_component.set_material(0,load(B+'/Patrons/M_Rail_Ember'));burn.set_actor_enable_collision(False);visible(burn)
            points=[(p['tip'][0]-xr,*p['tip'][1:]) for p in samples]
            motion(burn,points,rots,[(.008+.004*p['glow'],.008+.004*p['glow'],.006+.0025*p['glow']) for p in samples])
            coals=spawn(u.PointLight,'Cigarette | glow on fingertips',samples[0]['tip']);c=coals.light_component;c.set_mobility(u.ComponentMobility.MOVABLE)
            c.set_editor_property('intensity_units',u.LightUnits.CANDELAS);c.set_intensity(0);c.set_light_color(u.LinearColor(1,.13,.024,1));c.set_attenuation_radius(17);c.set_source_radius(.43);c.set_cast_shadows(False);c.set_volumetric_scattering_intensity(0)
            floating(c,coals,'Intensity','Intensity',[(f,.003+.10*p['glow']**2) for f,p in enumerate(samples)])
            motion(coals,[(p['tip'][0]-xr,*p['tip'][1:]) for p in samples])
            ob=spawn(u.GeometryCacheActor,'Harlan | curling cigarette smoke',samples[0]['tip']);co=ob.get_geometry_cache_component();co.set_mobility(u.ComponentMobility.MOVABLE);co.set_cast_shadow(False)
            cache=load(B+'/Patrons/GC_Rail_Smoke');co.set_geometry_cache(cache);co.set_material(0,load(B+'/Patrons/M_Rail_Air'));visible(ob)
            clip=sec(bind(ob).add_track(u.MovieSceneGeometryCacheTrack));pa=clip.params;pa.geometry_cache_asset=cache;clip.params=pa
