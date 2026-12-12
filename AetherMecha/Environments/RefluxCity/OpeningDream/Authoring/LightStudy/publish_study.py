"""Build the comparison from matching native frames and the same ACES display transform."""
from pathlib import Path
import sys,subprocess,tempfile
import numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'PortraitReview'))
import comparison
grade=comparison.grade
out=grade.root.parent/'LightStudy';film=out.parent/'SmoothBreeze'/'Master'
cuts=[('Cab',789,828,816,'0:34   Canopy seal'),('Jay',1304,1390,1344,'0:56   Jay sees the station'),('City',1536,1656,1608,'1:07   Reflux City')]
def board():
    w,h,gap=1100,461,8
    board=Image.new('RGB',(2*w+gap,70+3*(h+42)),(18,20,24));d=ImageDraw.Draw(board)
    for col,title in enumerate(('Current cut','Lighting and composition study')):
        d.text((col*(w+gap)+15,19),title,fill=(244,243,239),font=comparison.font(28,True))
    for j,(name,lo,hi,k,label) in enumerate(cuts):
        y=70+j*(h+42)
        d.text((15,y+7),label,font=comparison.font(20),fill=(209,210,211))
        for i,directory in enumerate((film,out/name)):
            frame=comparison.display_image(directory/f'{k:06}.exr')
            board.paste(frame.resize((w,h),Image.Resampling.LANCZOS),(i*(w+gap),y+42))
    board.save(out/'Opening_Dream_Lighting_Comparison.jpg',quality=95,subsampling=0,icc_profile=comparison.profile)
def reel():
    flags=['-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv']
    with tempfile.TemporaryDirectory() as folder:
        folder=Path(folder);frames=0
        # Encode a continuous video stream so each shot lands on its original frame.
        video=folder/'video.mp4';args=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb48le','-s','1920x804','-r','24','-i','pipe:0','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p','-filter_threads','2','-c:v','libx264','-preset','fast','-crf','16','-threads','5',*flags,str(video)]
        encoder=subprocess.Popen(args,stdin=subprocess.PIPE);audios=[]
        try:
            for name,lo,hi,*_ in cuts:
                for f in range(lo,hi):
                    data=grade.graded(out/name/f'{f:06}.exr');np.clip(data,0,1,out=data);data*=65535;np.rint(data,out=data)
                    encoder.stdin.write(data.astype('<u2').data)
                dur=(hi-lo)/24;frames+=hi-lo;wav=folder/(name+'.wav')
                af=f'afade=t=in:st=0:d=0.065,afade=t=out:st={dur-.10}:d=0.10'
                subprocess.run(['ffmpeg','-v','error','-y','-ss',str(lo/24),'-i',str(grade.mix),'-t',str(dur),'-af',af,'-c:a','pcm_s24le',str(wav)],check=True);audios.append(wav.name)
        finally:encoder.stdin.close()
        if encoder.wait():raise RuntimeError('Study render encode failed')
        manifest=folder/'excerpts.txt';manifest.write_text(''.join(f"file '{a}'\n" for a in audios))
        target=out/'Opening_Dream_Lighting_Study.mp4';tmp=target.with_suffix('.partial.mp4')
        subprocess.run(['ffmpeg','-v','error','-y','-i',str(video),'-f','concat','-safe','0','-i',str(manifest),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-t',str(frames/24),'-movflags','+faststart',str(tmp)],check=True)
        tmp.replace(target)
if __name__=='__main__':
    board()
    if 'board' not in sys.argv:reel()
