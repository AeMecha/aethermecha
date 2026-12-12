from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import stage_breeze as s
s.stage(s.B+'/PortraitReview/L_PortraitReview',[s.B+'/PortraitReview/LS_PortraitReview']);s.presets()
print('SOFT REVIEW READY')
