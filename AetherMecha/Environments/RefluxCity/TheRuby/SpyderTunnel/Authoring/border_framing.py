"""Adjust the pickup lenses and eyeline against the actual tunnel wall and beard silhouette."""
import math
import unreal as u
def apply(seq,actors):
    first=1458
    def transform(name):
        binding=next(b for b in seq.get_bindings() if str(b.get_display_name())==name)
        return binding.find_tracks_by_type(u.MovieScene3DTransformTrack)[0].get_sections()[0].get_all_channels()
    def key(ch,f,val):
        ch.add_key(u.FrameNumber(f),val,interpolation=u.MovieSceneKeyInterpolation.LINEAR)
    def ease(x):
        x=max(0.,min(1.,x));return x*x*(3-2*x)
    body=transform('Spyder | nanobot researcher')
    for i in range(0,180,2):
        key(body[5],first+i,-198+56*ease(i/45)+3*ease((i-130)/47))
    for name,level in [('09-B | amber off the enamel',10.),('09-B | return off standing water',3.)]:
        c=actors[name].light_component;c.modify();c.set_intensity(level)
        c.set_editor_property('specular_scale',.12)
    plans=[('09-B | Spyder finds the arrow',0,50,28.,lambda h:((-120+8*h,-358-5*h,156.),(120,-394,152))),
           ('09-B | asking the city',50,139,50.,lambda h:((124-3*h,-460+5*h,151.5),(79+2*h,-342,149.8))),
           ('09-B | follow the border arrow',139,180,34.,lambda h:((-73+30*h,-464+6*h,154+1*h),(154,-425+9*h,157)))]
    for name,lo,hi,lens,path in plans:
        o=actors[name];c=o.get_cine_camera_component();c.modify();c.current_focal_length=lens
        channels=transform(name)
        binding=next(b for b in seq.get_bindings() if str(b.get_display_name())==name)
        component=next(cb for cb in seq.get_bindings() if cb.get_parent()==binding)
        ss=component.find_tracks_by_type(u.MovieSceneFloatTrack)[0].get_sections()[0]
        focus=ss.get_all_channels()[0]
        for i in sorted({*range(lo,hi,2),hi-1}):
            p,a=path(ease((i-lo)/max(1,hi-lo-1)));rot=u.MathLibrary.find_look_at_rotation(u.Vector(*p),u.Vector(*a))
            for ch,val in zip(channels,(*p,0.,rot.pitch,rot.yaw,1.,1.,1.)):key(ch,first+i,float(val))
            distance=math.dist(p,a);key(focus,first+i,distance)
            if i==lo:
                o.modify();o.set_actor_location_and_rotation(u.Vector(*p),rot,False,False)
                fs=c.focus_settings;fs.manual_focus_distance=distance;c.focus_settings=fs

