"""Follow a rubato chorus: where does each chord of the chart start?  Viterbi over chroma, no grid assumed.
    python tools/rubato.py CHART MASTER.mp3 T0 T1   -> seconds of every bar, saved to private/beats/CHART_rubato.npz"""
import os
import sys

import librosa
import numpy as np

p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'beatmap.py')
ns = {'__file__': p, '__name__': 'beatmap'}
exec(compile(open(p).read().rsplit('\nmain()', 1)[0], p, 'exec'), ns)
chart, src, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
song = ns['book'].fc.Song(ns['book'].load(chart))
ev = []
for st, dur, ch, *_ in song.events:                                     # merge a chord that carries on
    if ev and ev[-1][2].symbol == ch.symbol:
        ev[-1][1] += dur
    else:
        ev.append([st, dur, ch])
y = ns['load'](src)[int(t0 * 22050):int(t1 * 22050)]
h = librosa.effects.harmonic(y, margin=2.)
F = [librosa.feature.chroma_cqt(y=h, sr=22050, hop_length=512, fmin=librosa.note_to_hz(f), n_octaves=o, bins_per_octave=36) for f, o in (('E1', 2), ('C3', 4))]
hop = 6                                                                   # ~0.14 s steps
F = [np.array([f[:, i:i + hop].mean(1) for i in range(0, f.shape[1] - hop, hop)]) for f in F]
dt = hop * 512 / 22050
X = [ns['norm'](f) for f in F]
n, T = len(ev), len(X[0])
S = np.zeros((n, T))
for k, (st, dur, ch) in enumerate(ev):
    b, f = np.zeros(12), np.zeros(12)
    b[ns['pc'](getattr(ch, 'bass', None) or ch.root)] = 1
    for tn, *_ in ch.tones:
        f[ns['pc'](tn)] = 1
    S[k] = (X[0] * ns['norm'](b)).mean(1) * .8 + (X[1] * ns['norm'](f)).mean(1)
C = np.concatenate([np.zeros((n, 1)), np.cumsum(S, 1)], 1)
per = (t1 - t0) / song.chorus_beats                                       # average seconds a beat
best = np.full((n + 1, T + 1), -1e9)
back = np.zeros((n + 1, T + 1), int)
best[0, 0] = 0
for k in range(n):
    m = ev[k][1] * per / dt
    for e in range(1, T + 1):
        for s in range(max(0, int(e - 2.2 * m)), max(0, int(e - .45 * m)) + 1):
            if best[k, s] > -1e8:
                v = best[k, s] + C[k, e] - C[k, s] - 6.0 * np.log((e - s) / m) ** 2
                if v > best[k + 1, e]:
                    best[k + 1, e], back[k + 1, e] = v, s
e, cuts = T, [T]
for k in range(n, 0, -1):
    e = back[k, e]
    cuts.append(e)
cuts = cuts[::-1]
o = librosa.onset.onset_strength(y=y, sr=22050, hop_length=256)
times = [t0]
for k, c in enumerate(cuts[1:-1]):                                        # snap to the strongest attack nearby
    a, b = int((c * dt - .3) * 22050 / 256), int((c * dt + .3) * 22050 / 256)
    times.append(t0 + (max(a, 0) + int(np.argmax(o[max(a, 0):b]))) * 256 / 22050)
times.append(t1)
for (st, dur, ch), a, b, k in zip(ev, times, times[1:], range(n)):
    print('%-12s beat %5.1f  %6.2f - %6.2f  (%.1f s, %.0f bpm)  fit %.2f' % (ch.symbol, st, a, b, b - a, 60 * dur / (b - a), S[k, cuts[k]:cuts[k + 1]].mean()))
beats = np.interp(np.arange(int(song.chorus_beats) + 1), [e[0] for e in ev] + [song.chorus_beats], times)
np.savez(os.path.join(ns['book'].ROOT, 'private', 'beats', chart + '_rubato.npz'), beats=beats)
