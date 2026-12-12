"""Give each dancer an independent blink track through the whole edit."""
blink_actor=spawn(u.RubyEyelidCue,'Dance floor | independent eyelid performances',(0,0,0),folder='Performers')
blink_parts=[];blink_report={}
for performer in sorted(A.get_all_level_actors(),key=lambda a:a.get_actor_label()):
 label=performer.get_actor_label()
 if not label.startswith(('Floor dancer','Hologram - Unit','Gallery patron','DJ - house')):continue
 comp=performer.skeletal_mesh_component
 target=load(B+'/Cast/Eyelids/'+comp.skeletal_mesh_asset.get_name())
 comp.set_skeletal_mesh_asset(target)
 comp.set_forced_lod(1)
 rng=random.Random('Ruby eyelids / '+label);onsets=[];at=rng.uniform(.6,4.5)
 while at<off/24:
  onsets.append(round(at,4));at+=rng.uniform(2.8,6.4)
  if rng.random()<.058:
   onsets.append(round(at,4));at+=rng.uniform(.35,.52)
 part=u.RubyEyelidPart();duration=rng.uniform(.175,.248)
 part.set_editor_property('performer',performer);part.set_editor_property('onsets',onsets);part.set_editor_property('duration',duration)
 blink_parts.append(part)
 blink_report[label]={'duration':duration,'onsets':onsets}
blink_actor.set_editor_property('cast',blink_parts)
float_track(blink_actor,'PerformanceSeconds','PerformanceSeconds',{0:0,end:end/24})
(S/'blink_performance.json').write_text(json.dumps(blink_report))
