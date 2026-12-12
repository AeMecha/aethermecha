"""Stage radial contact dust, a rolling plume behind the animal and falling grit."""
import math,random
import unreal as u

def install(foundation,actor,motion,vis,fx,folder,start,end,center,first):
    stop=end
    tag='shoulder landing ' if first else ''
    x,y=center
    fx(tag+'ceiling shedding over the impact','GC_LockNine_CeilingSediment',start,end,(x,y,0.))
    if first:
        fx(tag+'floor fragments','GC_LockNine_DeckGrit',start,end,(x,y,0.),31,(.85,.85,.8))
    plane=u.load_asset('/Engine/BasicShapes/Plane.Plane')
    powder=u.load_asset(folder+'M_Rail_ConcretePowder')
    assert plane and powder
    rng=random.Random(3956 if not first else 5012)
    for j in range(31):
        obj,b=actor(tag+'impact concrete powder %02d'%j,u.StaticMeshActor,foundation)
        c=obj.static_mesh_component;c.set_static_mesh(plane);c.set_material(0,powder);c.set_cast_shadow(False)
        # Effects should only appear in their own performance, including when
        # the older crowd performance is staged separately in the same level.
        obj.set_actor_hidden_in_game(True)
        c.set_default_custom_primitive_data_float(0,rng.uniform(.18,8.))
        plume=j>=18
        angle=2*math.pi*j/18+rng.uniform(-.14,.14)
        reach=rng.uniform(68,156) if not plume else rng.uniform(17,62)
        height=rng.uniform(19,34) if not plume else rng.uniform(49,99)
        delay=rng.choice((0,0,1,1,2))+(1 if plume else 0)
        along=rng.uniform(.75,1.4) if not plume else rng.uniform(.51,.97)
        up=rng.uniform(.30,.53) if not plume else rng.uniform(.77,1.23)
        # Lay the tallest billows on the far side of the shell so the twitching
        # foot and foreclaws still silhouette against them.
        if plume:angle=rng.uniform(.15,2.95)
        heading=(.91,.41) if first else (.58,.81)
        R=u.MathLibrary.make_rot_from_xy(u.Vector(*heading,0.),u.Vector(0,0,1))
        rows=[];tilt=rng.uniform(-10,10);speed=rng.uniform(4.1,6.5)
        for f in range(start+delay,stop+1):
            sec=(f-start-delay)/24.
            travel=1-math.exp(-speed*sec);span=reach*travel
            h=7+height*travel+(13*sec if plume else 0);size=.10+1.32*travel
            rows.append((f,(x+math.cos(angle)*span,y+math.sin(angle)*span,h,
                          R.roll,R.pitch,R.yaw+tilt,along*size,up*size,1.)))
        motion(b,rows);vis(b,[(0,False),(start+delay,True),(stop,False)])

