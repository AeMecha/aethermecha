"""Re-letter the existing transit artwork using its original layouts, at full atlas resolution."""
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parents[1]/'Source/AzureGate'
def template(file,changes,stop=None):
    text=(here.parent/file).read_text()
    if stop:text=text[:text.index(stop)]
    for old,new in changes:
        assert old in text,old
        text=text.replace(old,new)
    if file=='platform_lettering.py':
        text=text[:text.index("for name,word,col")]
        text=text.replace("    strip=Image.new","    if name!='Line':return\n    strip=Image.new")
        text=text.replace("    im=Image.new('RGB',(2048,512)", "    if name!='AzureGate':continue\n    im=Image.new('RGB',(2048,512)")
    exec(compile(text,str(here.parent/file),'exec'),{'__file__':str(here.parent/file)})
template('platform_lettering.py',[
 ("source=Path(__file__).resolve().parents[1]/'Source'","source=Path("+repr(str(out))+")"),
 ("'04','KILN','GATE'","'04','AZURE','GATE'"),("'KilnGate','LOWER TRANSIT','KILN GATE'","'AzureGate','LOWER TRANSIT','AZURE GATE'"),
 ("'04  /  KILN',amber","'04  /  AZURE GATE',ice"),("ink=(225,230,216); ice=(109,183,224)","ink=(133,182,248); ice=(63,135,242)")])
template('gate_notices.py',[("s=Path(__file__).resolve().parents[1]/'Source'","s=Path("+repr(str(out))+")"),('KILN GATE  /  TRANSIT','AZURE GATE  /  TRANSIT'),('(194,214,232)','(126,173,239)')])
template('KilnFoundry/dial_art.py',[("out=Path(__file__).resolve().parents[2]/'Source/KilnFoundry'","out=Path("+repr(str(out))+")"),("'KG / '","'AG / '"),('KILN GATE / INTERLOCKS','AZURE GATE / INTERLOCKS'),("'04 / KILN',104","'04 / AZURE GATE',74"),("'KG-17'","'AG-17'")])
