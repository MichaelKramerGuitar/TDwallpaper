# Build (or rebuild) the Wallpaper pilot inside /project1.  Idempotent: safe to run again.
#   exec(open(project.folder + '/scripts/build_wallpaper.py', encoding='utf-8').read(), globals())
#
# footage -> spread (blurred wide) -> frame -> expo (long exposure)
#   -> look_dusk / look_ink / look_wash / look_echo / look_points -> pick_a, pick_b -> mix -> final -> out
# music (textures) + tick (every frame) -> now (CHOP): the beat map decides where we are, never a fixed tempo.
import importlib
import os
import sys

P = op('/project1')
F = project.folder
LOOKS = ['dusk', 'ink', 'wash', 'echo', 'points', 'veil']
FPS = 30


def ensure(parent, optype, name, x=0, y=0):
    o = parent.op(name) or parent.create(optype, name)
    o.nodeX, o.nodeY = x, y
    return o


def synced(parent, optype, name, rel, x=0, y=0):
    d = ensure(parent, optype, name, x, y)
    d.par.file = rel
    d.par.syncfile = True
    d.par.loadonstart = True
    d.text = open(os.path.join(F, rel), encoding='utf-8').read()
    return d


for n in ('look', 'book', 'harmony', 'chartlib', 'formclock'):          # our own modules: pick up edits
    sys.modules.pop(n, None)

project.cookRate = FPS
T = op('/').time
T.rate = FPS
T.start = T.rangeStart = 1
T.loop = True
project.realTime = True

W = ensure(P, baseCOMP, 'wallpaper', 0, 0)
W.par.opshortcut = 'Wallpaper'
if not hasattr(W.par, 'Look'):
    pg = W.appendCustomPage('Looks')

    def menu(name, label):
        q = pg.appendMenu(name, label=label)[0]
        q.menuNames = LOOKS
        q.menuLabels = [x.capitalize() for x in LOOKS]

    def num(name, label, default, lo=0., hi=1.):
        q = pg.appendFloat(name, label=label)[0]
        q.normMin, q.normMax, q.min, q.max, q.clampMin, q.clampMax = lo, hi, lo, hi, True, True
        q.default = q.val = default

    menu('Look', 'Look  (keys 1-6)')
    menu('Blendto', 'Blend toward  (shift 1-6)')
    num('Blend', 'Blend', 0.)
    num('Affect', 'Affect', .6)
    num('Edges', 'Edges', 1., 0., 1.5)
    num('Calm', 'Calm centre', .46, .1, .9)
    num('Reach', 'Bars ahead', 2.2, .5, 6.)
    pg.appendToggle('Tour', label='Tour: new look every 8 bars  (T)')
    q = pg.appendMenu('Format', label='Format')[0]
    q.menuNames, q.menuLabels = ['tall', 'wide'], ['Vertical 9:16', 'Widescreen 16:9']
    pg.appendToggle('Play', label='Play  (Space)')
    pg.appendPulse('Restart', label='Back to bar 1')
    num('Volume', 'Volume', .7)
    W.par.Blendto = 'ink'
    W.par.Tour = True
    W.par.Play = True

if not hasattr(W.par, 'Export'):
    pg = [p for p in W.customPages if p.name == 'Looks'][0]
    pg.appendMenu('Preset', label='Load settings')
    pg.appendPulse('Savesettings', label='Save these settings')
    pg.appendPulse('Export', label='EXPORT  (mp4, 1080p)')
    pg.appendPulse('Stopexport', label='Stop export')

if not hasattr(W.par, 'Tune'):
    pg = W.appendCustomPage('Tune')
    q = pg.appendMenu('Tune', label='Tune')[0]
    W.sortCustomPages('Tune', 'Looks')
for n in ('Footaspect', 'Footx', 'Vpy', 'Vpywide', 'Beats'):           # older builds kept these as settings
    if hasattr(W.par, n):
        getattr(W.par, n).destroy()
if not hasattr(W.par, 'Arc'):
    q = [p for p in W.customPages if p.name == 'Looks'][0].appendToggle('Arc', label='Arc: follow the tune (full tunes)')[0]
    q.default = q.val = True
import json
TUNES = json.load(open(F + '/tunes.json', encoding='utf-8'))
was = W.par.Tune.eval()
for n in ('Look', 'Blendto'):                                          # looks added since the settings were made
    getattr(W.par, n).menuNames, getattr(W.par, n).menuLabels = LOOKS, [x.capitalize() for x in LOOKS]
W.par.Tune.menuNames, W.par.Tune.menuLabels = list(TUNES), [v['title'] for v in TUNES.values()]
W.par.Tune = was if was in TUNES else 'dysphunktional'

# ---- time and music
synced(W, textDAT, 'tunes', 'modules/tunes.py', -600, 450)
synced(W, textDAT, 'drive', 'modules/drive.py', -400, 450)
synced(W, textDAT, 'arc', 'modules/arc.py', -200, 450)
synced(W, textDAT, 'export', 'modules/export.py', -800, 450)
synced(W, textDAT, 'music', 'modules/music.py', -800, 300)
now = ensure(W, constantCHOP, 'now', -600, 300)
names = ['beat', 'seconds', 'guitar', 'cymbal', 'hit', 'low'] + ['%s%s' % (a, c) for a in ('root', 'ta', 'tb', 'tc') for c in 'rgb'] \
    + ['fa', 'fb', 'xmix', 'aa', 'ca', 'ab', 'cb', 'vpy', 'vpyw', 'vpxw', 'dim', 'beats', 'blend', 'affect', 'edges', 'calm', 'reach', 'blendto', 'ends']
now.seq.const.numBlocks = len(names)
for i, n in enumerate(names):
    getattr(now.par, 'const%dname' % i).val = n
st = ensure(W, textTOP, 'status', -600, 150)
tick = synced(W, executeDAT, 'tick', 'modules/tick.py', -800, 150)
tick.par.framestart = True
tick.par.playstatechange = True
tick.par.active = True
ctl = synced(W, parameterexecuteDAT, 'controls', 'modules/controls.py', -800, 0)
ctl.par.op = W.path
ctl.par.pars = 'Tune Play Restart Preset Savesettings Export Stopexport'
ctl.par.valuechange = True
ctl.par.onpulse = True
kcb = synced(W, textDAT, 'keys_callbacks', 'modules/keys.py', -800, -150)
key = ensure(W, keyboardinDAT, 'keys', -600, -150)
key.par.callbacks = kcb.name
for n, w, h in (('chords', 1280, 5), ('mics', 1280, 2)):
    s = ensure(W, scriptTOP, n, -400, 300 if n == 'chords' else 150)
    s.par.callbacks = 'music'
    s.par.outputresolution = 'custom'
    s.par.resolutionw, s.par.resolutionh = w, h
    s.par.format = 'rgba32float'

snd = ensure(W, audiofileinCHOP, 'sound', -800, -350)
snd.par.playmode = 'locked'
spk = ensure(W, audiodeviceoutCHOP, 'speakers', -600, -350)
spk.inputConnectors[0].connect(snd)
spk.par.volume.expr = 'op.Wallpaper.par.Volume'

# ---- pictures
SIZE = ("720 if op.Wallpaper.par.Format.eval() == 'tall' else 1280", "1280 if op.Wallpaper.par.Format.eval() == 'tall' else 720")
common = open(F + '/modules/shaders/common.glsl', encoding='utf-8').read()


def sized(o):
    o.par.outputresolution = 'custom'
    o.par.resolutionw.expr, o.par.resolutionh.expr = SIZE


def shader(name, inputs, x, y, fmt='rgba8fixed'):
    d = ensure(W, textDAT, name + '_pixel', x, y - 110)
    d.text = common + '\n' + open(F + '/modules/shaders/%s.frag' % name, encoding='utf-8').read()
    g = ensure(W, glslmultiTOP, name, x, y)
    g.par.pixeldat = d.name
    g.par.tops = ' '.join(inputs)
    sized(g)
    g.par.format = fmt
    g.par.inputextenduv = 'mirror' if 'mirror' in g.par.inputextenduv.menuNames else g.par.inputextenduv.menuNames[0]
    N = "op('now')['%s']"
    U = "op.Wallpaper.par.%s"
    wide = "(op.Wallpaper.par.Format.eval() == 'wide')"
    vecs = [('uNow', [N % 'beat', N % 'seconds', N % 'hit', N % 'guitar']),
            ('uSet', [N % 'affect', N % 'edges', "%s * (.65 if %s else 1)" % (N % 'calm', wide), N % 'reach']),
            ('uFoot', [N % 'xmix', N % 'ends', N % 'beats', N % 'dim']),
            ('uClips', [N % 'aa', N % 'ca', N % 'ab', N % 'cb']),
            ('uVP', ['%s if %s else .5' % (N % 'vpxw', wide), '%s if %s else %s' % (N % 'vpyw', wide, N % 'vpy'), '1 if %s else 0' % wide, N % 'low'])]
    vecs += [(u, [N % (t + c) for c in 'rgb'] + ['1']) for u, t in (('uRoot', 'root'), ('uTone1', 'ta'), ('uTone2', 'tb'), ('uTone3', 'tc'))]
    g.seq.vec.numBlocks = len(vecs)
    for i, (u, ex) in enumerate(vecs):
        getattr(g.par, 'vec%dname' % i).val = u
        for c, e in zip('xyzw', ex):
            getattr(g.par, 'vec%dvalue%s' % (i, c)).expr = e
    return g


def feedback(name, target, first, x, y):
    f = ensure(W, feedbackTOP, name, x, y)
    f.inputConnectors[0].connect(W.op(first))
    f.par.top = target
    return f


for k, y in (('a', 0), ('b', -300)):
    mov = ensure(W, moviefileinTOP, 'footage' if k == 'a' else 'footage_b', -400, y)
    mov.par.file = 'private/clips/reel.mp4'
    mov.par.playmode = 'specify'
    mov.par.indexunit = 'frames'
    mov.par.interp = True                          # in-between frames, so the drive can take any speed
    mov.par.index.expr = "op('now')['f%s']" % k
    small = ensure(W, resolutionTOP, 'small' if k == 'a' else 'small_b', -200, y - 150)
    small.inputConnectors[0].connect(mov)
    small.par.outputresolution = 'custom'
    small.par.resolutionw, small.par.resolutionh = 100, 160
    spread = ensure(W, blurTOP, 'spread' if k == 'a' else 'spread_b', 0, y - 150)
    spread.inputConnectors[0].connect(small)
    spread.par.size = 14
shader('frame', ['footage', 'footage_b', 'spread', 'spread_b'], 0, 0)
shader('expo', ['frame', 'expo_back'], 200, -150, 'rgba16float')
feedback('expo_back', 'expo', 'frame', 200, -350)
shader('look_dusk', ['frame', 'expo'], 450, 300)
shader('look_ink', ['frame'], 450, 150)
shader('look_wash', ['frame', 'expo'], 450, 0)
shader('look_echo', ['frame', 'echo_back'], 450, -150, 'rgba16float')
feedback('echo_back', 'look_echo', 'frame', 450, -350)
shader('look_points', ['frame'], 450, -500)
shader('veil', ['look_ink', 'veil_back'], 450, -650, 'rgba16float')
feedback('veil_back', 'veil', 'look_ink', 250, -650)
shader('look_veil', ['veil', 'look_ink', 'expo'], 650, -650)
for n, par, y in (('pick_a', 'Look', 150), ('pick_b', 'Blendto', 0)):
    s = ensure(W, switchTOP, n, 700, y)
    for i, l in enumerate(LOOKS):
        s.inputConnectors[i].connect(W.op('look_' + l))
    s.par.index.expr = 'op.Wallpaper.par.Look.menuIndex' if n == 'pick_a' else "op('now')['blendto']"
mix = ensure(W, crossTOP, 'mix', 850, 80)
mix.inputConnectors[0].connect(W.op('pick_a'))
mix.inputConnectors[1].connect(W.op('pick_b'))
mix.par.cross.expr = "op('now')['blend']"
shader('final', ['look_dusk', 'mix', 'mics', 'chords'], 1050, 80)
out = ensure(W, nullTOP, 'out', 1250, 80)
out.inputConnectors[0].connect(W.op('final'))

movie = ensure(W, moviefileoutTOP, 'movie', 1450, 80)
movie.inputConnectors[0].connect(out)
movie.par.type = 'movie'
movie.par.videocodec = 'mjpa'
movie.par.qualityscale = 1
movie.par.fps = FPS
movie.par.record = False
W.op('export').module.refresh_presets()
W.op('tunes').module.load()
W.op('export').module.speakers()

# ---- the window: picture on the left, controls on the right
UI = ensure(P, containerCOMP, 'window_panel', 250, 0)
UI.par.w, UI.par.h = 1500, 860
UI.par.bgcolorr = UI.par.bgcolorg = UI.par.bgcolorb = .06
UI.par.bgalpha = 1
pic = ensure(UI, containerCOMP, 'picture', 0, 0)
pic.par.x, pic.par.y, pic.par.w, pic.par.h = 0, 0, 1080, 860
pic.par.top = W.path + '/out'
pic.par.topfill = 'best'
pars = ensure(UI, parameterCOMP, 'controls', 0, -200)
pars.par.x, pars.par.y, pars.par.w, pars.par.h = 1090, 500, 400, 350
pars.par.op = W.path
pars.par.builtin = False
pars.par.custom = True
pars.par.header = False
pars.par.pagenames = False
st.par.outputresolution = 'custom'
st.par.resolutionw, st.par.resolutionh = 400, 100
st.par.fontsizex = 20
st.par.bgalpha = 0
info = ensure(UI, containerCOMP, 'where', 0, -400)
info.par.x, info.par.y, info.par.w, info.par.h = 1090, 380, 400, 100
info.par.top = W.path + '/status'
win = ensure(P, windowCOMP, 'window', 450, 0)
win.par.winop = UI.path
win.par.title = 'TDwallpaper'
win.par.closeescape = False
key.par.panels = UI.path                    # keys only count while the TDwallpaper window has the focus

result = {'errors': {o.path: o.errors() for o in W.findChildren(depth=1) if o.errors()},
          'warnings': {o.path: o.warnings() for o in W.findChildren(depth=1) if o.warnings()}}
