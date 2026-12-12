"""Photograph Jay at the working Unit 04 console and play the external-source capture in Sequencer."""
trace_cue=json.loads((S/'JayTrace/cue.json').read_text())
setup_in,setup_out=trace_cue['setup'];trace_in,trace_out=trace_cue['scene'];line_in=trace_cue['voice_start']
jay_track=animation(jay)
ansec(jay_track,repair,0,trace_in)
ansec(jay_track,load(B+'/Cast/A_Jay_PacketTrace'),trace_in,trace_out)
ansec(jay_track,repair,trace_out,peak,(trace_out/24)%repair.get_play_length())
ansec(jay_track,load(B+'/Cast/A_JayRecognition'),peak,off)
# Switch only the CRT's glass for the two service inserts. Each monitor housing uses the original dock geometry.
dock=found['Unit 04 - optical service terminal'];component=dock.static_mesh_component
trace_dock=mesh('Unit 04 | live packet monitor',component.static_mesh.get_path_name(),dock.get_actor_location().to_tuple())
trace_dock.set_actor_transform(dock.get_actor_transform(),False,True)
for i,mat in enumerate(component.get_materials()):trace_dock.static_mesh_component.set_material(i,mat)
slot=component.get_material_index('Screen')
assert slot>=0
trace_dock.static_mesh_component.set_material(slot,load(B+'/Terminal/M_Unit04_PacketGlass'))
trace_dock.set_actor_enable_collision(False)
active=[(0,False),(fault.FIRST_LOOK,True),(setup_out,False),(fault.SECOND_LOOK,True),(fault.BACK_TO_FIRE,False),(trace_in,True),(trace_out,False)]
visible(trace_dock,active);visible(dock,[(f,not value) for f,value in active])
# Frames 24 onward show the first foreign source. The new row enters on Jay's "Wait".
states={0:0.,setup_in:0.,setup_out-1:12.,fault.SECOND_LOOK:12.,fault.BACK_TO_FIRE-1:18.,trace_in:0.,line_in+24*9:17.,line_in+283:23.,line_in+291:24.,line_in+323:26.,line_in+372:29.,line_in+408:31.,trace_out:31.}
material_scalar(trace_dock,slot,'CaptureFrame',states)
# Restrict the phosphor bounce and soft side key to the actor at this desk.
jay.skeletal_mesh_component.set_lighting_channels(True,False,True)
for name,loc,target,energy,color in [
    ('Glass return',(2824,651,157),(2785,609,158),4.1,(1.,.080,.043)),
    ('Service key',(2748,663,194),(2784,612,154),8.2,(1.,.13,.060))]:
    fill=lamp('Unit 04 | '+name,loc,target,0,color,160,52)
    fill.light_component.set_lighting_channels(False,False,True)
    light={0:0.,fault.FIRST_LOOK-1:0.,fault.FIRST_LOOK:energy,setup_out-1:energy,setup_out:0.,
           fault.SECOND_LOOK-1:0.,fault.SECOND_LOOK:energy,fault.BACK_TO_FIRE-1:energy,fault.BACK_TO_FIRE:0.,
           trace_in-1:0.,trace_in:energy,trace_out-1:energy,trace_out:0.}
    float_track(fill.light_component,'Intensity','Intensity',light,fill)
# A delayed reflection links the loss of lock to the technician without changing the music.
feedback=lamp('Unit 04 | status reflection on hands',(2809,640,143),(2789,625,132),0,(1.,.19,.07),102,58)
feedback.light_component.set_lighting_channels(False,False,True)
signal={0:0.,end:0.}
for hit,strength in fault.SLIPS:
    for delta,level in ((2,0.),(4,1.),(6,.65),(10,0.)):
        signal[hit+delta]=8.8*abs(strength)*level
float_track(feedback.light_component,'Intensity','Intensity',signal,feedback)

# Let the dancer come into register between each burst, so the audience can see what is breaking.
projection=original.skeletal_mesh_component
for slot,mat in enumerate(projection.get_materials()):
    nominal=u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(mat,'Fault enabled')
    instability={0:nominal, fault.FIRST_LOOK-1:nominal,fault.FIRST_LOOK:.035,
                 fault.CONSOLE_CUT-1:.035,fault.CONSOLE_CUT:nominal,
                 fault.SECOND_LOOK-1:nominal,fault.SECOND_LOOK:.035,
                 fault.BACK_TO_FIRE-1:.035,fault.BACK_TO_FIRE:nominal}
    for hit,power in fault.SLIPS:
        for dt,amount in ((-3,.035),(0,1.),(2,1.),(5,.76),(7,.38),(9,.035)):
            instability[hit+dt]=amount
    material_scalar(original,slot,'Fault enabled',instability)
