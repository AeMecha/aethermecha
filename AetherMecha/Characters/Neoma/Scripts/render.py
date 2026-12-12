from pathlib import Path
exec(Path(__file__).with_name('studio.py').read_text())
for n,v in [('Front',(0,-1,.012)),('Profile',(1,-.025,.012)),('Back',(0,1,.012))]:
 shot(n,(0,.009,.822),v,1.77,(720,960))
shot('Face',(0,.005,1.489),(.32,-1,.08),.365,(840,780))
shot('Dress',(0,0,.995),(.27,-1,.07),.79,(750,840))
shot('Sandals',(0,-.028,.062),(.64,-1,.54),.315,(840,620))
