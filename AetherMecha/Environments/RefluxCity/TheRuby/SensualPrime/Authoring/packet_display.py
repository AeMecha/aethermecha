"""Paint the Unit 04 glass with a deterministic playback of a fictional projector capture."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root=Path(__file__).resolve().parents[1]/'Source/JayTrace'
root.mkdir(exist_ok=True)
W,H=1024,512
fonts=Path('/usr/share/fonts/truetype/ibm-plex')
def mono(size,bold=False):
    return ImageFont.truetype(str(fonts/('IBMPlexMono-SemiBold.ttf' if bold else 'IBMPlexMono-Regular.ttf')),size)
def sans(size):
    return ImageFont.truetype(str(fonts/'IBMPlexSans-SemiBold.ttf'),size)
small=mono(19);field=mono(22);packet=mono(24);heading=sans(34);detail=sans(26);heavy=mono(22,True)
cyan='#8cddd0';dim='#80a6a0';white='#d6e3da';gold='#ffbd6c'
floor='172.22.4.1';unit='172.22.4.18';other='198.51.100.27'
# The displayed bytes and decoded fields come from the same eight-byte prop record.
def record(n):
    foreign=n>=438 and n%3!=0
    opcode=0x39 if foreign else (0x12 if n%3 else 0x10)
    payload=bytes([0x52,0x58,0x04,opcode,(n>>8)&255,n&255,0,1])
    src=other if foreign else (unit if n%3==0 else floor)
    dest=unit if src!=unit else floor
    return src,dest,foreign,payload
def draw_snapshot(step):
    img=Image.new('RGB',(W,H),'#071817');d=ImageDraw.Draw(img)
    def label(x,y,string,font=field,color=white):d.text((x,y),string,font=font,fill=color,anchor='lt')
    latest=414+step;alarm=latest>=438
    samples=list(range(latest-3,latest+1))
    selected=next((n for n in reversed(samples) if record(n)[2]),latest)
    sx,dx,foreign,data=record(selected)
    d.rectangle((0,0,W,61),fill='#142f2d')
    d.rectangle((18,16,22,44),fill=cyan)
    label(36,13,'Packet monitor',heading)
    label(388,21,'UNIT 04 / OPTICAL SERVICE',small,dim)
    d.ellipse((861,23,873,35),fill=cyan);label(884,19,'CAPTURE',small,cyan)
    d.rectangle((20,72,1003,111),fill='#102622',outline='#3e6560',width=1)
    label(33,82,'FILTER',small,dim);label(141,80,'projector.bus == 4',field,cyan)
    cols=(28,129,308,547,814)
    for x,title in zip(cols,('No.','Time (s)','Source','Destination','Protocol')):label(x,123,title,small,dim)
    d.line((19,151,1004,151),fill='#34544f',width=2)
    for j,n in enumerate(samples):
        src,dst,external,payload=record(n);y=156+39*j
        if n==selected:d.rectangle((20,y,1003,y+36),fill='#493722' if external else '#1d3d36');d.rectangle((20,y,24,y+36),fill=gold if external else cyan)
        elif j%2==0:d.rectangle((20,y,1003,y+36),fill='#102320')
        ink=gold if external else white
        for x,t in zip(cols,(str(n),'%.3f'%(29+(n-410)*.337),src,dst,'RFX/1')):label(x+4,y+6,t,packet,ink)
    d.line((20,320,1004,320),fill='#4d6961',width=2)
    label(28,335,'FRAME '+str(selected),heavy,cyan)
    label(223,331,'External source' if foreign else 'Local projector bus',detail,gold if foreign else white)
    label(28,381,'Source',small,dim);label(159,378,sx,packet,gold if foreign else white)
    label(552,381,'Opcode',small,dim);label(660,378,'0x%02X'%data[3],packet,white)
    label(28,424,'Data',small,dim);label(159,422,' '.join(f'{n:02X}' for n in data),field,cyan)
    d.rectangle((0,466,W,H),fill='#16302d');label(26,479,'rx / stage-fiber',small,cyan)
    label(428,477,'OUTSIDE HOUSE NETWORK' if foreign else 'House network / link established',heavy,gold if foreign else dim)
    return img
if __name__=='__main__':
    atlas=Image.new('RGB',(4*W,8*H))
    for i in range(32):atlas.paste(draw_snapshot(i),((i%4)*W,(i//4)*H))
    atlas.save(root/'T_Unit04_PacketCapture.png')
