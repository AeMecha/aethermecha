"""Apply the approved 30 picture and sound notes on the first assembly's 24 fps clock.
Encode changes inside independent GOP windows. Copy all other original AV1 packets.
Usage: story_finish.py WORK [render|sound|publish] [GROUP ...]
"""
import sys, os, subprocess as sp, math, json
from pathlib import Path
from collections import OrderedDict
from functools import lru_cache
import av
import cv2 as cv
import numpy as np

from assemble_story import CITY, RENDERS, TITLE
from border_publish import chapters, frames, samples, wav, mux, SPF
cv.setNumThreads(2)
SOURCE=RENDERS/'Versions/Continuous_Story_First_Assembly'/TITLE
PICK=CITY/'StoryCut/Pickups'
work=Path(sys.argv[1])
N=14647
CUTS=[(156,174),(1696,1732),(7859,7889)]
def final_frame(i):
 return i-sum(max(0,min(b,i)-a) for a,b in CUTS)
def skipped(i):return any(a<=i<b for a,b in CUTS)
# Editorial windows. Native camera names are in pickup_frames.json.
windows={
 'open':[(145,175),(473,531),(947,966),(1518,1750)],
 'glass':[(966,1284)],
 'office':[(2505,2517),(2710,2852)],
 'chuck':[(3132,3144),(3787,4083)],
 'bar':[(5184,5228),(5500,5539)],
 'hover':[(5853,5909)],
 'floor':[(6607,6703),(10979,11013)],
 'tunnel':[(7547,7596),(7649,7686),(7859,7889),(8372,8416)],
 'duet':[(8643,8881),(9328,9383)],
 'repair':[(9705,9947)],
 'crowd':[(10132,10328)],
 'chase':[(11435,11514),(12048,12089),(12262,12310)],
 'shutter':[(12411,12440),(12504,12544),(13063,13095),(13183,13244),(13265,13306),(13467,13584)],
 'train':[(13899,13968),(14253,14362),(14470,14472),(14522,14558),(14604,N)]}
def ease(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def u(i,a,b):return float(ease((i-a)/(b-a)))
def mix(a,b,t):return cv.addWeighted(a,1-t,b,t,0)
def pan(im,zoom,x=.5,y=.5,anchor=None):
 h,w=im.shape[:2];cw=w/zoom;ch=h/zoom
 ax,ay=anchor or (x,y)
 left=np.clip(x*w-ax*cw,0,w-cw);top=np.clip(y*h-ay*ch,0,h-ch)
 M=np.float32([[1/zoom,0,left],[0,1/zoom,top]])
 return cv.warpAffine(im,M,(w,h),flags=cv.INTER_CUBIC|cv.WARP_INVERSE_MAP,borderMode=cv.BORDER_REPLICATE)
def illum(im,x,y,rx,ry,bgr,amount,texture=True):
 h,w=im.shape[:2]
 x0=max(0,int(w*(x-rx*2.4)));x1=min(w,int(w*(x+rx*2.4))+1)
 y0=max(0,int(h*(y-ry*2.4)));y1=min(h,int(h*(y+ry*2.4))+1)
 if x0>=x1 or y0>=y1:return im
 yy,xx=np.ogrid[y0:y1,x0:x1];mask=np.exp(-.5*(((xx/w-x)/rx)**2+((yy/h-y)/ry)**2)).astype('float32')
 out=im.copy();r=out[y0:y1,x0:x1]
 if texture:mask*=np.clip((np.max(r,axis=2).astype('float32')-5)/110,.0,1)
 r[:]=np.uint8(np.clip(r+mask[:,:,None]*(np.array(bgr)*amount),0,255))
 return out
class Footage:
 def __init__(self,p):
  self.container=av.open(str(p));self.stream=self.container.streams.video[0];self.stream.thread_type='AUTO';self.stream.codec_context.thread_count=7
  self.cache=OrderedDict();self.current=-1000;self.gen=None
 def frame(self,i):
  i=int(i)
  if i in self.cache:return self.cache[i]
  if self.gen is None or i<self.current or i>self.current+24:
   self.container.seek(int((i/24)/self.stream.time_base),stream=self.stream,backward=True);self.gen=self.container.decode(self.stream)
  for f in self.gen:
   n=round(f.pts*f.time_base*24);self.current=n
   if n<i:continue
   if n!=i:raise RuntimeError((i,n))
   self.cache[i]=f
   if len(self.cache)>12:self.cache.popitem(last=False)
   return f
  raise EOFError(i)
 def rgb(self,i):return self.frame(i).to_ndarray(format='bgr24',src_colorspace='ITU709')
@lru_cache(4)
def reader(p):return Footage(p)
def orig(i):return reader(SOURCE).rgb(i)
@lru_cache(1)
def station_negative():
 path = work / 'glass-1080.mp4'
 if not path.is_file():
  station = RENDERS / 'OpeningDream/AzureGate/Azure_Gate_Departure.mp4'
  stage = work / 'glass-1080.tmp.mp4'
  sp.run(['ffmpeg', '-y', '-nostdin', '-v', 'error', '-i', str(station),
          '-vf', 'scale=1920:804:flags=lanczos,pad=1920:1080:0:138', '-an',
          '-c:v', 'libx264', '-threads', '8', '-crf', '13', '-g', '24',
          '-color_primaries', 'bt709', '-colorspace', 'bt709', '-color_trc', 'bt709',
          '-color_range', 'tv', str(stage)], check=True)
  if frames(stage) != 318:
   raise ValueError('Expected the 318-frame Azure Gate departure')
  os.replace(stage, path)
 return reader(path)
def optical(a,b,t):
 if t<.015:return a
 if t>.985:return b
 h,w=a.shape[:2]
 def tiny(im):return cv.cvtColor(cv.resize(im,(w//3,h//3),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
 fa,fb=tiny(a),tiny(b)
 flow=cv.calcOpticalFlowFarneback(fa,fb,None,.5,3,13,3,5,1.1,0)
 flow=cv.resize(flow,(w,h))*3;t=np.float32(t)
 yy,xx=np.indices((h,w),dtype='float32')
 l=cv.remap(a,xx-t*flow[:,:,0],yy-t*flow[:,:,1],cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 r=cv.remap(b,xx+(1-t)*flow[:,:,0],yy+(1-t)*flow[:,:,1],cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
 return mix(l,r,t)
def retime(fn,t):
 j=math.floor(t);return fn(j) if t-j<.015 else optical(fn(j),fn(j+1),t-j)
def pickup(name,i):
 path=PICK/name/f'{int(i):06}.jpeg'
 img=cv.imread(str(path))
 if img is None:raise FileNotFoundError(path)
 return img
def ruby(im,alpha=1):
 # The original house grade retains the red key and almost extinguishes blue fill.
 b,g,r=cv.split(im)
 hot=np.maximum(r.astype('float32')-.52*b,.0)
 out=np.dstack((hot*.054+b*.012,hot*.057+g*.011,np.minimum(255,hot*1.12)))
 return mix(im,np.uint8(out),alpha)
def violet(im,i,arrival):
 t=u(i,2810,2824)*(1-u(i,2840,2852)) if arrival else u(i,2710,2744)*(1-u(i,2785,2806))
 if t<=0:return im
 h,w=im.shape[:2];pts=np.array([(0.15,.96),(.33,.96),(.84,.61),(.81,.60)] if arrival else [(.23,.99),(.44,.99),(.88,.59),(.85,.59)])
 m=np.zeros((h//4,w//4),np.uint8);cv.fillConvexPoly(m,np.int32(pts*[w//4,h//4]),255)
 m=cv.resize(cv.GaussianBlur(m,(0,0),2.5),(w,h)).astype('float32')/255
 fac=np.clip(np.max(im,axis=2).astype('float32')/78,.03,1)
 return np.uint8(np.clip(im+m[:,:,None]*fac[:,:,None]*np.float32([30,2,17])*t,0,255))
def title(im,i):
 # Distant three-window carriage behind irregular piers below the centered lettering.
 t=(i-1518)/176
 if not 0<t<1:return im
 h,w=im.shape[:2];cx=w*(.544+.083*t);cy=h*(.651-.012*t);out=im.copy()
 for d in (0,6,12):
  x=round(cx+d);y=round(cy)
  occlude=min(abs(x/w-v) for v in (.566,.589,.612))
  level=math.sin(math.pi*t)**.48*float(ease(occlude/.0027))
  v=np.float32([36,98,137])*level;roi=out[y-1:y+2,x-1:x+3]
  if roi.shape==(3,4,3):roi[:]=np.clip(roi+v*np.float32([[.12,.22,.20,.06],[.23,.91,.75,.12],[.08,.27,.18,.03]])[:,:,None],0,255)
 return out
def packet(im,i):
 # Track the CRT's amber top/side rails; place the bus status inside its lower diagnostic pane.
 h,w=im.shape[:2]
 # Reference tracking uses four hand-marked bezel corners across the slow dolly.
 marks=[
 (9676,[(.115,.076),(.642,.067),(.631,.510),(.125,.505)]),
 (9793,[(.132,.134),(.731,.113),(.710,.646),(.151,.636)]),
 (9794,[(.125,.164),(.886,.163),(.877,.838),(.136,.830)]),
 (9946,[(.084,.142),(.909,.142),(.906,.859),(.088,.852)])]
 lo,hi=(marks[0],marks[1]) if i<9794 else (marks[2],marks[3])
 p=np.array(lo[1])+(np.array(hi[1])-lo[1])*np.clip((i-lo[0])/(hi[0]-lo[0]),0,1)
 src=np.float32([[0,0],[799,0],[799,399],[0,399]])
 H=cv.getPerspectiveTransform(src,np.float32(p*[w,h]))
 panel=np.zeros((400,800,4),np.uint8)
 text='UNIT 04    /    SYNC 0217    /    RETRY '+('02' if i>=9760 else '01') if i<9816 else 'UNIT 04    /    SYNC 0217    /    NO RETURN'
 cv.rectangle(panel,(33,287),(750,342),(3,5,13,250),-1)
 cv.line(panel,(35,288),(747,288),(12,35,91,240),1)
 cv.putText(panel,text,(45,324),cv.FONT_HERSHEY_SIMPLEX,.83,(48,108,207,250),1,cv.LINE_AA)
 panel[1::3,:,:3]=(panel[1::3,:,:3].astype('float32')*.82).astype('uint8')
 warped=cv.warpPerspective(panel,H,(w,h));blend=warped[:,:,3:].astype('float32')/255*u(i,9705,9716)
 return np.uint8(im*(1-blend)+warped[:,:,:3]*blend)
def light_match(i):
 # Align the first carriage window to the creature's pale eye in the common wide.
 # The train is revealed progressively in the actual exterior angle.
 anchor=np.float32([.386,.158]);rgb=lambda f:orig(f)
 if i<13927:
  t=u(i,13905,13926)
  if t<=0:return orig(i)
  im=orig(i);eye=anchor
  # Isolate the existing eye reflection as the face recedes into black.
  yy,xx=np.ogrid[:1080,:1920]
  iris=np.exp(-((xx/1920-eye[0])/.018)**2-((yy/1080-eye[1])/.046)**2)
  im=np.uint8(im*((1-.994*t)+iris[:,:,None]*.52*t))
  return illum(im,*eye,.008,.015,(57,53,25),t,False)
 t=u(i,13927,13962)
 if t==1:return orig(i)
 # Expose a lamp from the actual train plate through the receding optical mask.
 # Decaying camera offset moves the point toward its true wide-shot coordinate.
 source=rgb(max(i,13934))
 lamp=np.float32([.358-(i-13927)*.00265,.578])
 delta=(anchor-lamp)*(1-t)
 moved=cv.warpAffine(source,np.float32([[1,0,delta[0]*1920],[0,1,delta[1]*1080]]),(1920,1080),borderMode=cv.BORDER_CONSTANT)
 pos=lamp+delta;yy,xx=np.ogrid[:1080,:1920]
 aperture=np.exp(-((xx/1920-pos[0])/(.009+.38*t))**2-((yy/1080-pos[1])/(.016+.42*t))**2)
 im=np.uint8(moved*(t+(1-t)*aperture[:,:,None]*.92))
 return illum(im,*pos,.007,.013,(65,63,36),(1-t)*.75,False)
def rim_to_fire(im,i):
 if i<5524:
  t=u(i,5500,5523)
  im=pan(im,1+.065*t,.51,.53)
  roi=im[255:690,590:1360]
  blue=(roi[:,:,0].astype('float32')-roi[:,:,2])>24
  edge=(np.maximum(0,cv.Sobel(roi[:,:,0],cv.CV_32F,0,1,ksize=3))/330).clip(0,1)
  mask=cv.GaussianBlur((blue*edge).astype('float32'),(0,0),1.7)
  roi[:]=np.uint8(np.clip(roi+mask[:,:,None]*np.float32([-12,17,55])*t,0,255))
  return im
 t=1-u(i,5524,5539)
 return pan(illum(im,.51,.49,.055,.15,(19,12,2),t),1+.025*t,.51,.49)
def select(i):
 if 473<=i<511:
  return retime(orig,473+(i-473)*30/37)
 if 511<=i<531:
  return retime(orig,504+(i-511)*26/19)
 if 947<=i<966:
  return illum(orig(i),.475,.39,.051,.066,(88,38,-9),u(i,947,961))
 if 966<=i<1284:
  fn=lambda j:station_negative().rgb(j-966)
  if 1203<=i<1216:return retime(fn,1206+(i-1203)*9/12)
  return fn(i)
 if 1518<=i<1750:return title(orig(i),i)
 if 2505<=i<2517:return pickup('direct_al_listens',657+i-2505)
 if 2710<=i<2852:return violet(orig(i),i,i>=2808)
 if 3132<=i<3144:return pickup('direct_mic_breath',60+i-3132)
 if 3787<=i<4083:return ruby(pickup('direct_chuck_phrase',715+i-3787),.50)
 if 5184<=i<5228:return pickup('bar_eyeline',2112+i-5184)
 if 5500<=i<5524:return rim_to_fire(pickup('bar_rim',2428+i-5500),i)
 if 5524<=i<5539:return rim_to_fire(orig(i),i)
 if 5853<=i<5909:return ruby(pickup('hover',2781+i-5853),.94)
 if 6607<=i<6703:return reflection('wet_floor',3535+i-6607,i-6607)
 if 7547<=i<7596:return pan(orig(i),1.12-.08*u(i,7547,7595),.84-.26*u(i,7547,7595),.64)
 if 7649<=i<7686:
  return retime(orig,7662+(i-7649)*23/36)
 if 8372<=i<8416:
  im=pickup('Recognition',1180+i-8372)
  if i<8377:
   # Bridge the groom history at the head of the native shutter samples.
   return mix(orig(8371),im,u(i,8371,8377))
  return im
 if 8643<=i<8881:
  # Carry the same partners from the invitation through their settling steps.
  # The held wide gives the feet and hands room on both ends of the phrase.
  if i<8691:
   pos=i+8*(1-u(i,8643,8691))
  elif i>=8830:
   pos=i-8*u(i,8830,8880)
  else:
   pos=i
  im=retime(orig,pos)
  return pan(im,1+.042*u(i,8643,8717)*(1-u(i,8832,8880)),.49,.52)
 if 9328<=i<9362:
  t=u(i,9328,9361)
  im=pan(orig(i),1+.055*t,.698,.32)
  return illum(im,.714,.23,.024,.14,(2,14,38),t*.8)
 if 9362<=i<9383:
  t=1-u(i,9362,9383)
  return pan(illum(orig(i),.72,.40,.036,.22,(0,7,20),t),1+.045*t,.72,.45)
 if 9705<=i<9816 or 9882<=i<9947:return packet(orig(i),i)
 if 9816<=i<9882:
  t=(i-9816)/65
  pos=5780+43*(1-(1-t)**1.95)
  return ruby(retime(lambda j:pickup('hand_stops',j),pos),.95)
 if 10132<=i<10328:return ruby(pickup('direct_among_dancers',6096+i-10132),.85)
 if 10979<=i<11013:return reflection('last_reflection',6943+i-10979,i-10979)
 if 11435<=i<11514:return pickup('Pursuit',i-11435)
 if 12048<=i<12089:return pan(orig(i),1+.095*u(i,12048,12088),.734,.51)
 if 12262<=i<12310:
  t=1-u(i,12262,12309);return pan(orig(i),1+.20*t,.74,.53)
 if 12411<=i<12440:
  j=12411+(i-12411)*20/28
  im=retime(orig,j);blur=cv.GaussianBlur(im,(0,0),4.8)
  mask=np.clip((.59-np.arange(1080)/1080)/.17,0,1).astype('float32')[:,None,None]
  return np.uint8(im*(1-mask)+blur*mask)
 if 12504<=i<12544:return illum(orig(i),.70,.62,.23,.19,(0,15,32),.78)
 if 13063<=i<13095:
  t=1-u(i,13077,13095)
  return illum(pan(orig(i),1+.034*t,.49,.57),.48,.58,.28,.22,(0,14,29),.78*t)
 if 13183<=i<13244:
  im=retime(orig,13189+(i-13183)*54/60)
  return pan(im,1+.062*u(i,13183,13240),.45,.44)
 if 13265<=i<13306:return pan(orig(i),1+.055*(1-u(i,13265,13293)),.48,.47)
 if 13467<=i<13526:
  j=np.interp(i,[13467,13487,13512,13525],[13467,13492,13509,13518])
  return retime(orig,j)
 if 13545<=i<13556:
  return pan(orig(i),1+.08*u(i,13545,13555),.44,.48)
 if 13556<=i<13567:
  # Replace a second dark reverse with her eyes arriving at the grille.
  return pan(retime(orig,13605+(i-13556)*.75),1.09,.55,.46)
 if 13567<=i<13584:
  return illum(orig(i),.54,.48,.045,.095,(0,14,27),math.sin((i-13567)/17*math.pi))
 if 13899<=i<13968:return light_match(i)
 if 14253<=i<14301:
  im=orig(i);return illum(im,.48,.48,.19,.32,(8,14,4),.8)
 if 14301<=i<14362:
  t=(i-14301)/61;im=orig(i)
  im=illum(im,.58-.33*t,.42,.24,.28,(-3,-6,-3),.8)
  return illum(im,.345-.215*t,.386,.077,.112,(9,24,11),.9)
 if 14470<=i<14472:return pan(orig(14472),1.003+(14472-i)*.001,.54,.48)
 if 14522<=i<14558:
  j=min(i,14555);im=orig(j);t=(i-14522)/35
  return illum(im,.423+.085*t,.463,.050,.014,(7,25,6),math.sin(t*math.pi)**2*.7)
 if i>=14604:
  j=14604+(i-14604)*42/66
  return retime(orig,j)
 return orig(i)
def reflection(name,n,delta):
 im=pickup(name,n)
 # Preserve the chroma of the projected figure within the overall red house lighting.
 clean=ruby(im,.86)
 cyan=(im[:,:,0].astype('float32')-im[:,:,2]*.85).clip(0,100)/100
 return np.uint8(clean*(1-cyan[:,:,None]*.71)+im*cyan[:,:,None]*.71)
def gops():
 a=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts,flags','-of','json',str(SOURCE)]))
 keys=[int(p['pts'])//512 for p in a['packets'] if 'K' in p['flags']]+[N]
 spans=[]
 for a,b in zip(keys,keys[1:]):
  groups={k for k,ranges in windows.items() if any(c<b and d>a for c,d in ranges)}
  if not groups:spans.append((a,b,None));continue
  spans.append((a,b,groups))
 return spans
def encoded(a,b):return work/'segments'/f'{a:05}-{b:05}.mp4'
def render(a,b):
 out=encoded(a,b);out.parent.mkdir(exist_ok=True)
 if out.exists():return
 stage=out.with_suffix('.tmp.mp4');end=b+24 if b==N else b
 cmd=['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','24','-i','pipe:0','-an','-c:v','av1_nvenc','-preset','p5','-rc','vbr','-cq','15','-b:v','0','-g','144','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','12288',str(stage)]
 p=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  for i in range(a,end):
   if skipped(i):continue
   if i>=N or any(l<=i<r for group in windows.values() for l,r in group):
    im=select(i)
    f=av.VideoFrame.from_ndarray(im,format='bgr24').reformat(format='yuv420p',dst_colorspace='ITU709')
   else:f=reader(SOURCE).frame(i)
   p.stdin.write(f.to_ndarray(format='yuv420p').data)
 finally:p.stdin.close()
 if p.wait():raise RuntimeError(a)
 assert frames(stage)==final_frame(b)-final_frame(a)+(24 if b==N else 0)
 os.replace(stage,out);print('FINISHED',a,b,flush=True)
def sound():
 raw=samples(SOURCE)[:N*SPF]
 data=np.zeros(((N+24)*SPF,2),dtype='float32');data[:len(raw)]=raw
 stems=CITY/'TheRuby/SpyderTunnel/Source'
 def lay(name,start,length,gain,offset=0,side=None,fade=(.1,.28)):
  x=samples(stems/(name+'.wav'))[int(offset*48000):int(offset*48000)+int(length*48000)].astype('float32')
  if side:x*=np.array(side,dtype='float32')
  env=np.minimum(np.linspace(0,length,len(x))/fade[0],np.linspace(length,0,len(x))/fade[1]).clip(0,1)
  k=round(start*SPF);data[k:k+len(x)]+=x*(gain*env[:,None])
 lay('Sump_Water',6182,1.66,.55,1.1,(.94,1),(.74,.59))
 lay('Sump_PipeTick',7649,.84,.37,.12,(.40,1),(.09,.57))
 lay('Hunt_Saliva',8506,1.08,.42,0,(1,.83),(.33,.50))
 # Reconstruct the last musical second from the continuing original cue, preserving dialogue and room sound.
 start=13927*SPF
 bed=samples(CITY/'NightTransit/Source/X999_NoirBed.wav')[:720*SPF]
 musicfile=Path.home()/'Downloads/X-999.mp3'
 score=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(musicfile),'-t','31','-ar','48000','-ac','2','-f','f32le','-']),'<f4').reshape(-1,2)
 t=np.arange(len(score))/48000
 env=np.interp(t,[0,28.6,28.85,29.35,30,31],[.48,.48,.48,.55,.82,.82])
 env*=np.cos(np.clip((t-29.55)/1.45,0,1)*np.pi/2)**2
 new=score*(32767*.84*env[:,None])
 new[:len(bed)]-=bed
 new*=np.clip((t-28.64)/.16,0,1)[:,None]
 data[start:start+len(new)]+=new
 for a,b in CUTS:
  k=a*SPF;j=b*SPF;l=1920
  t=np.linspace(0,np.pi/2,l)[:,None]
  data[k-l:k]=data[k-l:k]*np.cos(t)**2+data[j-l:j]*np.sin(t)**2
 seq=[];last=0
 for a,b in CUTS:seq.append(data[last*SPF:a*SPF]);last=b
 seq.append(data[last*SPF:]);mixdown=np.concatenate(seq)
 target=work/'finish.wav';wav(target,np.clip(np.rint(mixdown),-32768,32767))
 assert len(mixdown)==(final_frame(N)+24)*SPF
def publish():
 pieces=[]
 for a,b,groups in gops():
  if groups:
   clip=encoded(a,b);assert clip.exists(),clip
   pieces.append((clip,0,frames(clip)))
  elif pieces and pieces[-1][0]==SOURCE and pieces[-1][2]==a:
   pieces[-1]=(SOURCE,pieces[-1][1],b)
  else:pieces.append((SOURCE,a,b))
 marks=[(final_frame(i),label) for i,label in chapters(SOURCE)]
 output=mux(work,TITLE,pieces,work/'finish.wav',marks)
 assert frames(output)==final_frame(N)+24 and chapters(output)==marks
if __name__=='__main__':
 action=sys.argv[2];names=set(sys.argv[3:])
 if action=='render':
  for a,b,g in gops():
   if g and (not names or g<=names):render(a,b)
 elif action=='sound':sound()
 elif action=='publish':publish()
