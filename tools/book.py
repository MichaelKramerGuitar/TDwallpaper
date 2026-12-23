"""td-live's harmony and chart code, plus the chord qualities the Wallpaper tunes need.

    import book
    chart = book.load('dysphunktional')
    song = book.fc.Song(chart)
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tdlive', 'tools'))
import chartlib as cl  # noqa: E402
import formclock as fc  # noqa: E402
import harmony as h  # noqa: E402

h.SCALES['dorian_b2'] = ['1', 'b2', 'b3', '4', '5', '6', 'b7']       # 2nd mode of melodic minor
h.SCALES['phrygian_dominant'] = ['1', 'b2', '3', '4', '5', 'b6', 'b7']   # 5th mode of harmonic minor
h.SCALES['lydian_augmented'] = ['1', '2', '3', '#4', '#5', '6', '7']
h.QUALITIES.update({
    '13sus4': (['1', '4', '5', 'b7', '13'], 'mixolydian'),
    '7b9sus4': (['1', '4', '5', 'b7', 'b9'], 'phrygian'),
    '-11': (['1', 'b3', '5', 'b7', '11'], 'dorian'),
    '7#11': (['1', '3', '5', 'b7', '#11'], 'lydian_dominant'),
    'maj9': (['1', '3', '5', '7', '9'], 'ionian'),
    '7add4': (['1', '3', '4', '5', 'b7'], 'mixolydian'),
    '9sus4': (['1', '4', '5', 'b7', '9'], 'mixolydian'),
    '7#9': (['1', '3', '5', 'b7', '#9'], 'half_whole'),
    '7#9b5': (['1', '3', 'b5', 'b7', '#9'], 'altered'),
    '-7b9': (['1', 'b3', '5', 'b7', 'b9'], 'phrygian'),
    '-13': (['1', 'b3', '5', 'b7', '13'], 'dorian'),
    '-7b6': (['1', 'b3', '5', 'b7', 'b6'], 'aeolian'),
    '69': (['1', '3', '5', '6', '9'], 'ionian'),
    'maj7#5': (['1', '3', '#5', '7'], 'lydian_augmented'),
    '-b6': (['1', 'b3', '5', 'b6'], 'aeolian'),
})


def load(name):
    return cl.load_chart(os.path.join(ROOT, 'charts', name + '.yaml'))
