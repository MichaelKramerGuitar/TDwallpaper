# The arc of a long video: settings that change with the tune (tunes.json, "arc": [[beat, {setting: value}], ...]).
# Numbers glide from one mark to the next; Blendto switches on its mark (while Blend is 0). Settings an arc does not
# name, and tunes without an arc, follow the sliders. The Arc toggle in the window turns it off.
# "breathe" opens and closes the calm centre once per phrase; "hits" ([beat, power]) strike and ring off.
import math

NUM = ['Blend', 'Affect', 'Edges', 'Calm', 'Reach']
LOOKS = ['dusk', 'ink', 'wash', 'echo', 'points', 'veil']


def settings(beat, info):
    W = op.Wallpaper
    out = {k: float(getattr(W.par, k).eval()) for k in NUM}
    out['Blendto'] = W.par.Blendto.menuIndex
    if not W.par.Arc.eval():
        return out
    marks = info.get('arc') or []
    for k in NUM:
        pts = [(b, d[k]) for b, d in marks if k in d]
        if not pts:
            continue
        if pts[0][0] > 0:
            pts = [(0, out[k])] + pts
        v = pts[-1][1]
        for (b0, v0), (b1, v1) in zip(pts, pts[1:]):
            if beat < b1:
                u = min(max((beat - b0) / float(max(b1 - b0, 1e-6)), 0), 1)
                v = v0 + (v1 - v0) * u * u * (3 - 2 * u)
                break
        out[k] = v
    to = [d['Blendto'] for b, d in marks if 'Blendto' in d and b <= beat]
    if to:
        out['Blendto'] = LOOKS.index(to[-1])
    br = info.get('breathe')                                             # the phrase as one breath: opens, then settles
    if br:
        k = .5 - .5 * math.cos(2 * math.pi * beat / br['beats'])
        out['Calm'] = min(max(out['Calm'] - br.get('Calm', 0) * k, .05), .95)
        out['Edges'] = max(out['Edges'] * (1 + br.get('Edges', 0) * k * 2), 0)
    out['strike'] = 0.0
    s = 0.0                                                                # hits: they land at once and ring off
    for at, power in info.get('hits') or []:
        if 0 <= beat - at < 4:
            s = max(s, power * math.exp(-(beat - at) / .55))
    out['Affect'] = min(out['Affect'] + .45 * s, 1)
    out['Edges'] += .75 * s
    out['Calm'] -= .16 * s
    out['strike'] = s
    return out
