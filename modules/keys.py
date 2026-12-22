# Keyboard In DAT: 1-5 pick a look, shift+1-5 pick the look to blend toward, Space = play / pause, T = tour.
LOOKS = ['dusk', 'ink', 'wash', 'echo', 'points']


def onKey(dat, key, character, alt, lAlt, rAlt, ctrl, lCtrl, rCtrl, shift, lShift, rShift, state, time, cmd, lCmd, rCmd):
    if not state or ctrl or alt:
        return
    W = op.Wallpaper
    if key in '12345' and len(key) == 1:
        if shift:
            W.par.Blendto = LOOKS[int(key) - 1]
        else:
            W.par.Tour = False
            W.par.Look = LOOKS[int(key) - 1]
    elif key == 'space':
        W.par.Play = not W.par.Play.eval()
    elif key == 't':
        W.par.Tour = not W.par.Tour.eval()
    return


def onShortcut(dat, shortcutName, time):
    return
