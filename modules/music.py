"""The tune as textures and numbers, for TouchDesigner (Script TOP callbacks + the clock).

chords texture, 1280 wide, 4 columns a beat, wrapped in blocks of 5 rows: row 0 root (long melt), 1 root (short melt), 2-4 the other chord tones.
mics texture, 1280 wide, wrapped, 16 columns a beat: r = guitar/bass mic mids, g = drum mic highs, b = drum attacks, a = lows.
"""
import json
import os
import sys

import numpy as np

_M = {}


def tune():
    return op.Wallpaper.par.Tune.eval()


def info():
    if 'info' not in _M:
        with open(os.path.join(project.folder, 'tunes.json'), encoding='utf-8') as f:
            _M['info'] = json.load(f)
    return _M['info'][tune()]


def glide(rows, s):
    """Blur along time (columns), sigma s, ends held."""
    k = np.exp(-.5 * (np.arange(-int(3 * s), int(3 * s) + 1) / s) ** 2)
    k /= k.sum()
    pad = len(k) // 2
    w = np.concatenate([np.repeat(rows[:, :1], pad, 1), rows, np.repeat(rows[:, -1:], pad, 1)], 1)
    return np.apply_along_axis(lambda v: np.convolve(v, k, 'valid'), 1, w)


def music():
    t = tune()
    if t not in _M:
        p = os.path.join(project.folder, 'tools')
        if p not in sys.path:
            sys.path.insert(0, p)
        import look
        m = look.Music(t, os.path.join(project.folder, 'private', 'tunes', t + '_mics.json'))
        n = m.total
        b = np.arange(n * 16) / 16.0
        hi = m.env('Tr2_high', b)
        hit = look.smooth(np.clip((hi - m.env('Tr2_high', b - .16)) * 3.2, 0, 1), .05, .8)
        mics = np.stack([m.env('Tr1_mid', b), hi, hit, m.env('Tr1_low', b)], 1).astype(np.float32)
        q = np.arange(n * 4) / 4.0
        rows = [m.colour(q, m.root, 2.5), m.colour(q, m.root, 1.0)] + [m.colour(q, m.tones[:, k], 1.0) for k in range(3)]
        rel = m.beats - m.beats[0]
        # the calm centre: when chords fly by faster than 1.2 s it glides between their colours instead of flickering
        spb = rel[-1] / n
        centre = np.stack(rows[1:])
        linger = info().get('linger')                                      # seconds a colour takes to let go (Fall)
        if linger:
            centre = glide(centre, linger / spb * 4)
            rows[0] = glide(rows[0][None], .7 * linger / spb * 4)[0]
            rows[1:] = list(glide(np.stack(rows[1:]), .3 * linger / spb * 4))
        elif np.median(m.durs) * spb < 1.2:
            centre = glide(centre, .45 / spb * 4)
        _M[t] = dict(m=m, n=n, centre=centre, mics=mics, rel=rel, chords=np.dstack([np.stack(rows), np.ones((5, n * 4), np.float32)]).astype(np.float32))
    return _M[t]


def beats():
    return music()['n']


def seconds():
    return float(music()['rel'][-1])


def beat_at(s):
    m = music()
    return float(np.interp(s, m['rel'], np.arange(len(m['rel'])))) % m['n']


def sample(table, beat, per):
    t = music()[table]
    x = beat * per
    i = int(x) % len(t)
    k = x - int(x)
    return t[i] * (1 - k) + t[(i + 1) % len(t)] * k


def where(beat):
    """(chord symbol, bar in the chorus, bars in a chorus, section)"""
    m = music()['m']
    e = m.events[max(0, int(np.searchsorted(m.starts, beat + 1e-6, side='right')) - 1)]
    return e[2].symbol, e[6], m.song.chorus_bars, e[3]


# ---- Script TOP callbacks (the op's name picks the texture)
def onCook(scriptOp):
    m = music()
    if scriptOp.name == 'chords':
        blocks = int(np.ceil(m['chords'].shape[1] / 1280.0))
        a = np.zeros((blocks * 5, 1280, 4), np.float32)
        for k in range(blocks):
            part = m['chords'][:, k * 1280:(k + 1) * 1280]
            a[k * 5:k * 5 + 5, :part.shape[1]] = part
    else:
        rows = int(np.ceil(len(m['mics']) / 1280.0))
        a = np.zeros((rows * 1280, 4), np.float32)
        a[:len(m['mics'])] = m['mics']
        a = a.reshape(rows, 1280, 4)
    scriptOp.copyNumpyArray(np.ascontiguousarray(a))


def onSetupParameters(scriptOp):
    return


def onPulse(par):
    return
