"""Per-pose anterior fabric and skin depth for the two front locks only."""
import ctypes, os, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter, gaussian_filter1d
from costume_field import frames,headspace,tc,gc
from geography import ROOT,N
work=Path(os.environ['DRAPE_WORK'])
lib=ctypes.CDLL(str(work/'surface.so'))
ptr=ctypes.c_void_p
lib.surface.argtypes=[ptr,ptr,ptr,ctypes.c_int,ptr]
for label,lo,hi in [('Forest',0,427),('Dance',1727,2252),('Strand',427,1727),('Tide',2252,3386),('Cliff',5209,6096),('Reaching',6096,6386),('Offshore',6386,7033),('Lawn',7033,N)]:
    samples=np.unique(np.minimum(np.arange(lo,hi+5,3),hi-1))
    surfaces=[]
    for f in samples:
        i=np.argmin(abs(frames-f));v=np.ascontiguousarray(headspace(i),dtype='f4');grid=np.empty((95,109),'f4')
        lib.surface(v.ctypes.data,tc.ctypes.data,gc.ctypes.data,len(tc),grid.ctypes.data)
        # A short, rounded approach at the shoulder edge. No sheet spans the armpit.
        for _ in range(12):grid=np.maximum(grid,maximum_filter(grid,3)-.95)
        gridsmooth=gaussian_filter(grid,1.7)
        surfaces.append(np.maximum(grid+.25,gridsmooth+.40))
    g=np.stack(surfaces)
    eased=gaussian_filter1d(g,1.4,axis=0,mode='nearest')
    g=np.maximum(g, eased)+.27
    with (work/(label+'.surface')).open('wb') as out:
        np.array([lo,hi,len(g)],'<i4').tofile(out)
        samples.astype('<i4').tofile(out)
        g.astype('<f4').tofile(out)
    print('SURFACE',label,len(g),flush=True)
