"""Prepare the alternate Ryder recording with the bar perspective and matching phonemes."""
from pathlib import Path
import gzip,json,subprocess,sys
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
from bar_timing import RYDER_RECORDING
source=Path(__file__).resolve().parents[1]/'Source'

def run():
    take=source/RYDER_RECORDING
    x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(take),'-ac','1','-ar','48000','-f','f32le','-']),'<f4')
    # Match the preceding take's integrated speech level before room reflections.
    x=x*(.04795/np.sqrt(np.mean(x*x)))
    write(source/'Ryder_Order.wav',48000,np.rint(np.clip(x,-.98,.98)*32767).astype('<i2'))
    lip=source/'Ryder_Order_Mouth.json'
    subprocess.run(['/mnt/MECHA/Applications/Rhubarb-Lip-Sync-1.14.0-Linux/rhubarb','-q','-f','json','-o',str(lip),str(source/'Ryder_Order.wav')],check=True)
    cues=json.loads(lip.read_text());cues['metadata']['soundFile']=take.name;lip.write_text(json.dumps(cues,indent=2)+'\n')
    # Preserve every existing bone, blink and smile. Only the five speech curves change.
    from performance import bake
    import performance
    rig=json.loads((performance.club/'Chuck_exit_rig.json').read_text())['bones']
    previous=json.load(gzip.open(source/'Ryder.json.gz','rt'));bake('Ryder',rig)
    updated=json.load(gzip.open(source/'Ryder.json.gz','rt'))
    for vowel in 'AIUEO':previous['face']['Fcl_MTH_'+vowel]=updated['face']['Fcl_MTH_'+vowel]
    with gzip.open(source/'Ryder.json.gz','wt') as fp:json.dump(previous,fp,separators=(',',':'))
    import rail_sound

if __name__=='__main__':run()
