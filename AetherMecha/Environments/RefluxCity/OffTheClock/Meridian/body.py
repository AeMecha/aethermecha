"""Review full-body solves. Expose the whole area swept by the moving arms."""
from review import *
from trials import tests

clips=["BodyPlayer","BodyWrench","BodyPress","BodyStride","BodyTaste"]
target=out/"Neutral_performance.mp4"
with sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24","-s","800x450","-r","24","-i","-","-c:v","libx264","-pix_fmt","yuv420p","-crf","15","-movflags","+faststart",str(target)],stdin=sp.PIPE) as enc,ThreadPoolExecutor(4) as pool:
    for key in clips:
        unit,a,b=tests[key]
        for k,data in enumerate(pool.map(develop,[(key,n) for n in range(a,b)]),a):
            im=Image.fromarray(data).resize((800,450))
            ImageDraw.Draw(im).text((14,14),f"{unit[5:].upper()}      {k:03}",fill="white")
            enc.stdin.write(im.tobytes())
    enc.stdin.close()
    assert enc.wait()==0
