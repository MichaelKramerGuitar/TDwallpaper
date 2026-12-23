"""Write charts/*.yaml from plain letter changes (as on Michael's leadsheets). Key-free numerals come out.
Bars are separated by |, chords in a bar share it equally unless given as chord:beats."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = 'CDEFGAB'
PC = dict(zip(L, (0, 2, 4, 5, 7, 9, 11)))
NUM = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII']
MAJ = [0, 2, 4, 5, 7, 9, 11]


def split(n):
    m = re.match(r'([A-G])(bb|b|#)?', n)
    return m.group(1), {'': 0, 'b': -1, 'bb': -2, '#': 1}[m.group(2) or ''], n[m.end():]


def degree(root, key):
    l, a, _ = split(root)
    kl, ka, _ = split(key)
    d = (L.index(l) - L.index(kl)) % 7
    diff = ((PC[l] + a) - (PC[kl] + ka) - MAJ[d] + 6) % 12 - 6
    assert abs(diff) <= 1, (root, key, diff)
    return d, {0: '', 1: '#', -1: 'b'}[diff]


def roman(sym, key):
    body, _, bass = sym.partition('/')
    l, a, q = split(body)
    d, acc = degree(body, key)
    minor = q.startswith('-') or q[:1] in ('ø', 'o')
    out = acc + (NUM[d].lower() if minor else NUM[d]) + q
    if bass:
        bd, bacc = degree(bass, body)
        out += '/%s%d' % (bacc, bd + 1)
    return out


def bars(text, key):
    rows = []
    for bar in [b.strip() for b in text.strip().strip('|').split('|')]:
        ch = bar.split()
        row = []
        for c in ch:
            s, _, n = c.partition(':')
            row.append((roman(s, key), eval(n) if n else 4 / len(ch), s))
        assert abs(sum(r[1] for r in row) - 4) < 1e-6, bar
        rows.append(row)
    return rows


def write(id_, title, composer, key, bpm, feel, sections, order, notes):
    o = ['# %s - %s. Changes from Michael\'s leadsheet (tools/make_charts.py); key-free.' % (title, composer),
         'schema: tdlive-chart/0.2', 'id: ' + id_, 'title: "%s"' % title, 'composer: ' + composer, 'status: playable',
         'changes_notation: roman', 'default_key: ' + key, 'tempo: { bpm: %g }' % bpm, 'notes: >-', '  ' + notes, '',
         'rhythm:', '  meter: { beats: 4, unit: 4 }', '  accents: [1, 3]', '  feel: ' + feel, '',
         'pitch:', '  melodic_nodes: []', '  harmonies: []', '', 'form:', '  sections:']
    o += ['    - { name: %s, shape: %d }' % (n, len(bars(t, key))) for n, t in sections]
    o += ['  order: [%s]' % ', '.join(order), '', 'changes:']
    for n, t in sections:
        o.append('  %s:' % n)
        for r in bars(t, key):
            cells = ', '.join("['%s', %s]" % (c, ('%.6f' % b).rstrip('0').rstrip('.')) for c, b, _ in r)
            o.append(('    - [%s]' % cells).ljust(58) + '# ' + ' '.join(x for _, _, x in r))
    open(os.path.join(ROOT, 'charts', id_ + '.yaml'), 'w', encoding='utf-8').write('\n'.join(o) + '\n')


A = 'A-7 D7 | C-7 F7 | F-7 | Bb7 | Ebmaj7 | A-7 D7 | Gmaj7 | '
write('lazy_bird', 'Lazy Bird', 'John Coltrane', 'G', 200, 'swing',
      [('A1', A + 'B-7 Bb7'), ('A2', A + 'A-7 Bbo7'), ('B', 'B-7 | E7 | Amaj7 | Bb-7 Eb7 | A-7 | D7 | Gmaj7 | Ab-7 Db7'), ('A3', A + 'B-7 Bb7')],
      ['A1', 'A2', 'B', 'A3'], 'Home G major.')
A = 'Dbmaj7 | Dbmaj7 | E-7 A7 | Eb-7 Ab7 | Dbmaj7 | Dbmaj7 | Ab-7 Db7 | Gø7 C7 | '
write('strollin', "Strollin'", 'Horace Silver', 'Db', 130, 'swing',
      [('A1', A + 'F-7 | Bb7#9b5 | Eb-7 | Ab7 | Dbmaj7 | Bb-7 | Eb7#11 | D7#9'),
       ('A2', A + 'F-7 | Bb-7 | Eb7#11 | F#-7 B7 | F-7 Bb7 | Eb-7 Ab7b9 | Dbmaj7 Bb-7 | Eb-7 Ab7b9')],
      ['A1', 'A2'], 'Home Db major. Bars 15-16: the top changes (Michael). Eb7(b5) is written Eb7#11: the melody note is A natural.')
A = 'F#7add4 | B7b9 | E9sus4 | Ebmaj7#11 | '
write('fall', 'Fall', 'Wayne Shorter', 'E', 100, 'straight',
      [('A', A), ('B', A), ('C', 'Dmaj7 | D7b9 | G-11 | B-9 Abmaj7#11'), ('D', 'F#7add4 | B7b9 | E-11:1.5 A-11/B:2.5 | A-11/B')],
      ['A', 'B', 'C', 'D'], 'Home E (Michael, 2026-12-23), though he thinks of it in colour, melody, phrases and textures rather than function. The hits: 1 and the and of 2. maj7(b5) is written maj7#11.')
h2 = '4/3'
D = ('Ab:%s Ab/C:%s Db:%s | E:%s B/D#:%s C/E:%s | Ab/Eb:%s Db:%s C:%s | G/B:%s Db/Ab:%s Ab:%s' % ((h2,) * 12))
AA = ' | F-7 Eb/G | Db/Ab:1.5 C/A:1.5 C/Bb:1 | C/Bb:.5 C/B:1 C7b9:2.5 | '
write('down', 'Down', 'Michael Kramer', 'Ab', 112, 'swing',
      [('A', 'Abmaj7:1.5 C-7b9:2.5 | C-7b9 | Bb-7:1.5 F-7:2.5' + AA + 'Db6:1.5 F-7:2.5 | F-7 Eb/G'),
       ('B', 'Bb-13:1.5 Ab69:2.5 | C-7b9 | Bb-7:1.5 F-7:2.5' + AA + 'F-7:1.5 Abmaj7#5:2.5 | Abmaj7#5'),
       ('C', 'E7alt:1.5 F-7:2.5 | F-7 | C7b9:1.5 Dbmaj13:2.5 | Dbmaj13 | Bb7/D | Bb7/D | Eb7:1.5 Ab/Gb:2.5 | Ab/Gb | '
             'F-7:1.5 E:2 Db:.5 | Db:1.5 C7b9:2.5 | C7b9:1.5 Bmaj13:2.5 | Bmaj13 | Bb7 | Bb7 | Eb7:1.5 Ab:2.5 | Ab:.5 Ab-7b6:3.5'),
       ('D', D + ' | ' + D)],
      ['A', 'B', 'C', 'D'], 'Home Ab major. D is the three-against-four figure, four bars played twice.')
