#!/usr/bin/env python3
"""Original music bed for this Short, synthesized from scratch (no samples, no loops from anywhere -> nothing to license).
D minor, 100 BPM trailer-documentary style: string-like ostinato, sub bass, pads, kick/taiko hits, risers. Sections cut on story beats."""
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 44100; BPM = 100.0; BEAT = 60 / BPM; BAR = 4 * BEAT; rng = np.random.default_rng(11)
END = 59.6; N = int(END * SR); bus = {k: np.zeros(N) for k in ('str', 'pad', 'bass', 'drum', 'fx')}
def hz(n): return 440.0 * 2 ** ((n - 69) / 12)                         # MIDI -> Hz
def lp(x, f, o=2): return sosfilt(butter(o, min(f, SR * .45), 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)
def saw(f, n, ph=0.0):                                                   # PolyBLEP band-limited saw
    t = (ph + np.arange(n) * f / SR) % 1.0; dt = f / SR; y = 2 * t - 1
    m1 = t < dt; x = t[m1] / dt; y[m1] -= x + x - x * x - 1
    m2 = t > 1 - dt; x = (t[m2] - 1) / dt; y[m2] -= x * x + x + x + 1
    return y
def adsr(n, a, d, s, r, hold=None):
    hold = n if hold is None else hold; t = np.arange(n) / SR; e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip((np.arange(n) - hold) / max(r * SR, 1), 0, 1); return e * (1 - rel)
def put(b, x, t0, g=1.0):
    i = int(t0 * SR)
    if i >= N: return
    m = min(len(x), N - i); bus[b][i:i + m] += x[:m] * g
CH = {'Dm': [62, 65, 69], 'Bb': [58, 62, 65], 'F': [57, 60, 65], 'C': [55, 60, 64], 'Gm': [55, 58, 62], 'A': [57, 61, 64], 'Dsus': [62, 64, 69], 'Am': [57, 60, 64]}
ROOT = {'Dm': 38, 'Bb': 34, 'F': 41, 'C': 36, 'Gm': 43, 'A': 45, 'Dsus': 38, 'Am': 45}
def pad(chord, t0, dur, g=.18, cut=1400):
    n = int((dur + 1.2) * SR); x = np.zeros(n)
    for m in CH[chord] + [CH[chord][0] - 12]:
        for dc in (-7, 0, 7): x += saw(hz(m) * 2 ** (dc / 1200), n, rng.random())
    put('pad', lp(x, cut, 2) * adsr(n, .7, 1.0, .85, 1.0, int(dur * SR)) * g / 12, t0)
def ostinato(chord, t0, dur, g=.22, pat=(0, 0, 2, 0, 1, 0, 2, 3), cut=2600, step=.5):
    notes = [CH[chord][0], CH[chord][1], CH[chord][2], CH[chord][0] + 12]; k = 0; t = t0
    while t < t0 + dur - 1e-6:
        m = notes[pat[k % len(pat)]] - 12; n = int(.26 * SR); x = (saw(hz(m), n) + .5 * saw(hz(m) * 1.003, n)) * adsr(n, .006, .09, .25, .06, int(.18 * SR))
        acc = 1.15 if k % 4 == 0 else .85; put('str', lp(x, cut, 2) * g * acc, t); t += BEAT * step; k += 1
def bass(chord, t0, dur, g=.5, pulse=True):
    m = ROOT[chord]; t = t0
    if pulse:
        while t < t0 + dur - 1e-6:
            n = int(BEAT * .9 * SR); tt = np.arange(n) / SR; x = np.sin(2 * np.pi * hz(m) * tt) + .25 * lp(saw(hz(m), n), 400); put('bass', x * adsr(n, .005, .25, .55, .08, int(BEAT * .75 * SR)) * g, t); t += BEAT
    else:
        n = int((dur + .5) * SR); tt = np.arange(n) / SR; x = np.sin(2 * np.pi * hz(m) * tt) + .2 * lp(saw(hz(m), n), 300); put('bass', x * adsr(n, .3, 1, .9, .5, int(dur * SR)) * g * .8, t0)
def kick(t, g=1.0):
    n = int(.45 * SR); tt = np.arange(n) / SR; f = 46 + 95 * np.exp(-tt * 28); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7.5) + lp(rng.standard_normal(n), 3000) * np.exp(-tt * 90) * .25; put('drum', x * g, t)
def snare(t, g=.5):
    n = int(.35 * SR); tt = np.arange(n) / SR; x = hp(lp(rng.standard_normal(n), 6000), 900) * np.exp(-tt * 16) + np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 25) * .6; put('drum', x * g, t)
def hat(t, g=.12, open_=False):
    n = int((.2 if open_ else .06) * SR); tt = np.arange(n) / SR; x = hp(rng.standard_normal(n), 7000) * np.exp(-tt * (18 if open_ else 70)); put('drum', x * g, t)
def taiko(t, g=1.0):
    n = int(1.6 * SR); tt = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(58 + 40 * np.exp(-tt * 18)) / SR) * np.exp(-tt * 3.2) * 1.2 + lp(rng.standard_normal(n), 900) * np.exp(-tt * 14) * .7; put('drum', x * g, t); put('fx', x * g * .5, t)
def riser(t_end, dur=1.6, g=.35):
    n = int(dur * SR); u = np.linspace(0, 1, n); nz = rng.standard_normal(n); out = np.zeros(n)
    for i in range(0, n, 1024): f = 300 * (16 ** u[min(n - 1, i + 512)]); s = lp(nz[max(0, i - 1024):i + 1024], f, 2); out[i:i + 1024] = s[-len(out[i:i + 1024]):]
    tone = np.sin(2 * np.pi * np.cumsum(220 * 2 ** (u * 1.5)) / SR) * .25; put('fx', (out + tone) * u ** 2.2 * g, t_end - dur)
def subdrop(t, g=.9):
    n = int(1.6 * SR); tt = np.arange(n) / SR; x = np.sin(2 * np.pi * np.cumsum(90 * np.exp(-tt * 1.4) + 28) / SR) * np.exp(-tt * 1.6); put('bass', x * g, t)
def shimmer(t, g=.18):
    for i, m in enumerate((81, 86, 88, 93)):
        n = int(1.8 * SR); tt = np.arange(n) / SR; x = (np.sin(2 * np.pi * hz(m) * tt) + .3 * np.sin(4 * np.pi * hz(m) * tt)) * np.exp(-tt * 2.2) * np.minimum(1, tt / .005); put('fx', x * g, t + i * .09)
def tick(t, g=.16):
    n = int(.05 * SR); tt = np.arange(n) / SR; put('drum', np.sin(2 * np.pi * 2100 * tt) * np.exp(-tt * 120) * g, t)
def drums(t0, dur, style='drive', g=1.0):
    t = t0; b = 0
    while t < t0 + dur - 1e-6:
        if style == 'drive':
            kick(t, g); kick(t + BEAT * 1.5, g * .7); snare(t + BEAT, .45 * g); kick(t + BEAT * 2, g); snare(t + BEAT * 3, .5 * g)
            for e in range(8): hat(t + e * BEAT / 2, .10 * g if e % 2 else .06 * g)
        elif style == 'half':
            kick(t, g); snare(t + BEAT * 2, .55 * g); kick(t + BEAT * 3.5, .6 * g)
            for e in range(4): hat(t + e * BEAT + BEAT / 2, .08 * g)
        elif style == 'light':
            kick(t, .6 * g); kick(t + BEAT * 2, .5 * g); hat(t + BEAT, .05 * g); hat(t + BEAT * 3, .05 * g)
        t += BAR; b += 1
def section(t0, t1, chords, drum=None, osti=True, puls=True, g=1.0, cut=2600, step=.5, dg=1.0):
    t = t0; i = 0
    while t < t1 - 1e-6:
        d = min(BAR, t1 - t); c = chords[i % len(chords)]; pad(c, t, d, .18 * g); bass(c, t, d, .45 * g, puls)
        if osti: ostinato(c, t, d, .22 * g, cut=cut, step=step)
        t += BAR; i += 1
    if drum: drums(t0, t1 - t0, drum, dg * g)
# ---- the arrangement, cut on the story beats (times = voiceover timeline)
section(0.00, 8.30, ['Dm', 'Bb', 'F', 'C'], 'drive', g=1.0)                       # hook: Poland vs US, Europe rearming
taiko(0.0, .9); riser(8.30, 1.5, .3)
taiko(8.30, 1.1); shimmer(8.32); pad('Dm', 8.30, 2.0, .26, 1800); bass('Dm', 8.30, 2.0, .5, False)   # "This is World Unfolded" ident
section(10.28, 19.80, ['Dm', 'Gm', 'Bb', 'A'], 'light', osti=True, g=.8, cut=1800, step=1.0)       # 1949 -> Cold War -> shrinking armies
riser(19.80, 1.6, .38)
taiko(19.80, 1.2); kick(19.80, 1.0)
section(19.80, 32.00, ['Dm', 'Bb', 'Gm', 'A'], 'drive', g=1.05, dg=1.1)               # 2022 invasion, Germany, EU 150bn
taiko(23.57, .55); taiko(27.16, .55)
taiko(32.00, .8)
section(32.00, 41.60, ['Gm', 'Dm', 'Bb', 'C'], 'half', g=.95, step=.5)                # Greenland tariffs, new US strategy
riser(41.55, 1.4, .3)
subdrop(41.63, 1.0); taiko(41.63, .9)                                                    # "But there's a catch": drop out
pad('Dm', 41.70, 1.1, .12, 900)
section(42.70, 48.80, ['Dm', 'Bb'], None, osti=True, puls=False, g=.75, cut=1500, step=1.0)  # satellites, nuclear shield, takes years
for k in range(int((48.8 - 42.7) / (BEAT / 2))): tick(42.70 + k * BEAT / 2, .14 if k % 2 == 0 else .09)
riser(48.80, 1.5, .34)
taiko(48.80, 1.0)
section(48.80, 52.98, ['Dm', 'Bb'], 'drive', g=1.0)                                       # June 2026: US trims forces
taiko(52.98, .7)
section(52.98, 54.65, ['F', 'C'], 'drive', g=1.0)                                          # Europe covered most of the gap
section(54.65, 58.20, ['Dsus', 'Bb'], 'half', g=.9, cut=2000, step=.5)                     # stronger, or weaker?
riser(58.10, 2.0, .3); taiko(58.10, 1.2); shimmer(58.14, .14); pad('Dm', 58.10, 1.4, .2, 1500); bass('Dm', 58.10, 1.4, .5, False)
# ---- mix: light reverb on strings/pads/fx, glue, gentle limiter
ir_n = int(1.9 * SR); ir = rng.standard_normal(ir_n) * np.exp(-np.arange(ir_n) / SR * 3.2); ir = lp(ir, 5000); ir /= np.sqrt(np.sum(ir ** 2))
wet = lambda x, a: x + fftconvolve(x, ir)[:N] * a
mix = wet(bus['str'], .35) * 1.0 + wet(bus['pad'], .5) * 1.0 + lp(bus['bass'], 220) * 1.0 + bus['drum'] * .75 + wet(bus['fx'], .6) * .9
mix = hp(mix, 30); mix /= np.percentile(np.abs(mix), 99.7) + 1e-9; mix = np.tanh(mix * 1.15) * .85
f = int(.02 * SR); mix[:f] *= np.linspace(0, 1, f); mix[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))
sf.write('music.wav', mix.astype(np.float32), SR); print('music.wav', len(mix) / SR, 's  peak', np.abs(mix).max().round(3), ' rms', np.sqrt(np.mean(mix ** 2)).round(3))
