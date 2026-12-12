"""Verify the release map, original cast, native edit boundaries and saved bindings after reopening."""
import unreal as u,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from relief_cues import TOTAL,WARNING,BLAST,SHELTER,SHOTS,CHARGE_FRAME,DISCHARGE_FRAME,IMPACTS,PREDATORS,rounds,ROTARY
from relief_traffic import GROUND,WALL
from relief_sweep_contacts import contacts
from relief_blocking import path_table
from relief_cues import LAST_COVER,fallen_contact
from relief_story_edit import LENGTH,EDIT,INTERCUTS
import json
strike_frames=contacts(path_table())[0]
crowd=json.loads((Path(__file__).resolve().parents[1]/'Source/Relief/WarningPaths.json').read_text())
assert set(strike_frames)=={0,1,4,29},strike_frames
assert crowd['min_clearance_cm']>4 and len(crowd['size'])>=55
from relief_cues import FEEDERS,CASUALTIES
from relief_descent import END,OFFSETS
from relief_crowd_roles import roles,cast_mesh,cast_take
from relief_vroid_cast import evac_mesh,RESIDENT,guard_mesh,watch_take
C='/Game/AetherMecha/Cinematics/RefluxCity';B=C+'/SpyderEscape';E=u.EditorAssetLibrary;L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
for mp,path in [(B+'/L_Reflux_PumpExchange',B+'/Edit/LS_Reflux_HoldLine'),(C+'/SensualPrime/L_TheRuby_SensualPrime',B+'/Edit/LS_Reflux_HoldLine_OnSet')]:
 assert L.load_level(mp);wrapper=E.load_asset(path);assert wrapper.get_playback_end()==LENGTH
 suffix='_OnSet' if mp.endswith('SensualPrime') else ''
 s=E.load_asset(B+'/Edit/LS_Reflux_HoldLine_Performance'+suffix);inserts=E.load_asset(B+'/Edit/LS_Reflux_HoldLine_Intercuts'+suffix)
 sections=sorted(wrapper.find_tracks_by_type(u.MovieSceneCinematicShotTrack)[0].get_sections(),key=lambda s:s.get_start_frame())
 assert len(sections)==len(EDIT)
 for sec,(name,a,z,p) in zip(sections,EDIT):
  assert sec.get_sequence()==(s if name=='Performance' else inserts) and (sec.get_start_frame(),sec.get_end_frame(),sec.parameters.start_frame_offset.value)==(p,p+z-a,a*1000)
 gallery=sorted((t.get_start_frame(),t.get_end_frame()) for t in inserts.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections());assert gallery==[(a,b) for a,b,_ in INTERCUTS]
 assert s.get_playback_end()==TOTAL;world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
 cuts=sorted((section.get_start_frame(),section.get_end_frame()) for section in s.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections())
 assert cuts==[(row[0],row[1]) for row in SHOTS],cuts
 assert cuts[0][0]==0 and cuts[-1][1]==TOTAL and all(l[1]==r[0] for l,r in zip(cuts,cuts[1:]))
 audio=s.find_tracks_by_type(u.MovieSceneAudioTrack)
 timings={n:(0,TOTAL,TOTAL/24) for n in ('Exchange','Pack','Panic','Fire','Rotary','Radio','Distress','Score','Overheat','Reactor')}
 timings['Charge']=(CHARGE_FRAME,DISCHARGE_FRAME+1,4.880);timings['Discharge']=(DISCHARGE_FRAME,DISCHARGE_FRAME+72,3.)
 assert len(audio)==len(timings)
 for tr in audio:
  sec=tr.get_sections()[0];wav=sec.get_sound();key=wav.get_name().removeprefix('SW_Line_');lo,hi,dur=timings.pop(key)
  assert (sec.get_start_frame(),sec.get_end_frame())==(lo,hi) and abs(dur-wav.duration)<.004,(key,wav.duration)
 prev=E.load_asset(B+'/Edit/LS_Spyder_PumpRun'+('_OnSet' if mp.endswith('SensualPrime') else ''))
 assert all(str(tr.get_display_name())!='Lock Nine | command prelap' for tr in prev.find_tracks_by_type(u.MovieSceneAudioTrack))
 root=[b for b in s.get_bindings() if not b.get_parent().is_valid()]
 bad=[str(b.get_display_name()) for b in root if not s.locate_bound_objects(b,world)]
 assert not bad,bad[:10]
 for b in root:
  tracks=b.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)
  if not tracks:continue
  actor=s.locate_bound_objects(b,world)[0];sk=actor.skeletal_mesh_component.skeletal_mesh_asset.skeleton
  for tr in tracks:
   for section in tr.get_sections():assert section.params.animation.get_skeleton()==sk,b.get_display_name()

 actors=[ob for ob in A.get_all_level_actors() if 'PumpExchangeLine' in [str(t) for t in ob.tags]]
 for word,count in [('Night shift ',22),('municipal rescue',6),('graphite field conversion',2),('Mill horde |',GROUND+WALL)]:
  assert len([ob for ob in actors if word in ob.get_actor_label()])==count,(word,count)
 hulls=[ob for ob in actors if 'graphite field conversion' in ob.get_actor_label()]
 assert all(ob.static_mesh_component.static_mesh.get_name()=='SM_Line_SealedHull' for ob in hulls)
 props=[ob for ob in actors if ob.get_actor_label().endswith('service carbine') or ob.get_actor_label()=='Reverse | Issued']
 assert len(props)==7 and all(ob.static_mesh_component.static_mesh.get_name()=='SM_Rail_Issued' for ob in props)
 assert all(ob.get_attach_parent_actor() in hulls for ob in actors if 'outboard arm carriage' in ob.get_actor_label())
 by_name={str(b.get_display_name()):b for b in root}
 assert 'Evacuee 16 | dented latch-top lunch tin' in by_name
 for key in ('Waterline | virtual image','Waterline | direct set','Unit One | advancing windshield stress 0','Waterline | two slow leaks'):
  assert any(o.get_actor_label()==key for o in actors),key
 ceiling=by_name['Service exit | travelling ceiling resonance'].find_tracks_by_type(u.MovieSceneAudioTrack)[0].get_sections()[0]
 assert (ceiling.get_start_frame(),ceiling.get_end_frame(),ceiling.get_sound().get_name())==(1409,1463,'SW_Rail_Ceiling')
 for who in ('Wren','Sera'):
  hero=E.load_asset(B+'/Relief/SK_Refuge_'+who);assert len(hero.get_all_morph_target_names())>=6
  iris=E.load_asset(B+'/Relief/M_Rail_'+who+'_05');assert iris.get_editor_property('used_with_morph_targets')
 pane=next(a for a in actors if a.get_actor_label()=='Service exit | wired glass')
 assert pane.static_mesh_component.get_material(0).get_name()=='M_Rail_WitnessGlass'
 feel=by_name['Inspection bay | Fangs'].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
 assert (feel.get_start_frame(),feel.get_end_frame(),feel.params.geometry_cache_asset.get_name())==(1078,TOTAL,'GC_InspectionFeelers')
 for tag in ('last runner','shutter survivor'):
  take=by_name['Service exit | '+tag].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[0].params.animation
  assert abs(take.get_play_length()-(TOTAL-1068)/24)<.05,(tag,take.get_play_length())
 assert len([n for n in by_name if n.startswith('Burning rail |') and n.endswith('fire and smoke')])==14
 assert len([n for n in by_name if n.startswith('Plasma distortion |')])==4
 assert 'Rotary | hot gas between exposures' in by_name and max(ROTARY)==CHARGE_FRAME-1
 assert any(t.get_editor_property('mpc').get_name()=='MPC_LockNineAtmosphere' for t in s.find_tracks_by_type(u.MovieSceneMaterialParameterCollectionTrack))
 for actor in actors:
  if 'municipal rescue' in actor.get_actor_label() or actor.get_actor_label()=='Reverse | keeper nine':
   comp=actor.skeletal_mesh_component
   for slot,target in [('W9_Visor','M_Shift_ClearVisor'),('W9_Canvas','M_Shift_Weave'),('W9_Ceramic','M_Shift_Ceramic')]:
    if slot=='W9_Visor' and actor.get_actor_label()=='Reverse | keeper nine':target='M_Rail_KeeperGlass'
    index=comp.get_material_index(slot)
    assert index>=0 and comp.get_material(index).get_name()==target,(actor.get_actor_label(),slot,target)
 visor=E.load_asset(B+'/Relief/M_Shift_ClearVisor')
 assert visor.blend_mode==u.BlendMode.BLEND_TRANSLUCENT
 for i,h in CASUALTIES.items():
  b=next(b for name,b in by_name.items() if name.startswith('Night shift %02d |'%i))
  keys=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0].get_keys()
  assert any(k.get_time().frame_number.value==h+42 and not k.get_value() for k in keys)
 for i,(victim,delay,side) in FEEDERS.items():
  sec=by_name['Breach %02d | Hide'%i].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
  assert sec.get_start_frame()==CASUALTIES[victim]+delay-12
 assert len([name for name in by_name if 'opal lens' in name])==5
 for j,offset in enumerate(OFFSETS):
  for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
   for label,asset,lo,hi in [('Grip','GC_RailClimb_',-offset,END-offset),('Hunter','GC_Pack_',END-offset,720)]:
    binding=by_name['%s %02d | %s'%(label,j+GROUND,layer)]
    section=binding.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
    assert (section.get_start_frame(),section.get_end_frame(),section.params.geometry_cache_asset.get_name())==(lo,hi,asset+layer)
 assert len([ob for ob in actors if ob.get_actor_label().startswith('Arc breakup |')])==4*len(strike_frames)
 assert sum(ob.get_actor_label().startswith('Grip ') for ob in actors)==50
 assert sum(ob.get_actor_label().startswith('EX-47E | outboard arm carriage') for ob in actors)==2
 assert len([ob for ob in actors if 'wall descent' in ob.get_actor_label()])==10
 breakup=[b for b in root if str(b.get_display_name()).startswith('Arc breakup |')]
 assert len(breakup)==4*len(strike_frames)
 for b in breakup:
  actor,layer=str(b.get_display_name()).split('|',1)[1].split()
  sec=b.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
  first=strike_frames[int(actor)]
  assert (sec.get_start_frame(),sec.get_end_frame())==(first,first+58)
  assert sec.params.geometry_cache_asset.get_name()=='GC_Arc_'+layer
 sections={a.get_start_frame():a for a in s.find_tracks_by_type(u.MovieSceneCameraCutTrack)[0].get_sections()}
 assert sections[180].get_camera_binding_id().export_text()==sections[517].get_camera_binding_id().export_text()
 assert len([n for n in by_name if n.startswith('Unit Two swarm |') and n.endswith(' | Eyes')])==len(crowd['size'])
 assert len([n for n in by_name if n.startswith('Hull grip ')])==15
 assert all('Water main %d | %s'%(i,n) in by_name for i in range(4) for n in ('Curtain','Drops','Rings'))
 through=by_name['Unit Two | metal sensor through the opening'].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
 assert through.get_start_frame()==764 and through.params.geometry_cache_asset.get_name()=='GC_UnitTwo_ThroughGlass'
 unit=next(o for o in hulls if o.get_actor_label().startswith('EX-47E 2'))
 hull_component=unit.static_mesh_component
 for slot in ('Windshield','GlassInner'):
  idx=hull_component.get_material_index(slot);assert idx>=0 and hull_component.get_material(idx).get_name()=='M_Rail_RemovedPane'
  for layer in ('IntactPane','OpenPane'):
   piece=s.locate_bound_objects(by_name['Unit Two | '+layer],world)[0].static_mesh_component
   j=piece.get_material_index(slot);assert j>=0 and piece.get_material(j)==hull_component.static_mesh.static_materials[idx].material_interface
 assert len([n for n in by_name if n.startswith('Unit Two | inward safety-glass chip ')])==13
 def visible_keys(label):
  tr=by_name[label].find_tracks_by_type(u.MovieSceneVisibilityTrack)[0]
  return [(k.get_time().frame_number.value,k.get_value()) for k in tr.get_sections()[0].get_all_channels()[0].get_keys()]
 for key,state in [('IntactPane',False),('OpenPane',True),('BrokenEdge',True)]:
  assert (801,state) in visible_keys('Unit Two | '+key)
 assert len({cast_mesh(j) for j in range(22)})>=15
 assert len([n for n in by_name if n.startswith('Unit Two | outer laminate spall ')])==22
 for i in range(6):
  for part in ('Bone','Ash'):
   t=by_name['Fallen keeper %02d | '%i+part].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
   assert t.get_start_frame()==fallen_contact(i) and t.params.geometry_cache_asset.get_name()=='GC_LockNine_Fallen'+part+str(i)
 for i in range(8):
  wall=by_name['Wall at detonation %02d | Hide'%i].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
  assert wall.get_start_frame()<BLAST<wall.get_end_frame() and wall.params.geometry_cache_asset.get_name()=='GC_RailClimb_Hide'
 assert 'Reactor | exchange pressure and soot' in by_name
 assert all('The gap | crossing stalker | '+n in by_name for n in ('Hide','Marrow','Alloy','Eyes','Feelers'))
 assert all('Canopy | pry '+n in by_name for n in ('Hide','Marrow','Alloy','Eyes','Feelers'))
 stripe=next(x for x in actors if x.get_actor_label()=='Unit Two | chipped double shift stripe')
 assert stripe.get_attach_parent_actor().get_actor_label()=='EX-47E 2 | graphite field conversion'
 for j,fr in enumerate([783,784,787]):
  b=by_name['Unit Two | laminate fracture '+str(j)]
  keys=b.find_tracks_by_type(u.MovieSceneVisibilityTrack)[0].get_sections()[0].get_all_channels()[0].get_keys()
  assert any(k.get_time().frame_number.value==fr and k.get_value() for k in keys)

 assert {WARNING,763,805,826,SHELTER}.issubset(sections)
 assert (445,485) in cuts and (485,517) in cuts and (377,427) in cuts and (SHELTER,940) in cuts and (940,1080) in cuts and (1080,1140) in cuts and (1258,1308) in cuts and (1384,TOTAL) in cuts
 for name,asset,frame in [('Breach | red across the near visor','GC_LockNine_ImpactSpray',608),('Unit Two | near shoulder splash','GC_LockNine_ImpactSpray',809),('Unit Two | far shoulder splash','GC_LockNine_ImpactSpray',813),('Unit Two | second metal sensor through the opening','GC_UnitTwo_SecondSensor',764),('Refuge | one pressure ripple','GC_LockNine_ShutterRipple',SHELTER)]:
  take=by_name[name].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
  assert take.params.geometry_cache_asset.get_name()==asset and take.get_start_frame()==frame
 for j in range(len(crowd['size'])):
  t=by_name['Unit Two swarm | %02d | Hide'%j].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0].get_end_frame()
  assert BLAST<t<SHELTER
  for k in ('Hull','Bone','Embers','Dust'):
   clip=by_name['Pressure front | %02d | %s'%(j,k)].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
   assert clip.get_start_frame()==t
 assert all('Return to line | white discharge '+str(j) in by_name for j in range(2))
 assert max(ROTARY+[f for i in range(6) for f in rounds(i) if f<517])<CHARGE_FRAME
 assert all('Keeper %02d | flash facing the wet gate'%i in by_name for i in (1,5))
 assert [f for f in rounds(5) if f>=517]==list(LAST_COVER) and LAST_COVER[-1]==561
 assert not any(v for f,v in visible_keys('Unit Two | laminate fracture 3'))
 for layer in ('Hide','Marrow','Alloy','Eyes','Feelers'):
  take=by_name['Breach 06 | '+layer].find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
  assert take.params.geometry_cache_asset.get_name()=='GC_VisorLunge_'+layer and take.get_end_frame()-take.get_start_frame()==96
 for hunter,victim in PREDATORS.items():
  targeted=[ob for ob in actors if ob.get_actor_label().startswith('Breach %02d | '%hunter)]
  assert len(targeted)==5
  for ob in targeted:
   bk=next(b for b in root if str(b.get_display_name())==ob.get_actor_label())
   sec=bk.find_tracks_by_type(u.MovieSceneGeometryCacheTrack)[0].get_sections()[0]
   assert sec.get_start_frame()==IMPACTS[victim]-12
 for ob in actors:
  name=ob.get_actor_label()
  if not isinstance(ob,u.SkeletalMeshActor):continue
  native=ob.skeletal_mesh_component.skeletal_mesh_asset
  if name.startswith('Night shift '):
   idx=int(name.split()[2]);expected=cast_mesh(idx)
   if idx in (1,6,8,11,15,17,20):
    section=next(s for tr in by_name[name].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack) for s in tr.get_sections() if s.get_start_frame()==(720 if idx==8 else 588))
    assert section.params.animation.get_name()=='A_RefugeShift'+str(idx) and section.get_end_frame()==(1080 if idx==8 else TOTAL)
   if idx==9:
    ss=by_name[name].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[0]
    assert ss.params.animation.get_name()=='A_Resident_ShutterHands'
  elif 'municipal rescue' in name:
   idx=int(name.split()[2]);expected=guard_mesh(idx)
   assert native.skeleton==E.load_asset('/Game/AetherMecha/Characters/Ryder/SK_Ryder').skeleton
   bk=next(b for b in root if str(b.get_display_name())==name)
   takes=[(ss.get_start_frame(),ss.get_end_frame(),ss.params.animation.get_name()) for ss in bk.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()]
   assert (next(row[2] for row in takes if row[0]==0)==('A_Rail_KeeperTerror' if idx==1 else 'A_Watch_CoverAtGate' if idx==5 else watch_take(idx).split('/')[-1])),(name,takes)
   assert any(sec.params.animation.get_name()=='A_Rail_Still'+str(idx) for sec in bk.find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections())
  elif name in ('Service exit | last runner','Service exit | shutter survivor'):
   idx=8 if name.endswith('runner') else 9;expected=cast_mesh(idx)
   take=by_name[name].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[0]
   assert (take.get_start_frame(),take.get_end_frame(),take.params.animation.get_name())==(1068,TOTAL,'A_Threshold'+str(idx))
  elif name=='Breach | inside the rail':
   expected=guard_mesh(1);take=by_name[name].find_tracks_by_type(u.MovieSceneSkeletalAnimationTrack)[0].get_sections()[0];assert take.params.animation.get_name()=='A_Rail_KeeperTerror'
  elif name.startswith('Waterline | keeper '):expected=guard_mesh(int(name.rsplit(', ',1)[1].rstrip(')')))
  elif name=='Reverse | keeper nine':expected=guard_mesh(0)
  elif name.startswith('Spyder |'):expected='/Game/AetherMecha/Characters/Spyder/SK_Spyder'
  elif name.startswith(tuple(x[2]+' | ' for x in INTERCUTS)):continue
  else:raise AssertionError(name)
  assert native==E.load_asset(expected),(name,native.get_name())
 if mp.endswith('SensualPrime'):
  master=E.load_asset(C+'/SensualPrime/Edit/LS_SensualPrime_WithSpyder');shots=sorted([(v.get_start_frame(),v.get_end_frame(),v.get_sequence().get_name()) for v in master.find_tracks_by_type(u.MovieSceneCinematicShotTrack)[0].get_sections()])
  for atr in master.find_tracks_by_type(u.MovieSceneAudioTrack):
   for sec in atr.get_sections():
    assert sec.get_end_frame()<=9166,(atr.get_display_name(),sec.get_end_frame())
  assert shots[-1]==(9166,9166+LENGTH,'LS_Reflux_HoldLine_OnSet') and shots[-2][1]==9166 and master.get_playback_end()==9166+LENGTH,shots[-2:]
 print('VERIFIED LOCK NINE',mp,len(cuts),len(root),len(actors))
print('EX47 SUCCESS')
