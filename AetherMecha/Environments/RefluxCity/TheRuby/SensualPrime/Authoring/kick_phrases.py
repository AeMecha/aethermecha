"""Keep the body on its continuous dance phase and land each lifted arm on a detected drum transient."""
kick_reach=json.loads((S/'kick_reach.json').read_text())
beat_grid=[f for f in tl['beats'] if song<=f<off]+[off]
join_index=16
steady=min(tl['kicks'],key=lambda p:abs(p[0]-(song+72.89*24)))[0]
drop_index=min(range(len(beat_grid)),key=lambda i:abs(beat_grid[i]-steady))
strong=[(f,v) for f,v in tl['kicks'] if v>=.82]
throw_events=[]
def accent_track(track,base,accent,actor,j,write,window):
 # Even source frames at each two-beat window seam match the unaltered partner clip.
 parity=(drop_index-1)%2
 lead_index=parity;phase=(j*2)%16
 def source(i):return ((i-lead_index+phase)%16)*13
 first=join_index+parity
 enter_music(track,base,first,source(first)/24,write)
 for i in range(first,len(beat_grid)-1,2):
  a=beat_grid[i];mid=beat_grid[i+1];e=beat_grid[min(i+2,len(beat_grid)-1)]
  hits=[(f,v) for f,v in strong if a<f<e and abs(f-mid)<=4]
  bank=((i-drop_index+1)//2+j)%4
  play=bool(hits) and (bank==0 or (bank==1 and max(v for _,v in hits)>=.96))
  if hits and abs(mid-steady)<=1:play=True
  target=min(hits,key=lambda p:abs(p[0]-mid))[0] if play else mid
  clip=accent if play else base
  if play and any(l<=target<r for l,r in window):throw_events.append([actor,target,a,e])
  write(track,clip,a,target,source(i)/24,13/(target-a))
  if e>target:write(track,clip,target,e,source(i+1)/24,13/(e-target))
