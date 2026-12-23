# The arc of a long video: settings that change with the tune (tunes.json, "arc": [[beat, {setting: value}], ...]).
# Numbers glide from one mark to the next; Blendto switches on its mark (while Blend is 0). Settings an arc does not
# name, and tunes without an arc, follow the sliders. The Arc toggle in the window turns it off.
NUM = ['Blend', 'Affect', 'Edges', 'Calm', 'Reach']
LOOKS = ['dusk', 'ink', 'wash', 'echo', 'points']


def settings(beat, info):
    W = op.Wallpaper
    out = {k: float(getattr(W.par, k).eval()) for k in NUM}
    out['Blendto'] = W.par.Blendto.menuIndex
    marks = info.get('arc')
    if not marks or not W.par.Arc.eval():
        return out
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
    return out
