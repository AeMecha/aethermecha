"""Optically blend the two new, frame-synchronous Unreal camera rolls."""
from pathlib import Path
import bisect,json,math,os,subprocess,sys,time
os.environ.setdefault('PYOPENGL_PLATFORM','egl')
import cv2,numpy as np
from OpenGL import EGL as egl, GL as gl
from OpenGL.raw.EGL._types import EGLint
from OpenGL.GL import shaders

author=Path(__file__).resolve().parent;source=author.parent/'Source'
output=Path('/mnt/MECHA/AetherMecha/Renders/DistantSoul/Undergrowth')
score=json.loads((source/'cut.json').read_text());music=json.loads((source/'timing.json').read_text());count=score['frames'];cuts=score['transitions'];echo=score['echoes']
vertex="""#version 330 core
out vec2 uv;
void main(){vec2 v=vec2((gl_VertexID<<1)&2,gl_VertexID&2);uv=v;gl_Position=vec4(v*2.-1.,0,1);}
"""
class Optics:
 def __init__(self,width,height):
  self.w,self.h=width,height
  self.display=egl.eglGetDisplay(egl.EGL_DEFAULT_DISPLAY);egl.eglInitialize(self.display,EGLint(),EGLint())
  configs=(egl.EGLConfig*1)();num=EGLint()
  attrs=(EGLint*11)(egl.EGL_SURFACE_TYPE,egl.EGL_PBUFFER_BIT,egl.EGL_RENDERABLE_TYPE,egl.EGL_OPENGL_BIT,egl.EGL_RED_SIZE,8,egl.EGL_GREEN_SIZE,8,egl.EGL_BLUE_SIZE,8,egl.EGL_NONE)
  egl.eglChooseConfig(self.display,attrs,configs,1,num);assert num.value
  egl.eglBindAPI(egl.EGL_OPENGL_API);self.surface=egl.eglCreatePbufferSurface(self.display,configs[0],(EGLint*5)(egl.EGL_WIDTH,width,egl.EGL_HEIGHT,height,egl.EGL_NONE))
  self.context=egl.eglCreateContext(self.display,configs[0],egl.EGL_NO_CONTEXT,(EGLint*1)(egl.EGL_NONE));egl.eglMakeCurrent(self.display,self.surface,self.surface,self.context)
  p=shaders.compileProgram(shaders.compileShader(vertex,gl.GL_VERTEX_SHADER),shaders.compileShader((author/'dream.frag').read_text(),gl.GL_FRAGMENT_SHADER));gl.glUseProgram(p)
  self.u={name:gl.glGetUniformLocation(p,name) for name in ['A','B','time','size','phase','ghost','fade','beat','style','reverseFlow']}
  gl.glUniform2f(self.u['size'],width,height);gl.glUniform1i(self.u['A'],0);gl.glUniform1i(self.u['B'],1)
  gl.glBindVertexArray(gl.glGenVertexArrays(1));gl.glViewport(0,0,width,height);gl.glDisable(gl.GL_DITHER);gl.glPixelStorei(gl.GL_PACK_ALIGNMENT,1);gl.glPixelStorei(gl.GL_UNPACK_ALIGNMENT,1)
  self.id=gl.glGenTextures(2)
  for i,tex in enumerate(self.id):
   gl.glActiveTexture(gl.GL_TEXTURE0+i);gl.glBindTexture(gl.GL_TEXTURE_2D,tex)
   for k,v in [(gl.GL_TEXTURE_MIN_FILTER,gl.GL_LINEAR),(gl.GL_TEXTURE_MAG_FILTER,gl.GL_LINEAR),(gl.GL_TEXTURE_WRAP_S,gl.GL_CLAMP_TO_EDGE),(gl.GL_TEXTURE_WRAP_T,gl.GL_CLAMP_TO_EDGE)]:gl.glTexParameteri(gl.GL_TEXTURE_2D,k,v)
   gl.glTexImage2D(gl.GL_TEXTURE_2D,0,gl.GL_RGB8,width,height,0,gl.GL_BGR,gl.GL_UNSIGNED_BYTE,None)
  print('Optical printer:',gl.glGetString(gl.GL_RENDERER),flush=True)
 def print_frame(self,frames,t,phase,ghost,fade,beat,style,rev):
  for i,img in enumerate(frames):
   gl.glActiveTexture(gl.GL_TEXTURE0+i);gl.glBindTexture(gl.GL_TEXTURE_2D,self.id[i]);gl.glTexSubImage2D(gl.GL_TEXTURE_2D,0,0,0,self.w,self.h,gl.GL_BGR,gl.GL_UNSIGNED_BYTE,img)
  for n,val in [('time',t),('phase',phase),('ghost',ghost),('fade',fade),('beat',beat)]:gl.glUniform1f(self.u[n],val)
  gl.glUniform1i(self.u['style'],style);gl.glUniform1i(self.u['reverseFlow'],rev)
  gl.glDrawArrays(gl.GL_TRIANGLES,0,3)
  return np.frombuffer(gl.glReadPixels(0,0,self.w,self.h,gl.GL_BGR,gl.GL_UNSIGNED_BYTE),np.uint8).reshape(self.h,self.w,3)
def cues(i):
 current='Tunnel'
 for centre,frames,k in cuts:
  a,b=centre-frames/2,centre+frames/2
  if i<a:break
  other='Forest' if current=='Tunnel' else 'Tunnel'
  if i<=b:return current,other,(i-a)/frames,0.,{'veil':0,'gate':1,'ripple':2}[k]
  current=other
 other='Forest' if current=='Tunnel' else 'Tunnel'
 for ctr,n,weight in echo:
  if abs(i-ctr)<n/2:return current,other,0.,math.cos(math.pi*(i-ctr)/n)**2*weight,3
 return current,current,0.,0.,3
def wait_for_plate(path,after):
 if after is None:return
 until=time.monotonic()+180
 while time.monotonic()<until:
  try:
   if path.stat().st_mtime_ns>=after:
    with path.open('rb') as f:
     f.seek(-2,2)
     if f.read(2)==bytes((255,217)):return
  except (FileNotFoundError,OSError):pass
  time.sleep(.2)
 raise RuntimeError(f'The new render has yet to reach {path}')
def finish(proof):
 cv2.setNumThreads(1)
 scratch=Path('/tmp/ds-undergrowth');frames=output/'Plates';dest=(scratch/'Review' if proof else output/'MasterFrames');dest.mkdir(parents=True,exist_ok=True)
 optics=None;beats=music['beats'];rendered=0
 forest_after=Path(sys.argv[sys.argv.index('--fresh')+1]).stat().st_mtime_ns if '--fresh' in sys.argv else None
 tunnel_after=Path(sys.argv[sys.argv.index('--fresh-tunnel')+1]).stat().st_mtime_ns if '--fresh-tunnel' in sys.argv else None
 lo,hi=map(int,sys.argv[sys.argv.index('--frames')+1].split(',')) if '--frames' in sys.argv else (0,count)
 for i in range(lo,hi,24 if proof else 1):
  s,d,z,g,style=cues(i);name=f'{i:06d}.jpeg';path=dest/name
  sfile=frames/s/name;dfile=frames/d/name
  if s=='Tunnel' or d=='Tunnel':wait_for_plate(frames/'Tunnel'/name,tunnel_after)
  if s=='Forest' or d=='Forest':wait_for_plate(frames/'Forest'/name,forest_after)
  assert sfile.exists() and dfile.exists(),(i,s,d)
  fade=min(1.,(i+1)/22.,(count-1-i)/11.);fade=max(0.,fade)
  if s==d and fade==1:
   if not path.is_symlink() or path.readlink()!=sfile:
    path.unlink(missing_ok=True);path.symlink_to(sfile)
   continue
  a=cv2.imread(str(sfile));b=cv2.imread(str(dfile)) if s!=d else a
  if proof:a=cv2.resize(a,(960,406),interpolation=cv2.INTER_AREA);b=cv2.resize(b,(960,406),interpolation=cv2.INTER_AREA)
  if optics is None:optics=Optics(a.shape[1],a.shape[0])
  t=i/24;j=max(0,bisect.bisect_right(beats,t)-1);beat=math.exp(-abs(t-beats[j])*10.)
  img=optics.print_frame((a,b),t,z,g,fade,beat,style,int(s=='Forest'))
  if path.is_symlink():path.unlink()
  assert cv2.imwrite(str(path),img,[cv2.IMWRITE_JPEG_QUALITY,96]);rendered+=1
  if rendered%400==0:print('Developed',rendered,'blended frames, timeline',round(i/24,1),flush=True)
 print('Optical edit complete',rendered,flush=True)
 if proof or '--frames' in sys.argv:return
 from songbook import write,optional_captions
 lyrics=source/'Distant_Soul.srt';write(source,lyrics)
 song='/home/jasonr/Music/AetherMecha/Distant Soul.mp3'
 temporary=output/'.Distant_Soul_Encoding.mp4';film=output.parent/'Distant_Soul_Undergrowth_Cut.mp4'
 chapterfile=scratch/'chapters.ffmeta'
 chapters=[(0,'Two distant signals'),(67.3,'Underneath the stone'),(108.6,'The buried arcade'),(162.6,'Roots in the line'),(201.4,'Across the veil'),(224.,'The pump gallery'),(277.7,'A distant soul'),(307.6,"Don’t wake just yet")]
 chapterfile.write_text(';FFMETADATA1\n'+''.join(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(a*1000)}\nEND={round(b*1000)}\ntitle={title}\n' for (a,title),b in zip(chapters,[s for s,_ in chapters[1:]]+[music['duration']])))
 subprocess.run(['ffmpeg' ,'-nostdin','-v','error','-y','-framerate','24','-start_number','0','-i',str(dest/'%06d.jpeg'),'-i',song,'-f','ffmetadata','-i',str(chapterfile),'-i',str(lyrics),'-map_chapters','2','-map','0:v:0','-map','1:a:0','-map','3:s:0','-c:s','mov_text','-metadata:s:s:0','language=eng','-metadata:s:s:0','handler_name=Lyrics — Jay and Lhaeira','-disposition:s:0','0','-t',str(count/24),'-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','17','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','320k','-ar','48000','-metadata','title=Distant Soul — Undergrowth','-metadata','artist=jasonreek','-movflags','+faststart',str(temporary)],check=True)
 optional_captions(temporary);temporary.replace(film);print(film,flush=True)
if __name__=='__main__':finish('--proof' in sys.argv)
