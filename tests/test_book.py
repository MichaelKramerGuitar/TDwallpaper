import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import book  # noqa: E402

SHEET = ('G A B B E G C C A C# D G A G A G Eb C Eb C Eb C Eb C ' + 'F Db Bb Gb ' * 4).split()


def test_dysphunktional_roots_match_the_leadsheet():
    s = book.fc.Song(book.load('dysphunktional'))
    assert (s.key, s.chorus_bars) == ('F', 40)
    assert [e[2].root for e in s.events] == SHEET


def test_melody_node_is_in_every_chord_scale():
    s = book.fc.Song(book.load('dysphunktional'))
    for e in s.events:
        assert set(s.melody.get(e[6]) or []) <= {n for n, *_ in e[2].scale_tones()}, (e[6], e[2].symbol)


def test_every_chord_tone_has_a_colour():
    pal = book.cl.load_palette()
    for e in book.fc.Song(book.load('dysphunktional')).events:
        for n, _ in e[2].tones:
            assert book.cl.color_for(n, pal)


TUNES = json.load(open(os.path.join(book.ROOT, 'tunes.json')))


def bm(t):
    return json.load(open(os.path.join(book.ROOT, 'beatmaps', t + '.json')))


def test_every_tune_is_complete():
    pal = book.cl.load_palette()
    clips = json.load(open(os.path.join(book.ROOT, 'clips.json')))
    for t, info in TUNES.items():
        m = bm(t)
        b = m['beats']
        s = book.fc.Song(book.load(m['chart']))
        assert len(b) - 1 == sum(x['beats'] if isinstance(x, dict) else x[1] for x in m['segments']), t
        mean = (b[-1] - b[0]) / (len(b) - 1)
        lo, hi = (.25, 3.5) if t == 'fall_full' else (.6, 1.5)                    # Fall opens rubato
        assert all(lo * mean < y - x < hi * mean for x, y in zip(b, b[1:])), t
        assert not {n for e in s.events for n, *_ in e[2].tones if not book.cl.color_for(n, pal)}, t
        assert set(info['drive']) <= set(clips), t


def test_walks_have_no_gaps():
    import look
    for t in TUNES:
        m = bm(t)
        ev = look.walk(book.fc.Song(book.load(m['chart'])).events, m['segments'])
        for a, b in zip(ev, ev[1:]):
            assert abs(a[0] + a[1] - b[0]) < .01, (t, a[0])
        assert abs(ev[-1][0] + ev[-1][1] - (len(m['beats']) - 1)) < .01, t


def test_the_drive_is_continuous():
    import types
    src = open(os.path.join(book.ROOT, 'modules', 'drive.py')).read()
    clips = json.load(open(os.path.join(book.ROOT, 'clips.json')))
    d = types.ModuleType('drive')
    exec(src, d.__dict__)
    reel, n = {}, 0
    for i, c in enumerate(sorted(clips)):
        reel[c] = {'start': n, 'frames': 700 + 90 * i}
        n += reel[c]['frames']
    files = {'tunes.json': TUNES, 'clips.json': clips, 'reel.json': reel}

    class J:
        load = staticmethod(lambda f: f)
    d.json, d.open, d.project = J, lambda p, **k: files[os.path.basename(p)], types.SimpleNamespace(folder='')
    T = 656.0
    prev = None
    for i in range(int(T * 30)):
        s = d.at('dysphunktional_full', T, i / 30.0)
        if prev:
            assert abs(s['mix'] - prev['mix']) < .03 and abs(s['vpy'] - prev['vpy']) < .01, i
            for f, share in (('fa', 1 - prev['mix']), ('fb', prev['mix'])):     # a visible player never jumps
                assert share < .01 or abs(s[f] - prev[f]) < 3, (i, f, prev, s)
        prev = s


def test_arcs_hold_until_their_moment():
    """Every number an arc uses is pinned at beat 0 and at the last mark before it moves."""
    import types
    a = types.ModuleType('arc')
    exec(open(os.path.join(book.ROOT, 'modules', 'arc.py')).read(), a.__dict__)

    class P:
        def __init__(s, v): s.v, s.menuIndex = v, 1
        def eval(s): return s.v
    par = types.SimpleNamespace(Blend=P(0), Affect=P(.509), Edges=P(.43), Calm=P(.46), Reach=P(3.39), Blendto=P('ink'), Arc=P(True))
    a.op = types.SimpleNamespace(Wallpaper=types.SimpleNamespace(par=par))
    info = TUNES['dysphunktional_full']
    assert a.settings(100, info).get('strike', 0) == 0
    assert all(a.settings(b, info)['Blend'] == 0 for b in range(0, 803))
    assert all(abs(a.settings(b, info)['Affect'] - .509) < 1e-6 for b in range(0, 1283))
    assert abs(a.settings(1000, info)['Blend'] - .55) < 1e-6 and a.settings(1200, info)['Blend'] == 0
    for t in TUNES.values():                                              # a look is only ever swapped while it is invisible
        for b, d in t.get('arc', []):
            assert b == 0 or 'Blendto' not in d or a.settings(b, t)['Blend'] == 0, (t['title'], b)
    f = TUNES['fall_full']
    assert a.settings(768 + 56, f)['Edges'] > a.settings(768, f)['Edges'] > a.settings(767.5, f)['Edges'] + .2      # the hits build
