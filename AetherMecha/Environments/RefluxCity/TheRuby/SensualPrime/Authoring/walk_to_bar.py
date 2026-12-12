# Stage-right steps lead to the perimeter aisle, leaving the couples' dance space clear.
for j in range(8):
 h=17.5*(j+1);x=4988+30*j
 mesh('Bar aisle | steel tread '+str(j+1),'/Engine/BasicShapes/Cube',(x,555,h/2),0,(.32,1.52,h/100),steel)
 mesh('Bar aisle | worn tread edge','/Engine/BasicShapes/Cube',(x-14,555,h-1),0,(.034,1.52,.024),B+'/Booth/MI_Deck_Bronze')
walk_data=json.loads((S/'bar_walk_path.json').read_text());arrive=song+len(walk_data)-1
tr=animation(chuck);ansec(tr,onmic,0,song);ansec(tr,load(B+'/Cast/A_ChuckWalk'),song,arrive);ansec(tr,load(B+'/Cast/A_BarChuck'),arrive,off)
ch=sec(bind(chuck).add_track(u.MovieScene3DTransformTrack),0,end).get_all_channels()
for channel in ch[6:]:channel.set_default(1.)
for f,values in [(0,walk_data[0])]+[(song+i,a) for i,a in enumerate(walk_data)]+[(end-1,walk_data[-1])]:
 x,y,z,yaw=values
 for chan,val in zip(ch,[x,y,z,0,0,yaw]):key(chan,f,val)
patron=found['Bar patron 04'];pa=patron.skeletal_mesh_component;d=animation(patron)
ansec(d,pa.get_editor_property('animation_data').anim_to_play,0,arrive-36)
ansec(d,load(B+'/Cast/A_BarPatron'),arrive-36,off,10.5)
# Patron acknowledges Chuck's approach, then trades listening nods and replies with him.
p=patron.get_actor_location();initial=patron.get_actor_rotation().yaw
target=math.degrees(math.atan2(860-p.y,4293-p.x))+90;target=initial+math.remainder(target-initial,360)
pc=sec(bind(patron).add_track(u.MovieScene3DTransformTrack),0,end).get_all_channels()
for chan,val in zip(pc,[p.x,p.y,p.z,0,0,initial,*patron.get_actor_scale3d().to_tuple()]):chan.set_default(val)
for f,v in [(0,initial),(arrive-66,initial),(arrive-42,initial+(target-initial)*.23),(arrive-15,target),(end-1,target)]:key(pc[5],f,v)
lamp('Bar | practical on the conversation',(4222,720,243),(4253,840,139),106,(1,.55,.32),300,42)

# Stage-right practicals briefly light the owner's route past the dancing couples.
for j,(x,y,z,aim,energy,t) in enumerate([(5360,768,338,(5290,550,218),257,6.2),(5140,734,273,(5130,554,155),235,7.8),(4992,702,220,(4970,555,90),200,9.1),(4467,711,208,(4400,823,144),133,15.8)]):
 a=lamp('Aisle practical | '+str(j+1),(x,y,z),aim,0,(1,.35,.22),440,40)
 f=song+round(t*24);float_track(a.light_component,'Intensity','Intensity',{0:0,f-50:0,f-25:energy*.66,f:energy,f+24:energy*.82,f+49:0},a)
