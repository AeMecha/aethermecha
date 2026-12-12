"""Render a neutral portrait in an isolated copy; optionally use a backed-up OpeningDream content directory."""
import argparse, os, shutil, subprocess, tempfile
from pathlib import Path

root=Path('/mnt/MECHA/UnrealProjects/AetherMecha')
engine=Path('/mnt/MECHA/Applications/UnrealEngine-5.8/Engine/Binaries/Linux/UnrealEditor-Cmd')
authoring=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('take',choices=('Before','After'))
parser.add_argument('--opening-content',type=Path,default=root/'Content/AetherMecha/Environments/RefluxCity/OpeningDream')
args=parser.parse_args()
with tempfile.TemporaryDirectory(prefix='JayPortrait-') as tmp:
 work=Path(tmp)
 shutil.copy2(root/'AetherMecha.uproject',work/'AetherMecha.uproject')
 shutil.copytree(root/'Config',work/'Config')
 for n in ('Binaries','Source','Plugins'):
  if (root/n).exists():(work/n).symlink_to(root/n,target_is_directory=True)
 # Duplicate the cinematic content. The rest of the project supplies read-only references.
 src=root/'Content';dst=work/'Content'
 for branch in ['AetherMecha','Environments','RefluxCity','OpeningDream']:
  dst.mkdir()
  for other in src.iterdir():
   if other.name!=branch:(dst/other.name).symlink_to(other,target_is_directory=other.is_dir())
  src=src/branch;dst=dst/branch
 shutil.copytree(args.opening_content,dst)
 package='/Game/AetherMecha/Environments/RefluxCity/OpeningDream';base=[str(engine),str(work/'AetherMecha.uproject')]
 env=dict(os.environ,OPENING_TAKE=args.take,OPENING_NEUTRAL_PROJECT=str(work))
 subprocess.run(base+['-run=pythonscript','-script='+str(authoring/'neutral_review.py'),'-nullrhi','-nosound','-unattended','-nop4','-abslog='+str(work/'Setup.log')],env=env,stdout=subprocess.DEVNULL,check=True)
 assert 'NEUTRAL_READY' in (work/'Setup.log').read_text(errors='replace')
 subprocess.run(base+[package+'/L_OpeningDream','-game','-RenderOffscreen','-vulkan','-windowed','-resx=960','-resy=402','-ForceRes','-unattended','-nosound','-nop4','-NoSplash','-NoVSync','-LevelSequence='+package+'/Edit/LS_OpeningDream.LS_OpeningDream','-MoviePipelineConfig='+package+'/Edit/MRQ_Opening_PortraitReview.MRQ_Opening_PortraitReview','-MoviePipelineLocalExecutorClass=/Script/MovieRenderPipelineCore.MoviePipelineInProcessExecutor','-abslog='+str(work/'Render.log')],env=env,stdout=subprocess.DEVNULL,check=True)

