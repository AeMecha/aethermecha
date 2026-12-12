"""Publish the independent 24 fps Lock Nine cut from its Unreal Movie Render Queue plates."""
import argparse
import os
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import av
import numpy as np
from PIL import Image

from relief_standalone_edit import FRAMES

home = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(home.parent / 'SensualPrime/Authoring'))
from conform_review import OUT, JPEG_TO_TV, encode, ff


def publish(plates):
    soundtrack = home / 'Source/Relief/LockNine_ContactMix.wav'
    for frame in range(FRAMES):
        if not (plates / f'{frame:06}.jpeg').is_file():
            raise FileNotFoundError(plates / f'{frame:06}.jpeg')
    with wave.open(str(soundtrack), 'rb') as source:
        assert source.getframerate() == 48000 and source.getnchannels() == 2
        assert source.getnframes() == FRAMES * 2000
        reference = np.frombuffer(source.readframes(source.getnframes()), '<i2')
    # Keep all intermediates on the delivery filesystem for an atomic final replace.
    with tempfile.TemporaryDirectory(prefix='.lock-nine-', dir=OUT) as scratch:
        work = Path(scratch)
        picture = work / 'picture.mp4'
        movie = work / 'Lock_Nine.mp4'
        grade = JPEG_TO_TV + ",drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='eq(n,0)'"
        encode(picture, '-framerate', 24, '-start_number', 0, '-i', plates/'%06d.jpeg',
               '-frames:v', FRAMES, '-vf', grade)
        ff('-i', picture, '-i', soundtrack, '-map', '0:v:0', '-map', '1:a:0',
           '-c:v','copy','-c:a','aac','-b:a','320k','-movflags','+faststart',
           '-metadata','title=Lock Nine | The Pump Exchange',
           '-metadata','comment=Anatomical meshes adapted from BodyParts3D, The Database Center for Life Science (https://lifesciencedb.jp/bp3d/). Revenant facial mesh and eye layers adapted from the VRoid Project character Vivi (ビビ). Additional character assets from Microsoft Rocketbox (Copyright 2020 Microsoft, MIT). Bone and muscle adaptations licensed CC BY-SA 2.1 JP (https://creativecommons.org/licenses/by-sa/2.1/jp/).', movie)
        probes = {640,654,670,732,737,745,878,945,965,1188,1213,41, 245, 268, 285, 350, 351, 421, 455, 579, 602, 711, 729, 811, 1039, 1059, 1078, 1174, 1220, 1325}
        probes.update({58, 66, 409, 438, 445, 464, 477, 486, 516, 526, 540, 548, 622, 631, 845, 869, 884, 1142, 69, 83, 94, 1450, 1462, 1475, 1483, 1021, 1085, 1098, 1106, 1135})
        # Verify the rebuilt opening, blast continuity, and both inspection portraits.
        probes.update({45, 72, 90, 131, 142, 1097, 1102, 1111, 1369, 1675, 1690})
        probes.update({189,197,202,207,966,967,973,980,1334,1342,1345,1359,1362})
        with av.open(str(movie)) as mux:
            v = mux.streams.video[0]
            assert (v.width, v.height, v.average_rate, v.frames) == (1920, 1080, 24, FRAMES)
            count = 0
            for f in mux.decode(v):
                assert f.pts * f.time_base * 24 == count
                if count in probes:
                    source = np.asarray(Image.open(plates / f'{count:06}.jpeg'), dtype='int16')
                    decoded = f.to_ndarray(format='rgb24').astype('int16')
                    assert np.abs(source-decoded).mean() < 7., count
                count += 1
            assert count == FRAMES
        decoded = subprocess.check_output(['ffmpeg','-v','error','-i',str(movie),'-map','0:a:0',
                                            '-f','s16le','-'])
        pcm = np.frombuffer(decoded,'<i2')[:len(reference)]
        correlation = np.corrcoef(reference,pcm)[0,1]
        assert len(pcm) == len(reference) and correlation > .995, correlation
        os.replace(movie, OUT / movie.name)
        print(f'Published {count} frames, audio correlation {correlation:.5f}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plates', type=Path, nargs='?', default=OUT/'LockNineStandaloneFrames')
    publish(parser.parse_args().plates)
