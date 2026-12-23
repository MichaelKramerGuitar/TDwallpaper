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


def test_beat_map_covers_the_chorus():
    m = json.load(open(os.path.join(book.ROOT, 'beatmaps', 'dysphunktional.json')))
    b = m['beats']
    assert len(b) == m['bars'] * 4 + 1
    assert all(.40 < y - x < .50 for x, y in zip(b, b[1:]))


TUNES = json.load(open(os.path.join(book.ROOT, 'tunes.json')))


def test_every_tune_is_complete():
    pal = book.cl.load_palette()
    for t in TUNES:
        s = book.fc.Song(book.load(t))
        m = json.load(open(os.path.join(book.ROOT, 'beatmaps', t + '.json')))
        b = m['beats']
        assert abs(len(b) - 1 - s.chorus_beats * m['choruses']) < .01, t
        mean = (b[-1] - b[0]) / (len(b) - 1)
        assert all(.75 * mean < y - x < 1.3 * mean for x, y in zip(b, b[1:])), t
        assert not {n for e in s.events for n, *_ in e[2].tones if not book.cl.color_for(n, pal)}, t
