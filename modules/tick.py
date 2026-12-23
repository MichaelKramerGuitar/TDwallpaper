# Execute DAT: every frame, where are we in the tune -> the `now` CHOP that all shaders read.
import numpy as np

LOOKS = ['dusk', 'ink', 'wash', 'echo', 'points']
_LAST = {}


def onFrameStart(frame):
    W = op.Wallpaper
    X = W.op('export').module
    X.frame_start()
    mu = W.op('music').module
    t = (op('/').time.frame - 1) / op('/').time.rate
    b = mu.beat_at(t)
    n = W.op('now').par
    mic = mu.sample('mics', b, 16)
    vals = [b, t] + [float(x) for x in mic]
    for i, v in enumerate(vals):
        getattr(n, 'const%dvalue' % i).val = v
    ch = mu.music()['chords'][:, int(b * 4) % (mu.beats() * 4), :3]
    for r in range(4):                                       # root, then the three other tones
        for k in range(3):
            getattr(n, 'const%dvalue' % (6 + r * 3 + k)).val = float(ch[r + 1][k])
    bar = int(b // 4)
    extra = X.status()
    ev = mu.where(b)
    if (ev, extra) != _LAST.get('shown'):
        _LAST['shown'] = (ev, extra)
        name, cb, nb, sec = mu.where(b)
        W.op('status').par.text = 'bar %d / %d    %s    %s\n%s' % (cb, nb, sec, name, extra)
    if bar != _LAST.get('bar'):
        _LAST['bar'] = bar
        if W.par.Tour.eval() and bar % 8 == 0:               # a new look every 8 bars
            W.par.Look = LOOKS[(bar // 8) % len(LOOKS)]
    return


def onStart():
    return


def onCreate():
    return


def onExit():
    return


def onFrameEnd(frame):
    return


def onPlayStateChange(state):
    return


def onDeviceChange():
    return


def onProjectPreSave():
    return


def onProjectPostSave():
    return
