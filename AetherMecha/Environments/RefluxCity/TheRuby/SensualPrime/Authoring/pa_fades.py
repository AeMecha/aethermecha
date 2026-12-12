"""Ease the front-of-house and lighting desk cues in display frames."""
def dissolve(start, stop, low, high):
    values = {}
    for frame in [*range(start, stop, 4), stop]:
        t = (frame - start) / (stop - start)
        values[frame] = low + (high-low)*t*t*(3.-2.*t)
    return values

def material_scalar(actor, slot, parameter, values):
    component = actor.get_component_by_class(u.MeshComponent)
    binding = bind(component)
    binding.set_parent(bind(actor))
    track = binding.add_track(u.MovieSceneComponentMaterialTrack)
    info = u.ComponentMaterialInfo()
    info.material_type = u.ComponentMaterialType.INDEXED_MATERIAL
    info.material_slot_index = slot
    info.material_slot_name = component.get_material_slot_names()[slot]
    track.set_material_info(info)
    section = sec(track, 0, end)
    param = u.MaterialParameterInfo()
    param.name = parameter
    ticks = seq.get_tick_resolution()
    for frame, value in sorted(values.items()):
        time = u.FrameNumber(round(frame*ticks.numerator/(24*ticks.denominator)))
        section.add_scalar_parameter_key(param,time,value,'','',u.MovieSceneKeyInterpolation.LINEAR)

black_in = (voice_in, voice_in+106)
red_in = (title, title+148)
