"""The tune as textures and numbers, for TouchDesigner (Script TOP callbacks + the clock).

chords texture, 640 x 5 (4 columns a beat): row 0 root (long melt), 1 root (short melt), 2-4 the other chord tones.
mics texture, 1280 x 2 (16 columns a beat): r = guitar/bass mic mids, g = drum mic highs, b = drum attacks, a = lows.
"""
import os
import sys

import numpy as np

_M = {}


def music():
    if 'm' not in _M:
        t = os.path.join(project.folder, 'tools')
        if t not in sys.path:
            sys.path.insert(0, t)
        import look
        m = look.Music('dysphunktional', os.path.join(project.folder, 'private', 'pilot', 'mics.json'))
        b = np.arange(2560) / 16.0
        hi = m.env('Tr2_high', b)
        hit = look.smooth(np.clip((hi - m.env('Tr2_high', b - .16)) * 3.2, 0, 1), .05, .8)
        _M.update(m=m, mics=np.stack([m.env('Tr1_mid', b), hi, hit, m.env('Tr1_low', b)], 1).astype(np.float32),
                  rel=m.beats - m.beats[0])
        q = np.arange(640) / 4.0
        rows = [m.colour(q, m.root, 2.5), m.colour(q, m.root, 1.0)] + [m.colour(q, m.tones[:, k], 1.0) for k in range(3)]
        _M['chords'] = np.dstack([np.stack(rows), np.ones((5, 640), np.float32)]).astype(np.float32)
    return _M


def beat_at(seconds):
    m = music()
    return float(np.interp(seconds, m['rel'], np.arange(len(m['rel'])))) % 160.0


def sample(table, beat, per):
    t = music()[table]
    x = beat * per
    i = int(x) % len(t)
    k = x - int(x)
    return t[i] * (1 - k) + t[(i + 1) % len(t)] * k


def chord_name(beat):
    ev = music()['m'].song.events
    e = [e for e in ev if e[0] <= beat][-1]
    return e[2].symbol, e[6], e[3]


# ---- Script TOP callbacks (the op's name picks the texture)
def onCook(scriptOp):
    m = music()
    a = m['chords'] if scriptOp.name == 'chords' else m['mics'].reshape(2, 1280, 4)
    scriptOp.copyNumpyArray(np.ascontiguousarray(a))


def onSetupParameters(scriptOp):
    return


def onPulse(par):
    return
