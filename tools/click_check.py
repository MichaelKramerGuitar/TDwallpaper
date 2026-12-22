"""Mix a click over an excerpt, to check a beat map by ear.  python tools/click_check.py MASTER.mp3 beatmaps/x.json OUT.mp3
High click = beat 1 of a bar, highest = every 8 bars. One bar of lead-in, no clicks there."""
import json
import subprocess
import sys

import numpy as np

src, bm, out = sys.argv[1:4]
m = json.load(open(bm))
b = np.array(m['beats'])
R, t0, t1 = 44100, b[0] - 2, b[-1] + 1.5
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', src, '-ac', '2', '-ar', str(R), '-f', 'f32le', '-'],
                     capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy() * .75
for i, t in enumerate(b):
    f, g = (2400, .5) if i % 32 == 0 else (1700, .4) if i % m['beats_per_bar'] == 0 else (1100, .25)
    n = np.arange(int(.03 * R)) / R
    k = int((t - t0) * R)
    c = (np.sin(2 * np.pi * f * n) * np.exp(-n * 160) * g).astype(np.float32)[:len(x) - k]
    x[k:k + len(c)] += c[:, None]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(R), '-i', '-', '-b:a', '192k', out],
               input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)
