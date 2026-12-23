# Execute DAT: every frame, where are we in the tune -> the `now` CHOP that all shaders read.
import numpy as np

LOOKS = ['dusk', 'ink', 'wash', 'echo', 'points', 'veil']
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
    info, total = mu.info(), mu.seconds()
    dr = W.op('drive').module.at(mu.tune(), total, min(t, total - 1e-3))
    st = W.op('arc').module.settings(b, info)
    vals_hit = max(float(mic[2]), st.get('strike', 0))                     # a written hit counts as a drum attack
    left = min(total, info.get('max_seconds', 1e9)) - t
    dim = min(max(left / info['fade_out'], 0), 1) if info.get('fade_out') else 1.0
    vals = [b, t, float(mic[0]), float(mic[1]), vals_hit, float(mic[3])]
    for i, v in enumerate([dr['fa'], dr['fb'], dr['mix'], dr['aa'], dr['ca'], dr['ab'], dr['cb'], dr['vpy'], dr['vpyw'], dr['vpxw'],
                           dim, mu.beats(), st['Blend'], st['Affect'], st['Edges'], st['Calm'], st['Reach'], st['Blendto'], float(bool(info.get('ends')))]):
        getattr(n, 'const%dvalue' % (18 + i)).val = v
    for i, v in enumerate(vals):
        getattr(n, 'const%dvalue' % i).val = v
    ch = mu.music()['centre'][:, int(b * 4) % (mu.beats() * 4)]
    for r in range(4):                                       # root, then the three other tones
        for k in range(3):
            getattr(n, 'const%dvalue' % (6 + r * 3 + k)).val = float(ch[r][k])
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
    # Paused, the sound output would keep repeating the last 1/30 s: static under everything else on the computer.
    op.Wallpaper.op('export').module.speakers()
    return


def onDeviceChange():
    return


def onProjectPreSave():
    return


def onProjectPostSave():
    return
