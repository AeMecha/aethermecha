"""Grade half-float linear Rec.709 EXRs through one ACES SDR display transform.
The intermediate master is 10-bit ProRes 422 HQ with the original stereo mix."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import functools, subprocess, sys, time, json
import OpenImageIO as oiio
import PyOpenColorIO as ocio
import numpy as np
from PIL import Image,ImageDraw
here=Path(__file__).resolve().parent
root=Path('/mnt/MECHA/AetherMecha/Renders/RefluxCity/OpeningDream/CinematicFinish')
before=root.parent/'BoardingBay'/'FramesReview'
mix=here.parents[1]/'Source/OpeningDream_CanopySeal_Mix.wav'
sys.path.insert(0,str(here.parent))
from photography import shots
cuts=sorted((round(a*24),round(b*24),name) for a,b,name in shots)
# Exposure in stops, followed by linear RGB printer-light trims. Every cut has a stable grade.
grades={
    '01':(.02,(1.01,1.,.99)), '01b':(.06,(1.015,1.,.99)), '02':(.02,(1.,1.,1.01)),
    '03':(-.05,(1.015,1.,.985)), '03a':(-.05,(1.015,1.,.985)), '03b':(-.05,(1.015,1.,.985)),
    '03c':(-.05,(1.015,1.,.985)), '03d':(-.05,(1.015,1.,.985)), '04':(-.05,(.99,1.,1.015)),
    '05':(.04,(.99,1.,1.012)), '05a':(.09,(1.01,1.,.985)), '05a2':(.09,(1.01,1.,.985)),
    '05b':(-.04,(.995,1.,1.013)), '05c':(-.04,(.995,1.,1.013)), '06':(.02,(1.,1.,1.01)),
    '07':(-.09,(.995,1.,1.015)), '08':(.02,(1.,1.,1.01)), '09':(.04,(1.012,1.,1.003)), '11':(0.,(1.,1.,1.))}
config=ocio.Config.CreateFromBuiltinConfig('cg-config-v2.2.0_aces-v1.3_ocio-v2.4')
oiio.attribute('threads',2)
@functools.lru_cache(None)
def processor(exposure,trim):
    balance=ocio.MatrixTransform.Scale([2**exposure*v for v in trim]+[1.])
    display=ocio.DisplayViewTransform(src='Linear Rec.709 (sRGB)',display='Rec.1886 Rec.709 - Display',view='ACES 1.0 - SDR Video')
    group=ocio.GroupTransform();group.appendTransform(balance);group.appendTransform(display)
    return config.getProcessor(group).getDefaultCPUProcessor()
def rgb(path):
    inp=oiio.ImageInput.open(str(path))
    if not inp:raise RuntimeError(str(path)+': '+oiio.geterror())
    try:
        s=inp.spec()
        assert s.channelnames[:3]==('R','G','B') and str(s.format)=='half',(path,s.channelnames,s.format)
        pixels=inp.read_image(0,0,0,3,oiio.FLOAT)
    finally:inp.close()
    if pixels is None:raise RuntimeError(str(path))
    return pixels
def graded(path,downsample=1):
    i=int(path.stem)
    label=next(n.split(' |')[0] for lo,hi,n in cuts if lo<=i<hi)
    data=rgb(path)
    if downsample>1:data=np.ascontiguousarray(data[::downsample,::downsample,:])
    processor(*grades[label]).applyRGB(data)
    return data
def compare():
    groups=[('Cockpit',761,812),('Departure',1176,1248),('City',1512,1572)]
    w,h=800,335
    output=root/'Opening_Dream_Comparison.mp4'
    draft=output.with_suffix('.partial.mp4')
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w*2}x{h+35}','-r','24','-i','pipe:0','-an','-c:v','libx264','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(draft)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    contact=Image.new('RGB',(w*2,(h+35)*3))
    try:
        for j,(name,lo,hi) in enumerate(groups):
            for i in range(lo,hi):
                a=Image.open(before/f'{i:06}.jpeg').convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
                b=Image.fromarray(np.rint(np.clip(graded(root/name/f'{i:06}.exr'),0,1)*255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
                panel=Image.new('RGB',(w*2,h+35),(17,19,22));panel.paste(a,(0,35));panel.paste(b,(w,35));d=ImageDraw.Draw(panel)
                d.text((12,10),f'Previous film   /   {name}   /   {i/24:.2f}s',fill='white')
                d.text((w+12,10),'Cinematic finish',fill='white')
                proc.stdin.write(panel.tobytes())
                if i==(lo+hi)//2:contact.paste(panel,(0,j*(h+35)))
    finally:proc.stdin.close()
    assert proc.wait()==0
    draft.replace(output)
    contact.save(root/'Opening_Dream_Comparison.jpg',quality=94)
def segment(job):
    lo,hi=job
    stage=root/'GradeSegments';stage.mkdir(exist_ok=True)
    out=stage/f'{lo:06}.mov';temp=out.with_suffix('.partial.mov')
    flags=['-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-color_range','tv']
    cmd=['ffmpeg','-y','-nostdin','-loglevel','error','-f','rawvideo','-pixel_format','rgb48le','-video_size','3840x1608','-framerate','24','-i','pipe:0','-filter_threads','2','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv422p10le','-c:v','prores_ks','-threads','4','-profile:v','3','-vendor','apl0',*flags,str(temp)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(lo,hi):
            data=graded(root/'Master'/f'{i:06d}.exr')
            np.clip(data,0,1,out=data);data*=65535;np.rint(data,out=data)
            p.stdin.write(data.astype('<u2').data)
    finally:p.stdin.close()
    if p.wait():raise RuntimeError(f'Encoding failed at {lo}')
    temp.replace(out);return out
def publish():
    work=[(i,min(i+48,1992)) for i in range(0,1992,48)]
    def available(job):
        lo,hi=job
        outfile=root/'GradeSegments'/f'{lo:06}.mov'
        newest=max((root/'Master'/f'{i:06}.exr').stat().st_mtime for i in range(lo, hi))
        if not outfile.is_file() or outfile.stat().st_mtime<max(newest, Path(__file__).stat().st_mtime):
            return False
        stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames,pix_fmt','-of','json',str(outfile)]))['streams'][0]
        return stream['pix_fmt']=='yuv422p10le' and int(stream['nb_frames'])==hi-lo
    with ProcessPoolExecutor(4) as pool:
        pending=[]
        for job in work:
            lo,hi=job
            files=[root/'Master'/f'{i:06}.exr' for i in range(lo,hi)]
            # MRQ flushes each shot. Give the last compressed scanline block time to reach disk.
            while not all(f.is_file() for f in files) or min(time.time()-f.stat().st_mtime for f in files)<2:
                time.sleep(2)
            if not available(job):pending.append(pool.submit(segment,job))
            if len(pending)>=5:pending.pop(0).result()
        for result in pending:result.result()
    assemble()
def assemble():
    parts=[root/'GradeSegments'/f'{lo:06}.mov' for lo in range(0,1992,48)]
    manifest=root/'GradeSegments'/'concat.txt';manifest.write_text(''.join("file '"+p.name+"'\n" for p in parts))
    mov=root/'AetherMecha_Opening_Dream_10bit.mov'
    master_draft=mov.with_suffix('.partial.mov')
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(mix),'-map','0:v','-map','1:a','-c:v','copy','-bsf:v','prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','pcm_s24le','-t','83','-movflags','+faststart+write_colr',str(master_draft)],check=True)
    mp4=root/'AetherMecha_Opening_Dream.mp4'
    viewing_draft=mp4.with_suffix('.partial.mp4')
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',str(master_draft),'-pix_fmt','yuv420p','-c:v','libx264','-threads','12','-preset','fast','-crf','16','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-c:a','aac','-b:a','320k','-movflags','+faststart+write_colr',str(viewing_draft)],check=True)
    master_draft.replace(mov);viewing_draft.replace(mp4)
if __name__=='__main__':
    {'compare':compare,'publish':publish}[sys.argv[1]]()
