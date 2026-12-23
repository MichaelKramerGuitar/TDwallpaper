"""Sound and mic signals for the walks in beatmaps/ (run where the recordings are).
    python tools/cut_media.py MP3_DIR RAW_AUDIO_DIR ID [ID ...]   -> private/tunes/ID.wav, ID_mics.json"""
import json
import os
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = 24000
mp3, raw = sys.argv[1:3]
w = np.hanning(1024).astype(np.float32)
f = np.fft.rfftfreq(1024, 1 / R)
for t in sys.argv[3:]:
    m = json.load(open(os.path.join(ROOT, 'beatmaps', t + '.json')))
    b0, b1 = m['beats'][0], m['beats'][-1]
    out = os.path.join(ROOT, 'private', 'tunes', t)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % b0, '-t', '%.3f' % (b1 - b0), '-i', os.path.join(mp3, m['source']),
                    '-af', 'afade=t=in:d=0.004', '-ar', '48000', '-c:a', 'pcm_s16le', out + '.wav'], check=True)
    rec, off = m['raw_offset']['recording'], m['raw_offset']['raw_minus_master']
    a = max(0, b0 - 2)
    d = {'t0_master': a, 'fps': 60}
    for tr in ('Tr1', 'Tr2'):
        x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off + a), '-t', str(b1 - a + 4), '-i',
                                          os.path.join(raw, rec, '%s_%s.WAV' % (rec, tr)), '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'],
                                         capture_output=True).stdout, np.float32)
        h = R // 60
        n = (len(x) - 1024) // h
        P = np.concatenate([np.abs(np.fft.rfft(np.stack([x[i * h:i * h + 1024] for i in range(k, min(k + 2000, n))]) * w)) ** 2
                            for k in range(0, n, 2000)])
        for nm, lo, hi in (('low', 40, 200), ('mid', 200, 1200), ('high', 3000, 11500)):
            db = 10 * np.log10(P[:, (f >= lo) & (f < hi)].sum(1) + 1e-9)
            p, q = np.percentile(db, 5), np.percentile(db, 99)
            d['%s_%s' % (tr, nm)] = [round(float(v), 3) for v in np.clip((db - p) / (q - p), 0, 1)]
    json.dump(d, open(out + '_mics.json', 'w'))
    print(t, '%.2f s' % (b1 - b0), len(d['Tr1_mid']), flush=True)
