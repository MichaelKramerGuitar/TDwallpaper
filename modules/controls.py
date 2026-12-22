# Parameter Execute DAT on the Wallpaper COMP.
def onValueChange(par, prev):
    if par.name == 'Play':
        op('/').time.play = bool(par.eval())
    return


def onPulse(par):
    if par.name == 'Restart':
        op('/').time.frame = 1
        op.Wallpaper.par.Play = True
    return


def onValuesChanged(changes):
    return


def onExpressionChange(par, val, prev):
    return


def onExportChange(par, val, prev):
    return


def onEnableChange(par, val, prev):
    return


def onModeChange(par, val, prev):
    return
