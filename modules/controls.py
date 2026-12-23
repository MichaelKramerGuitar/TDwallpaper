# Parameter Execute DAT on the Wallpaper COMP.
def onValueChange(par, prev):
    if par.name == 'Play':
        op('/').time.play = bool(par.eval())
        op.Wallpaper.op('export').module.speakers()
    elif par.name == 'Tune':
        op.Wallpaper.op('tunes').module.load()
    elif par.name == 'Preset':
        op.Wallpaper.op('export').module.load_settings(par.eval())
    return


def onPulse(par):
    if par.name == 'Restart':
        op('/').time.frame = 1
        op.Wallpaper.par.Play = True
    elif par.name == 'Export':
        op.Wallpaper.op('export').module.start()
    elif par.name == 'Stopexport':
        op.Wallpaper.op('export').module.cancel()
    elif par.name == 'Savesettings':
        op.Wallpaper.op('export').module.save_settings()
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
