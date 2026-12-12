"""Interpret framewise evidence from the production English phone model for a sung lead."""
from pathlib import Path
import importlib.util
import numpy as np
from scipy.ndimage import gaussian_filter1d
from geography import SETS

def frame_shapes(t):
    source=SETS/'RefluxCity/DreamsTunnel/Authoring/vocal_phones.py'
    spec=importlib.util.spec_from_file_location('dreams_vocal_analysis',source)
    analysis=importlib.util.module_from_spec(spec);spec.loader.exec_module(analysis)
    analysis.cache=Path.home()/'.cache/aethermecha/nightwood'
    _,_,vocab,post=analysis.evidence()
    k=np.clip(np.rint((t+.023)*100).astype(int),0,len(post)-1)
    post=gaussian_filter1d(post,2.2,axis=0)[k]
    groups=[('AA AH AE AY AW',(.77,.06,.015,.12,.035)),('IY IH Y',(.04,.79,.015,.15,.005)),
            ('UW UH W',(.04,.01,.82,.01,.12)),('EH EY',(.16,.11,.005,.71,.015)),
            ('AO OW OY',(.12,.005,.09,.015,.77)),('ER R',(.23,.09,.12,.11,.28))]
    vowels=np.zeros((len(t),5));mass=np.zeros(len(t))
    for names,shape in groups:
        strength=post[:,[vocab[s] for s in names.split()]].sum(1)
        vowels+=np.outer(strength,shape);mass+=strength
    closed=post[:,[vocab[s] for s in ('M','P','B')]].sum(1)
    narrow=post[:,[vocab[s] for s in ('S','Z','SH','F','V','TH','DH','CH','JH','T','D')]].sum(1)
    silence=post[:,vocab['[SIL]']]
    return vowels/np.maximum(mass,.0001)[:,None],mass,closed,narrow,silence
