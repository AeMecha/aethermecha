from pathlib import Path
exec(Path(__file__).with_name('studio.py').read_text())
for n,v in [('Front',(0,-1,.025)),('Profile',(1,-.04,.02))]: shot('Likeness_'+n,(0,0,1.49),v,.40,(560,560))
