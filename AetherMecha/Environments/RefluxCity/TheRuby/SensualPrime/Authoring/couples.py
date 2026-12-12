"""Schedule the projector dances and cut an upright capture into selected kick phrases."""
layout=json.loads((S/'HouseMotion/cast_fire_layout.json').read_text())
old_layout=json.loads((S/'ApprovedBookends/pairs.json').read_text())
middle=(voice_out,json.loads((S/'ApprovedBookends/shots.json').read_text())[1]['start'])
cast_data=json.loads((S/'floor_cast.json').read_text())
duos={}
# Use the very same section boundaries and play rates as the forest dancer.
forest_grid=[song]+[f for f in tl['beats'] if f>song]
fire_bounds=forest_grid[::16]+[off]
kick_hits={}
kick_cues=[]
drop=min(tl['kicks'],key=lambda p:abs(p[0]-(song+72.89*24)))[0]
for b,e in zip(fire_bounds,fire_bounds[1:]):
 if b>=middle[1] or e>middle[1] or e<=drop or e-b<145 or b<trace_cue['scene'][1] and e>trace_cue['scene'][0]:continue
 strong=[(f,v) for f,v in tl['kicks'] if b<f<e and v>=.82]
 target=b+(e-b)*83/192
 choices=[f for f,v in strong if abs(f-target)<17]
 if len(strong)>=3 and choices:kick_hits[b]=min(choices,key=lambda f:abs(f-target))
for j,pair in enumerate(layout):
 for i,d in enumerate(pair):
  label=d['actor'];sc=d['scale']
  if label in found:actor=found[label]
  else:
   source=found[d['source_actor']];component=source.skeletal_mesh_component
   actor=skel(label,component.skeletal_mesh_asset.get_path_name(),(d['x'],d['y'],d['z']),d['yaw'],sc)
   for slot,mat in enumerate(component.get_materials()):
    if mat:actor.skeletal_mesh_component.set_material(slot,mat)
  cast_data[label]=dict(cast_data[d['source_actor']],scale=sc)
  actor.set_actor_location_and_rotation(V(d['x'],d['y'],d['z']),R(yaw=d['yaw']),False,True)
  if j<len(old_layout):
   old=old_layout[j][i];assert old['actor']==label
   channels=sec(bind(actor).add_track(u.MovieScene3DTransformTrack),0,end).get_all_channels()
   for channel in channels[6:]:channel.set_default(sc)
   old_pose=[old['x'],old['y'],4.5,0.,0.,old['yaw']]
   new_pose=[d['x'],d['y'],d['z'],0.,0.,d['yaw']]
   for f,pose in [(0,old_pose),(middle[0],new_pose),(middle[1],old_pose)]:
    for channel,value in zip(channels,pose):key(channel,f,value,True)
  else:visible(actor,[(0,False),(middle[0],True),(middle[1],False)])
  track=animation(actor)
  take=load(B+'/Cast/'+d['clip']);length=take.get_play_length()
  # Featured couples match her phase; other couples enter on whole beats of the same phrase.
  phase=d['phase_beats']*length/16.
  accent=load(B+'/Cast/'+d['kick_clip']) if d.get('kick_clip') else None
  initial_rate=length*24/(fire_bounds[1]-song)
  ansec(track,take,0,song,(phase-song*initial_rate/24)%length,initial_rate)
  for b,e in zip(fire_bounds,fire_bounds[1:]):
   speed=round(length*24)/(e-b) if e-b>=145 else 1.
   hit=kick_hits.get(b)
   if accent and hit and (hit==drop or (j+fire_bounds.index(b))%3!=1):
    ansec(track,accent,b,hit,0.,83/(hit-b))
    ansec(track,accent,hit,e,83/24.,109/(e-hit))
    kick_cues.append([label,b,hit,e])
   else:ansec(track,take,b,e,phase,speed)
  duos[label]=j
(S/'hologram_kick_cues.json').write_text(json.dumps(kick_cues,indent=2))
(S/'kick_throws.json').write_text('[]')
(S/'couples.json').write_text(json.dumps(layout,indent=2))
for j in 'ABC':found['House image screen '+j].static_mesh_component.set_material(2,load(B+'/SignalWall/MI_SensualPrime_'+j))
