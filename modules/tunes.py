# Switch the whole rig to another tune: timeline length, sound, clip, textures.
def frames():
    return int(round(op.Wallpaper.op('music').module.seconds() * 30))


def load():
    W = op.Wallpaper
    mu = W.op('music').module
    T = op('/').time
    n = frames()
    T.end = T.rangeEnd = n
    T.frame = 1
    W.op('sound').par.file = 'private/tunes/%s.wav' % mu.tune()
    i = mu.info()
    W.op('footage').par.file = i['clip']
    for k, v in (('Footaspect', i['aspect']), ('Footx', i['cx']), ('Vpy', i['vpy']), ('Vpywide', i['vpy_wide']), ('Beats', mu.beats())):
        setattr(W.par, k, v)
    c, m = W.op('chords'), W.op('mics')
    c.par.resolutionw = mu.beats() * 4
    m.par.resolutionh = -(-mu.beats() * 16 // 1280)
    c.cook(force=True)
    m.cook(force=True)
