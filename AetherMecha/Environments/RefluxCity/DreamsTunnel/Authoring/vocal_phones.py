"""Measure framewise English phone evidence on the separated Jay vocal at 10 ms.

Analysis-only weights: charsiu/en_w2v2_fc_10ms, e9bf8dd314313fc57f6e4d0b5425bde4bbeac80f.
This checkpoint uses wav2vec2 CTC module names with a framewise classification loss.
"""
from pathlib import Path
import json
import hashlib
import numpy as np
from scipy.io import wavfile

cache = Path.home()/'.cache/aethermecha/jay-dreams'
model_dir = cache/'phones'

def evidence():
    import torch
    from transformers import Wav2Vec2ForCTC
    wav = cache/'vocal.wav'
    tag = hashlib.sha256(wav.read_bytes()).hexdigest()[:16]
    save = model_dir/f'posterior_{tag}.npy'
    sr, pcm = wavfile.read(wav)
    assert sr == 16000 and pcm.ndim == 1
    samples = pcm.astype('float32')/32768.
    vocab = json.loads((model_dir/'vocab.json').read_text())
    if save.is_file():
        return samples,sr,vocab,np.load(save)
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model,info = Wav2Vec2ForCTC.from_pretrained(str(model_dir),output_loading_info=True)
    assert not info['missing_keys'],info
    model.to(device).eval()
    hop = sr//100
    post = np.zeros(((len(samples)+hop-1)//hop,len(vocab)),np.float32)
    with torch.inference_mode():
        for i in range(0,len(post),1000):
            left = max(0,i-130)
            right = min(len(post),i+1130)
            x = torch.from_numpy(samples[left*hop:right*hop]).to(device)
            x = (x-x.mean())/(x.std()+1e-7)
            logits = model(x[None]).logits[0].float().softmax(-1).cpu().numpy()
            use = np.arange(i,min(i+1000,len(post)))
            # A receptive field of 400 samples places each estimate 12.5 ms
            # after the beginning of its window, with one estimate per 10 ms.
            post[use] = logits[np.clip(use-left-1,0,len(logits)-1)]
    np.save(save,post)
    return samples,sr,vocab,post

if __name__=='__main__':
    x,sr,v,p=evidence()
    print('PHONE EVIDENCE',p.shape,[round(float(a),3) for a in np.percentile(p.max(1),[10,50,90])])
