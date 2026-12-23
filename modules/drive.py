# The drive: which clip(s) are on screen at a moment of the tune, at which frame, and where their vanishing point is.
# All clips live in one file (private/clips/reel.mp4); private/clips/reel.json says where each one starts.
# Two players read it: a takes the even clips, b the odd ones, so neighbours can crossfade. Speed is whatever makes
# the chosen clips last exactly as long as the music.
import json
import os

FPS = 30.0
_C = {}


def table(tune, seconds):
    key = (tune, round(seconds, 2))
    if key not in _C:
        F = project.folder
        info = json.load(open(os.path.join(F, 'tunes.json'), encoding='utf-8'))[tune]
        clips = json.load(open(os.path.join(F, 'clips.json'), encoding='utf-8'))
        reel = json.load(open(os.path.join(F, 'private', 'clips', 'reel.json'), encoding='utf-8'))
        ids, x = info['drive'], float(info.get('crossfade', 0))
        total = sum(reel[c]['frames'] for c in ids)
        rate = total / (seconds + (len(ids) - 1) * x)                      # source frames per second of music
        rows, t = [], 0.0
        for i, c in enumerate(ids):
            d = reel[c]['frames'] / rate
            rows.append(dict(clips[c], id=c, t0=t, t1=t + d, start=reel[c]['start'], frames=reel[c]['frames'], player=i % 2))
            t += d - x
        _C[key] = rows, rate, x
    return _C[key]


def at(tune, seconds, t):
    rows, rate, x = table(tune, seconds)
    i = max(k for k, r in enumerate(rows) if r['t0'] <= t + 1e-6)
    r = rows[i]
    nxt = rows[i + 1] if i + 1 < len(rows) else None

    def frame(row, time):
        return row['start'] + min(max((time - row['t0']) * rate, 0), row['frames'] - 1.01)
    prev = rows[i - 1] if i and t < rows[i - 1]['t1'] else None             # still fading out of the one before
    other = prev or nxt or r
    k = min(max((t - r['t0']) / x, 0), 1) if prev else 1.0
    k = k * k * (3 - 2 * k)
    new, old = (r, frame(r, t)), (other, frame(other, t))
    a, b = (new, old) if r['player'] == 0 else (old, new)
    share = k if r['player'] == 1 else 1 - k                                   # how much of b is on screen
    if other is r:
        a, share = new, 0.0
    vpy = r['vpy'] * k + other['vpy'] * (1 - k)
    cx = r['cx'] * k + other['cx'] * (1 - k)
    wh = lambda c: c['vpy'] / min(c['aspect'] / .8333, 1.0)
    return dict(fa=a[1], fb=b[1], mix=share, aa=a[0]['aspect'], ca=a[0]['cx'], ab=b[0]['aspect'], cb=b[0]['cx'], vpy=vpy,
                vpyw=wh(r) * k + wh(other) * (1 - k), vpxw=.5 + (cx - .5) * .469, clip=r['id'])
