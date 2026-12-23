# Switch the whole rig to another tune: timeline length, sound, textures.
def frames():
    return int(round(op.Wallpaper.op('music').module.seconds() * 30))


def load():
    W = op.Wallpaper
    mu = W.op('music').module
    T = op('/').time
    T.end = T.rangeEnd = frames()
    T.frame = 1
    W.op('sound').par.file = 'private/tunes/%s.wav' % mu.tune()
    c, m = W.op('chords'), W.op('mics')
    c.par.resolutionh = 5 * -(-mu.beats() * 4 // 1280)
    m.par.resolutionh = -(-mu.beats() * 16 // 1280)
    c.cook(force=True)
    m.cook(force=True)
