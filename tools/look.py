"""Look study for the pilot: calm centre, live edges. Offline stills (TouchDesigner will run the same maths live).

The road ahead is the form ahead: time runs outward from the vanishing point. A chord first shows small near the
centre and reaches the edge of the frame at the moment it sounds, in the colour of its spelled root.
Left edge = Tr1 (guitar / bass mic), right edge = Tr2 (drum mic).

    python tools/look.py FRAME_DIR MICS_JSON OUT_DIR
FRAME_DIR: consecutive full-size frames of the clip (dashboard still in; it is cropped here).
"""
import glob
import json
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import book  # noqa: E402

PAL = book.cl.load_palette()


def rgb(note):
    x = book.cl.color_for(note, PAL)
    return np.array([int(x[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def walk(events, segments):
    """The chord events of a walk through the form. A segment is [first beat in the form, beats], or
    {'hold': bar, 'beats': n} (that bar's first chord, held)."""
    out, t = [], 0.0
    for s in segments:
        if isinstance(s, dict):
            e = [e for e in events if e[6] == s['hold']][0]
            out.append((t, float(s['beats'])) + tuple(e[2:]))
            t += s['beats']
            continue
        a, n = s
        for e in events:
            st, en = max(e[0], a), min(e[0] + e[1], a + n)
            if en - st > 1e-3:
                out.append((t + st - a, en - st) + tuple(e[2:]))
        t += n
    return out


class Music:
    def __init__(self, tune, mics):
        bm = json.load(open(os.path.join(book.ROOT, 'beatmaps', tune + '.json')))
        self.song = book.fc.Song(book.load(bm.get('chart', tune)))
        self.beats = np.array(bm['beats'])
        self.m = json.load(open(mics))
        ev = self.song.events
        ev = walk(ev, bm['segments'])
        self.events, self.total = ev, len(self.beats) - 1
        self.starts = np.array([e[0] for e in ev])
        self.durs = np.array([e[1] for e in ev])
        self.root = np.array([rgb(e[2].root) for e in ev])
        self.tones = np.array([[rgb(n) for n, *_ in (e[2].tones * 2)[1:4]] for e in ev])

    def seconds(self, beat):
        return np.interp(beat, np.arange(len(self.beats)), self.beats)

    def colour(self, beat, table, melt=.5):
        """Colour at a beat position; chords melt into each other over the last `melt` beats."""
        i = np.clip(np.searchsorted(self.starts, beat, side='right') - 1, 0, len(self.starts) - 1)
        j = np.minimum(i + 1, len(self.starts) - 1)
        nxt = np.where(j > i, self.starts[j], 1e9)
        k = smooth(beat, nxt - np.minimum(melt, .8 * self.durs[i]), nxt + .01)[..., None]   # quick chords melt quicker
        return table[i] * (1 - k) + table[j] * k

    def env(self, name, beat):
        v = np.asarray(self.m[name], np.float32)
        return np.interp((self.seconds(beat) - self.m['t0_master']) * self.m['fps'], np.arange(len(v)), v).astype(np.float32)


def noise1(u, cells, seed):
    """Smooth noise around the circle: u in 0..1 wraps, so there is no seam."""
    n = int(cells)
    r = np.random.default_rng(seed).random(n).astype(np.float32)
    x = np.mod(u, 1.0) * n
    i = np.floor(x).astype(np.int64)
    f = x - i
    f = f * f * (3 - 2 * f)
    return r[i % n] * (1 - f) + r[(i + 1) % n] * f


def edges(music, beat, w, h, vp, calm=.42, reach=2.2):
    """(colour, alpha) of the streaming edges at `beat`. vp in 0..1 of the frame."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = x - vp[0] * w, y - vp[1] * h
    ex = np.where(dx > 0, (1 - vp[0]) * w, vp[0] * w)
    ey = np.where(dy > 0, (1 - vp[1]) * h, vp[1] * h)
    rho = np.sqrt((dx / ex) ** 2 + .55 * (dy / ey) ** 2) + 1e-4
    th = np.arctan2(dy, dx)
    u = th / (2 * np.pi)
    ahead = np.clip((1 / np.maximum(rho, .12) - 1) * reach * 4, 0, 40)          # beats until it sounds
    b = np.clip(beat + ahead, 0, 159.99)
    right = smooth(dx / (.5 * w), -.35, .35)
    # the chord fields have ragged, drifting borders and melt over two and a half beats: airy, never a ring
    ragged = (noise1(u, 17, 8) - .5) * 2.6 + (noise1(u + .01 * np.sin(b), 61, 9) - .5) * 1.6
    root = music.colour(np.clip(b + ragged, 0, 159.99), music.root, 2.5)
    near = music.colour(b, music.root, 1.0)
    # left: long strands that sway; right: struck dashes, only where the drum mic has an attack
    sway = .0045 * np.sin(b * .55 + 2 * th) + .002 * np.sin(b * 1.3 + 5 * th)
    a1 = noise1(u + sway, 290, 1) * .6 + noise1(u + sway, 820, 2) * .4
    strandL = smooth(a1, .54, .84) * (.2 + 1.05 * music.env('Tr1_mid', b) ** 1.8)
    hi = music.env('Tr2_high', b)
    hit = smooth(np.clip((hi - music.env('Tr2_high', b - .16)) * 3.2, 0, 1), .05, .8) + .16 * hi ** 2
    a2 = noise1(u, 560, 3) * .55 + noise1(u, 1330, 4) * .45
    strandR = smooth(a2, .45, .78) * hit * 1.35
    strand = strandL * (1 - right) + strandR * right
    pick = np.minimum(np.floor(noise1(u, 131, 5) * 3), 2).astype(int)
    tone = np.take_along_axis(np.stack([music.colour(b, music.tones[:, k], 1.0) for k in range(3)], 2),
                              pick[..., None, None].repeat(3, -1), 2)[:, :, 0]
    accent = smooth(noise1(u, 440, 6), .68, .80)[..., None] * .75
    line = near * (1 - accent) + tone * accent
    mist = .35 + .65 * (noise1(u + .012 * np.sin(b * .4), 23, 7) * .6 + noise1(u + .02 * np.sin(b * .27 + 1), 71, 10) * .4)
    fade = smooth(rho, calm, 1.15)
    return root, line, np.clip(fade * mist * .8, 0, 1), np.clip(strand, 0, 1.3) * smooth(rho, calm * .8, .95)


def radial_blur(img, vp, amount, steps=5):
    """Sharp at the vanishing point, melting outward."""
    h, w = img.shape[:2]
    out = img.copy()
    for s in range(steps):
        z = 1 + amount / 2 ** (s + 1)
        M = np.float32([[z, 0, vp[0] * w * (1 - z)], [0, z, vp[1] * h * (1 - z)]])
        out = cv2.addWeighted(out, .5, cv2.warpAffine(out, M, (w, h), borderMode=cv2.BORDER_REFLECT), .5, 0)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)                                # untouched in the calm centre
    rho = np.hypot((x / w - vp[0]) * 2, (y / h - vp[1]) * 1.15)
    k = smooth(rho, .38, 1.0)[..., None]
    return img * (1 - k) + out * k


def footage(frames, look, tint):
    """frames: list of uint8 RGB, already cropped and sized. look: 'dusk' | 'ink' | 'wash'."""
    last = frames[-1].astype(np.float32) / 255
    smear = np.mean([f.astype(np.float32) for f in frames], 0) / 255
    trail = np.max([f for f in frames], 0).astype(np.float32) / 255
    base = .66 * last + .16 * smear + .18 * trail                            # a longish exposure: lights drag
    lum = base @ np.float32([.3, .59, .11])
    if look == 'dusk':
        g = lum[..., None] * .55 + base * .45
        g = np.clip(g, 0, 1) ** 1.25 * np.float32([.86, .92, 1.08])
        glow = cv2.GaussianBlur(np.clip(base - .55, 0, 1), (0, 0), 18)
        return np.clip(g + glow * .8, 0, 1)
    if look == 'ink':
        s = cv2.bilateralFilter((lum * 255).astype(np.uint8), 7, 40, 7).astype(np.float32) / 255
        gx, gy = cv2.Sobel(s, cv2.CV_32F, 1, 0), cv2.Sobel(s, cv2.CV_32F, 0, 1)
        e = np.clip(np.hypot(gx, gy) * 2.1 - .10, 0, 1) ** .75
        warm = np.float32([.93, .90, .84])
        return np.clip(np.float32([.035, .04, .06]) + lum[..., None] ** 1.5 * .38 * tint + e[..., None] * warm * .85, 0, 1)
    lum = np.clip(lum - .02, 0, 1) ** 1.5                                        # night, lit only by the chord
    dark = np.float32([.03, .03, .055])
    return np.clip(dark + lum[..., None] * (tint * 1.15 - dark) + np.clip(lum - .62, 0, 1)[..., None] * .8, 0, 1)


def compose(music, beat, frames, look, size, vp, strip=None):
    """strip = None: footage fills the frame. Else the footage is a centre column of that width (16:9)."""
    w, h = size
    tint = music.colour(np.array([beat]), music.root)[0]
    if strip:
        fw = strip
        col = footage(frames, look, tint)
        x0 = int(vp[0] * w - fw / 2)
        full = np.zeros((h, w, 3), np.float32) + np.float32([.03, .03, .05])
        wide = cv2.GaussianBlur(cv2.resize(col, (w, h)), (0, 0), 60) * .35      # the sky's colour, spread wide
        a = np.zeros((h, w, 1), np.float32)
        x = np.arange(w)
        a[:] = (smooth(x, x0, x0 + fw * .22) * (1 - smooth(x, x0 + fw * .78, x0 + fw)))[None, :, None]
        full = wide
        pad = np.zeros_like(full)
        pad[:, x0:x0 + fw] = col
        img = full * (1 - a) + pad * a
        calm = .30
    else:
        img = footage(frames, look, tint)
        calm = .46
    img = radial_blur(img, vp, .10)
    mist, line, am, al = edges(music, beat, w, h, vp, calm=calm)
    img = img * (1 - am[..., None]) + mist * am[..., None]
    glow = cv2.GaussianBlur(line * al[..., None], (0, 0), 9)
    img = 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip(line * al[..., None] * .85 + glow * .7, 0, 1))
    g = np.random.default_rng(0).normal(0, .012, (h, w, 1)).astype(np.float32)
    return (np.clip(img + g, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    src, mics, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    music = Music('dysphunktional', mics)
    raw = [cv2.imread(f)[..., ::-1] for f in sorted(glob.glob(os.path.join(src, '*.jpg')))]
    H, W = raw[0].shape[:2]
    keep = int(H * .90)                                                       # the dashboard goes
    beat = 25 * 4 + 1.5                                                        # bar 26: Dbmaj7 sounding
    cw = int(keep * 9 / 16)
    x0 = min(max(int(W * .56 - cw / 2), 0), W - cw)
    tall = [cv2.resize(f[:keep, x0:x0 + cw], (1080, 1920), interpolation=cv2.INTER_AREA) for f in raw]
    for look in ('dusk', 'ink', 'wash'):
        cv2.imwrite(os.path.join(out, 'tall_%s.png' % look), compose(music, beat, tall, look, (1080, 1920), (.5, .74))[..., ::-1])
    ch = int(W * 1080 / 900)
    y1 = keep
    mid = [cv2.resize(f[y1 - ch:y1], (900, 1080), interpolation=cv2.INTER_AREA) for f in raw]
    for look in ('dusk', 'ink'):
        cv2.imwrite(os.path.join(out, 'wide_%s.png' % look), compose(music, beat, mid, look, (1920, 1080), (.5, .66), strip=900)[..., ::-1])
