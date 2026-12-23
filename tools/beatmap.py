"""Beat map for a whole tune, checked against its chart.
    python tools/beatmap.py TUNE MASTER.mp3 LOW_BPM HIGH_BPM   -> private/beats/TUNE.npz + a report of the choruses"""
import os
import subprocess
import sys

import librosa
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import book  # noqa: E402

SR, H = 22050, 256
PC = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}


def pc(n):
    return (PC[n[0]] + n.count('#') - n.count('b')) % 12


def load(src):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def norm(v):
    return (v - v.mean(-1, keepdims=True)) / (v.std(-1, keepdims=True) + 1e-9)


def template(song):
    n = int(round(song.chorus_beats))
    tb, tf = np.zeros((n, 12)), np.zeros((n, 12))
    for st, dur, ch, *_ in song.events:
        bass = getattr(ch, 'bass', None) or ch.root
        for b in range(int(st), min(n, int(np.ceil(st + dur - 1e-6)))):
            w = min(b + 1, st + dur) - max(b, st)
            tb[b, pc(bass)] += w
            for t, *_ in ch.tones:
                tf[b, pc(t)] += w
    return norm(tb), norm(tf)


def main():
    tune, src, lo, hi = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    song = book.fc.Song(book.load(tune))
    y = load(src)
    o = librosa.onset.onset_strength(y=y, sr=SR, hop_length=H)
    C = {}
    for k, f, oc in (('b', 'E1', 2), ('f', 'C3', 4)):
        C[k] = librosa.feature.chroma_cqt(y=y, sr=SR, hop_length=512, fmin=librosa.note_to_hz(f), n_octaves=oc, bins_per_octave=36)
        C[k] = np.cumsum(np.pad(C[k], ((0, 0), (1, 0))), 1)
    tb, tf = template(song)
    n = len(tb)
    best = None
    for bpm in np.arange(lo, hi + .1, 3):
        bt = librosa.beat.beat_track(onset_envelope=o, sr=SR, hop_length=H, start_bpm=bpm, tightness=300, units='time', trim=False)[1]
        fr = np.clip((bt * SR / 512).astype(int), 0, C['b'].shape[1] - 1)
        B, F = [norm(((C[k][:, fr[1:]] - C[k][:, fr[:-1]]) / np.maximum(np.diff(fr), 1)).T) for k in 'bf']
        m = len(B) - n
        if m < 1:
            continue
        S = np.array([(B[s:s + n] * tb).mean() + (F[s:s + n] * tf).mean() for s in range(m)])
        fold = np.array([S[p::n].mean() for p in range(n)])
        p = int(fold.argmax())
        z = (fold[p] - fold.mean()) / fold.std()
        if best is None or fold[p] > best[0]:
            best = (fold[p], z, bpm, bt, S, p)
    score, z, bpm, bt, S, p = best
    print(tune, 'start_bpm', bpm, 'median bpm %.1f' % (60 / np.median(np.diff(bt))), 'phase', p, 'score %.3f z %.1f' % (score, z))
    print(' best starts:', [(int(i), round(float(bt[i]), 1), round(float(S[i]), 2)) for i in np.argsort(-S)[:12]])
    print(' choruses:')
    for s in range(p, len(bt), n):
        e = min(s + n, len(bt) - 1)
        rms = 20 * np.log10(np.sqrt(np.mean(y[int(bt[s] * SR):int(bt[e] * SR)] ** 2)) + 1e-9)
        around = [round(float(S[k]), 2) for k in range(s - 2, s + 3) if 0 <= k < len(S)]
        print('  %5d  %d:%05.2f - %d:%05.2f  %.1fs  bpm %.1f  rms %.1f  fit %s' % (s, bt[s] // 60, bt[s] % 60, bt[e] // 60, bt[e] % 60, bt[e] - bt[s], 60 * (e - s) / (bt[e] - bt[s]), rms, around))
    d = os.path.join(book.ROOT, 'private', 'beats')
    os.makedirs(d, exist_ok=True)
    np.savez(os.path.join(d, tune + '.npz'), beats=bt, phase=p, S=S)


main()
