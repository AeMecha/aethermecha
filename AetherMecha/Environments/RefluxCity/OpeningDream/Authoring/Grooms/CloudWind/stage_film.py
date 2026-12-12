from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cloud_stage as s
s.stage(s.B+'/L_OpeningDream',[s.B+'/Edit/LS_OpeningDream',s.B+'/Edit/LS_OpeningDream_Clean'])
print('CLOUD FILM READY')
