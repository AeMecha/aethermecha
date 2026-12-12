"""Deliver one continuous passage: the lead-in, first accent and the crane across the crowd."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
from conform_review import FRAMES,MIX,OUT,COLOR,JPEG_TO_TV,ff
from verify_movie import samples,correlation

start=3135
frames=480
name='Sensual_Prime_Hologram_Mix_First_Kick.mp4'
def main():
    with tempfile.TemporaryDirectory(dir=OUT,prefix='.first-kick-') as temporary:
        dest=Path(temporary)/name
        ff('-framerate',24,'-start_number',start,'-i',FRAMES,'-ss',start/24,'-i',MIX/'HouseMix.wav',
           '-map','0:v:0','-map','1:a:0','-t',frames/24,'-map_chapters','-1','-vf',JPEG_TO_TV,
           *COLOR,'-c:v','libx264','-preset','fast','-crf','18','-c:a','aac','-b:a','256k','-movflags','+faststart',dest)
        streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',dest]))['streams']
        assert int(streams[0]['nb_frames'])==frames and abs(float(streams[1]['duration'])-20)<.001
        assert correlation(samples(dest,1,15),samples(MIX/'HouseMix.wav',start/24+1,15))>.97
        os.replace(dest,OUT/name)
        print(OUT/name)
if __name__=='__main__':main()

