# Export: the whole chorus, every frame rendered in turn (slower or faster than real time, never a dropped frame),
# then ffmpeg makes a 1080p H.264 .mp4 with the original sound in Exports/.
#   start() -> warm-up (30 frames, so trails exist) -> record frames 1..2154 -> ffmpeg -> done
import glob
import json
import os
import shutil
import subprocess
import time

WARM = 30
SETTINGS = ['Look', 'Blendto', 'Blend', 'Affect', 'Edges', 'Calm', 'Reach', 'Format', 'Arc']
J = {'state': 'idle', 'proc': None, 'msg': '', 'n': 0}


def find_ffmpeg():
    home = os.path.expanduser('~')
    for c in [shutil.which('ffmpeg')] + \
            glob.glob(home + '/AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe') + \
            glob.glob(home + '/AppData/Local/Microsoft/WinGet/Packages/*FFmpeg*/*/bin/ffmpeg.exe') + \
            glob.glob('C:/ffmpeg*/bin/ffmpeg.exe') + glob.glob('C:/Program Files/ffmpeg*/bin/ffmpeg.exe'):
        if c and os.path.exists(c):
            return c


def settings():
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in
            ((k, getattr(op.Wallpaper.par, k).eval()) for k in SETTINGS)}


def save_settings():
    name = time.strftime('settings_%Y-%m-%d_%H%M%S')
    with open(os.path.join(project.folder, 'presets', name + '.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(name=name, **settings()), f, indent=1)
    refresh_presets()
    J['msg'] = 'saved ' + name


def refresh_presets():
    names = sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(project.folder, 'presets', '*.json')))
    p = op.Wallpaper.par.Preset
    p.menuNames, p.menuLabels = names, [n.replace('_', ' ') for n in names]


def load_settings(name):
    with open(os.path.join(project.folder, 'presets', name + '.json'), encoding='utf-8') as f:
        d = json.load(f)
    op.Wallpaper.par.Tour = False
    for k in SETTINGS:
        if k in d:
            setattr(op.Wallpaper.par, k, d[k])


def start():
    if J['state'] != 'idle':
        return
    W = op.Wallpaper
    if not find_ffmpeg():
        J['msg'] = 'export needs ffmpeg'
        return
    os.makedirs(os.path.join(project.folder, 'Exports'), exist_ok=True)
    blend = '-%s%d' % (W.par.Blendto.eval(), round(W.par.Blend.eval() * 100)) if W.par.Blend.eval() > 0 else ''
    tag = 'tour' if W.par.Tour.eval() else W.par.Look.eval() + blend
    mu = W.op('music').module
    J['frames'] = W.op('tunes').module.frames()
    J['sec'] = min(mu.seconds(), mu.info().get('max_seconds', 1e9))
    J['wav'] = os.path.join(project.folder, 'private', 'tunes', mu.tune() + '.wav')
    title = mu.info()['title'].replace(' ', '').replace("'", '').replace('(', '_').replace(')', '')
    base = '%s_%s_%s_%s' % (title, tag, W.par.Format.eval(), time.strftime('%Y%m%d_%H%M%S'))
    J.update(state='warm', base=base, n=0, msg='', wide=W.par.Format.eval() == 'wide', t0=time.time(), set=settings())
    m = W.op('movie')
    m.par.record = False
    m.par.file = 'Exports/%s_raw.mov' % base
    project.realTime = False
    op('/').time.play = True
    speakers()
    op('/').time.frame = J['frames'] - WARM


def cancel():
    if J['state'] in ('warm', 'record'):
        op.Wallpaper.op('movie').par.record = False
        _live()
        J.update(state='idle', msg='export stopped')
        speakers()


def speakers():
    """Sound comes out only while the tune plays in real time: never paused, never during an export."""
    op.Wallpaper.op('speakers').par.active = bool(op('/').time.play and project.realTime and J['state'] == 'idle')


def _live():
    project.realTime = True


def poll():
    """While encoding the timeline is paused, so frame_start may not run: check on ffmpeg by the clock instead."""
    if J['state'] == 'encode':
        frame_start()
    if J['state'] == 'encode':
        op.Wallpaper.op('status').par.text = 'making the mp4 ...  %d s' % (time.time() - J['enc0'])
        run("op.Wallpaper.op('export').module.poll()", delayMilliSeconds=1000, delayRef=op.TDResources)


def frame_start():
    """Called at the start of every frame by tick."""
    s = J['state']
    if s == 'idle':
        return
    f = int(round(op('/').time.frame))
    m = op.Wallpaper.op('movie')
    if s == 'warm' and f <= 5:
        op('/').time.frame = 1
        m.par.record = True
        J.update(state='record', n=1)
    elif s == 'record':
        J['n'] += 1
        if J['n'] > J['frames']:
            m.par.record = False
            _live()
            J.update(state='closing', n=0)
    elif s == 'closing':                                             # let Movie File Out cook on and close its file
        J['n'] += 1
        if J['n'] > 45:
            J['state'] = 'encode_next'
    elif s == 'encode_next':
        J['state'] = 'encode'
        J['was_playing'] = op('/').time.play
        op('/').time.play = False                                    # leave the processor to ffmpeg
        _encode()
        J['enc0'] = time.time()
        run("op.Wallpaper.op('export').module.poll()", delayMilliSeconds=1000, delayRef=op.TDResources)
    elif s == 'encode' and J['proc'].poll() is not None:
        op('/').time.play = bool(op.Wallpaper.par.Play.eval())
        ok = J['proc'].returncode == 0
        J.update(state='idle', msg='exported to the Exports folder' if ok else 'encoding failed, see the _log.txt in Exports')
        if ok:
            try:
                os.remove(os.path.join(project.folder, 'Exports', J['base'] + '_raw.mov'))       # our own temporary file
            except OSError:
                pass
        speakers()
        op.Wallpaper.op('status').par.text = J['msg']


def _encode():
    F = project.folder
    e = os.path.join(F, 'Exports', J['base'])
    w, h = (1920, 1080) if J['wide'] else (1080, 1920)
    J['log'] = e + '_log.txt'
    J['fade'] = op.Wallpaper.op('music').module.info().get('fade_out', .006)
    cmd = [find_ffmpeg(), '-y', '-loglevel', 'error', '-i', e + '_raw.mov', '-i', J['wav'],
           '-map', '0:v', '-map', '1:a', '-vf',
           'scale=%d:%d:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p' % (w, h),
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-maxrate', '30M', '-bufsize', '60M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
           '-af', 'afade=t=out:st=%.3f:d=%.3f' % (J['sec'] - J['fade'], J['fade']), '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', '-t', '%.3f' % J['sec'], e + '.mp4']
    with open(e + '.json', 'w', encoding='utf-8') as f:
        json.dump(J['set'], f, indent=1)
    with open(J['log'], 'w') as log:
        J['proc'] = subprocess.Popen(cmd, creationflags=0x08000000 if os.name == 'nt' else 0, stdout=subprocess.DEVNULL, stderr=log,
                                     stdin=subprocess.DEVNULL)


def status():
    s = J['state']
    if s in ('warm', 'record'):
        return 'exporting  %d%%' % (100 * J['n'] / J['frames'])
    if s == 'closing' or s.startswith('encode'):
        return 'making the mp4 ...'
    return J['msg']
