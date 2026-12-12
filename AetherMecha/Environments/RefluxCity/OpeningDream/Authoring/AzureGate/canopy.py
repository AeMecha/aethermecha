"""Bend new neon around the existing cabinet mounts."""
from pathlib import Path
here=Path(__file__).resolve().parent
prior=here.parent/'neon_works.py'
source=prior.read_text().split("g=Batch();truss(16.2")[0]
ctx={'__file__':str(prior)}
exec(compile(source,str(prior),'exec'),ctx)
ctx['out']=here.parents[1]/'Source/AzureGate'
ctx['letters'].update(U=['04 01 10 30 41 44'],Z=['04 44 00 40'])
exec("""g=Batch();truss(16.2,2.25);word('AZURE GATE',1.66,-.83,'NeonRose')
for x in [-6.8,6.8]:tube((x,.15,-1.17),(x,.15,-2.09),.14,'Iron',8)
g.save('SM_Neon_AzureGate')""",ctx)
