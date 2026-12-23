"""Does a chorus stay on the grid?  python tools/slips.py TUNE MASTER.mp3 START_BEAT [START_BEAT ...]
For every 4 bars: which shift (-3..3 beats) fits the chart best, and by how much."""
import sys

import librosa
import numpy as np

sys.argv, args = sys.argv[:1], sys.argv[1:]
import importlib.util
import os

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beatmap.py')
src = open(p).read().rsplit('\nmain()', 1)[0]
ns = {'__file__': p, '__name__': 'beatmap'}
exec(compile(src, p, 'exec'), ns)
tune, mp3 = args[:2]
d = np.load(os.path.join(ns['book'].ROOT, 'private', 'beats', tune + '.npz'))
bt = d['beats']
y = ns['load'](mp3)
tb, tf = ns['template'](ns['book'].fc.Song(ns['book'].load(tune)))
n = len(tb)
X = []
for f, oc in (('E1', 2), ('C3', 4)):
    c = librosa.feature.chroma_cqt(y=y, sr=22050, hop_length=512, fmin=librosa.note_to_hz(f), n_octaves=oc, bins_per_octave=36)
    c = np.cumsum(np.pad(c, ((0, 0), (1, 0))), 1)
    fr = np.clip((bt * 22050 / 512).astype(int), 0, c.shape[1] - 1)
    X.append(ns['norm'](((c[:, fr[1:]] - c[:, fr[:-1]]) / np.maximum(np.diff(fr), 1)).T))
for s in map(int, args[2:]):
    out = []
    for k in range(0, n, 16):
        sc = []
        for sh in range(-3, 4):
            a = s + k + sh
            sc.append((X[0][a:a + 16] * tb[k:k + 16]).mean() + (X[1][a:a + 16] * tf[k:k + 16]).mean() if a >= 0 and a + 16 <= len(X[0]) else -9)
        i = int(np.argmax(sc))
        out.append('%+d(%.2f/%.2f)' % (i - 3, sc[i], sc[3]))
    iv = np.diff(bt[s:s + n + 1])
    print(tune, s, '%.2f' % bt[s], ' '.join(out), '| beat len %.3f-%.3f' % (iv.min(), iv.max()), flush=True)
