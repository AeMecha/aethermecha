from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage_breeze as s
s.stage(s.B+'/L_OpeningDream',[s.B+'/Edit/LS_OpeningDream',s.B+'/Edit/LS_OpeningDream_Clean'])
s.presets()
print('SOFT FILM READY')
