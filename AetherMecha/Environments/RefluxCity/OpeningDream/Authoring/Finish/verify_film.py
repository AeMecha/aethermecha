"""Verify the finished files, shot boundaries, EXR sequence and lossless stereo mix."""
from pathlib import Path
import subprocess,json
from concurrent.futures import ThreadPoolExecutor
import grade
import OpenImageIO as oiio, numpy as np
from PIL import Image,ImageDraw
root=grade.root
def probe(path,count=False):
    params=['-count_frames'] if count else []
    return json.loads(subprocess.check_output(['ffprobe','-v','error',*params,'-show_streams','-of','json',str(path)]))['streams']
def verify_video(path,codec,fmt):
    v,a=probe(path)
    assert (v['codec_name'],v['pix_fmt'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(codec,fmt,3840,1608,'24/1',1992)
    assert all(v[k]=='bt709' for k in ('color_space','color_transfer','color_primaries'))
    assert a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-83)<.001
    subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-threads','6','-i',str(path),'-map','0:v','-map','0:a','-f','null','-'],check=True)
    return {'file':path.name,'video':codec,'pixel_format':fmt,'frames':int(v['nb_frames']),'duration_s':float(v['duration']),'audio':a['codec_name']}
def hash_audio(path):
    return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-c:a','pcm_s24le','-f','hash','-hash','sha256','-'],text=True).strip()
def read_header(p):
    image=oiio.ImageInput.open(str(p));assert image,p
    try:
        s=image.spec()
        assert (s.width,s.height,str(s.format))==(3840,1608,'half') and s.channelnames[:3]==('R','G','B'),p
        return s.get_string_attribute('compression')
    finally:image.close()
def run():
    mov=root/'AetherMecha_Opening_Dream_10bit.mov'
    mp4=root/'AetherMecha_Opening_Dream.mp4'
    frames=sorted((root/'Master').glob('*.exr'))
    assert [p.name for p in frames]==[f'{i:06}.exr' for i in range(1992)]
    with ThreadPoolExecutor(8) as pool:compression=set(pool.map(read_header,frames))
    assert compression=={'piz'},compression
    assert (root/'.rail-final-installed').is_file()
    for i in range(1176,1284):assert frames[i].samefile(root/'RailFinal'/frames[i].name)
    assert len(grade.cuts)==20 and sum(hi-lo for lo,hi,n in grade.cuts)==1992
    assert all(a[1]==b[0] for a,b in zip(grade.cuts,grade.cuts[1:]))
    with ThreadPoolExecutor(2) as pool:
        results=list(pool.map(lambda args:verify_video(*args),[(mov,'prores','yuv422p10le'),(mp4,'h264','yuv420p')]))
    audio_hash=hash_audio(mov);assert audio_hash==hash_audio(grade.mix)
    c,=probe(root/'Opening_Dream_Comparison.mp4',True)
    assert c['nb_read_frames']=='183' and c['avg_frame_rate']=='24/1'
    sheet=Image.new('RGB',(4*410,5*198))
    for idx,(lo,hi,title) in enumerate(grade.cuts):
        f=int((lo+hi)*.5)
        pix=grade.graded(frames[f],4)
        assert np.isfinite(pix).all() and np.max(pix)>.1,(f,title)
        thumb=Image.fromarray(np.rint(np.clip(pix,0,1)*255).astype('uint8')).resize((410,172))
        x,y=410*(idx%4),198*(idx//4)
        sheet.paste(thumb,(x,y));ImageDraw.Draw(sheet).text((x+5,y+176),f'{f/24:05.2f}s   {title}',fill='white')
    sheet.save(root/'Shot_Review.jpg',quality=92)
    report={'master_sequences':results,'exr_frames':len(frames),'exr_compression':list(compression),'rate':'24/1','camera_cuts':len(grade.cuts),'comparison_frames':183,'mix_pcm24_hash':audio_hash}
    (root/'Verification.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
if __name__=='__main__':run()
