#!/usr/bin/env python3
"""voice_raw.mp3 (ElevenLabs, Logan, eleven_v4, 62.85 s) -> voiceover.wav (48 kHz mono, ~58.3 s) + words.json.
Tightens the pauses (keeps short dramatic beats), then atempo 1.03 (pitch kept). Word times (Scribe alignment)
are snapped out of the detected pauses and mapped through the same cuts."""
import json, subprocess, numpy as np, soundfile as sf
SR, TEMPO = 48000, 1.03
W = """Poland 0.08 0.48|now 0.56 0.72|spends 0.8 1.12|more 1.28 1.44|of 1.52 1.6|its 1.68 1.76|economy 1.8 2.24|on 2.28 2.32|defense 2.4 2.88|than 2.96 3.04|the 3.12 3.2|U.S. 3.28 3.6|does. 3.68 4.24|Europe 4.56 4.88|is 4.96 5.04|rearming 5.12 5.68|fast, 5.76 6.4|and 6.44 6.48|America 6.56 7.12|is 7.36 7.52|part 7.64 7.76|of 7.8 7.84|the 7.92 8|reason. 8.2 8.8|This 8.88 9.28|is 9.36 9.52|World 9.6 9.84|Unfolded. 9.92 10.96|In 11.093 11.12|1949, 11.16 12.507|America 12.693 12.88|and 12.96 13.04|Western 13.12 13.44|Europe 13.52 13.84|formed 14 14.16|NATO. 14.24 14.96|For 15.04 15.12|decades, 15.24 15.8|American 15.84 16.32|troops 16.4 16.72|stood 16.84 16.96|guard. 17.04 17.68|When 17.76 17.84|the 17.88 17.92|Cold 18 18.16|War 18.24 18.48|ended, 18.68 19.12|Europe 19.2 19.52|shrank 19.6 19.84|its 19.92 20.08|armies. 20.2 20.88|Then 20.96 21.2|in 21.36 21.52|2022, 21.68 22.72|Russia 22.8 23.12|launched 23.16 23.44|a 23.52 23.68|full-scale 23.76 24.24|invasion 24.32 24.72|of 24.8 24.88|Ukraine. 24.96 25.68|Even 25.76 26.08|Germany 26.16 26.64|changed 26.72 26.96|its 27.04 27.2|constitution 27.28 27.92|to 28 28.16|borrow 28.28 28.4|for 28.48 28.56|defense. 28.88 29.44|The 29.577 29.6|EU 29.68 30|offered 30.08 30.4|150 30.48 31.4|billion 31.44 31.92|euros 32 32.32|in 32.4 32.48|loans 32.56 32.88|for 32.96 33.04|European-made 33.12 33.84|weapons. 33.92 34.72|In 34.8 34.88|January 34.96 35.36|2026, 35.44 36.64|Washington 36.72 37.12|threatened 37.2 37.52|tariffs 37.6 38|on 38.08 38.24|Denmark 38.36 38.64|and 38.72 38.8|others 38.88 39.2|over 39.28 39.44|Greenland. 39.52 40.32|Days 40.44 40.56|later, 40.64 41.12|a 41.2 41.28|new 41.36 41.52|U.S. 41.6 41.84|strategy 41.92 42.48|asked 42.56 42.8|Europe 42.88 43.12|to 43.2 43.28|lead 43.36 43.52|its 43.64 43.76|own 43.84 44|defense. 44.08 44.969|But 45.031 45.04|there's 45.12 45.28|a 45.32 45.36|catch. 45.44 46.16|Europe 46.24 46.48|still 46.64 46.88|leans 46.96 47.2|on 47.24 47.28|American 47.36 47.76|spy 47.84 48.16|satellites 48.24 48.8|and 48.88 48.92|the 48.96 49.04|U.S. 49.2 49.44|nuclear 49.52 49.84|shield. 50 50.72|Building 50.8 50.88|its 50.96 51.12|own 51.2 51.44|will 51.52 51.68|take 51.8 51.92|years. 52.08 52.893|In 52.96 53.12|June 53.24 53.36|2026, 53.44 54.6|the 54.64 54.72|U.S. 54.8 55.2|trimmed 55.36 55.52|the 55.6 55.68|forces 55.84 56|it 56.08 56.16|commits 56.24 56.48|to 56.56 56.64|NATO. 56.72 57.371|Europe 57.44 57.76|covered 57.84 58.08|most 58.16 58.32|of 58.4 58.44|the 58.48 58.56|gap. 58.64 59.2|Would 59.267 59.28|a 59.36 59.4|more 59.44 59.6|independent 59.68 60.32|Europe 60.4 60.72|make 60.8 60.88|the 60.92 60.96|West 61.04 61.28|stronger, 61.36 62.12|or 62.16 62.24|weaker? 62.32 62.88"""
words = [dict(word=a, start=float(b), end=float(c)) for a, b, c in (x.split() for x in W.split('|'))]
# fixes to the forced alignment: '150' (spoken "one hundred fifty") got 0.08 s, 'billion' 1.28 s -> split by syllables (done above),
# 'constitution' started late and 'defense.' (44.48) was squeezed into the pause -> moved to the speech (done above)

sil = [tuple(map(float, l.split()[:2])) for l in open('silences.txt')]
KEEP = {4.068: .25, 8.357: .30, 10.500: .30, 12.140: .20, 39.890: .18, 44.599: .32, 45.900: .20, 52.526: .18, 58.811: .30, 61.891: .184}
cuts = []                                   # (start, end) removed from the middle of each pause
for s, e in sil:
    keep = KEEP.get(round(s, 3), .15); L = e - s
    if L - keep > .02: cuts.append((s + keep / 2, e - keep / 2))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voice_raw.mp3', '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).copy(); xf = int(.008 * SR); out = []; pos = 0
for s, e in cuts:
    i0, i1 = int(s * SR), int(e * SR); seg = a[pos:i0].copy()
    if out:                                   # 8 ms crossfade across every cut
        prev = out[-1]; n = min(xf, len(prev), len(seg)); r = np.linspace(0, 1, n, dtype=np.float32)
        prev[-n:] = prev[-n:] * (1 - r) + seg[:n] * r; seg = seg[n:]
    out.append(seg); pos = i1
tail = a[pos:].copy(); prev = out[-1]; n = min(xf, len(prev), len(tail)); r = np.linspace(0, 1, n, dtype=np.float32); prev[-n:] = prev[-n:] * (1 - r) + tail[:n] * r; out.append(tail[n:])
sf.write('voice_tight.wav', np.concatenate(out), SR, subtype='FLOAT')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'voice_tight.wav', '-af', f'atempo={TEMPO}', '-ar', str(SR), '-ac', '1', '-c:a', 'pcm_s16le', 'voiceover.wav'], check=True)

def snap(w):                                 # keep words out of the detected pauses
    for s, e in sil:
        if w['start'] < s < w['end'] and (w['end'] - s) > .04: w['end'] = s
        if s <= w['start'] < e: w['start'] = e; w['end'] = max(w['end'], e + .08)
    return w
def remap(t):
    removed = 0.0                            # each cut also loses the 8 ms crossfade overlap
    for s, e in cuts:
        if t >= e: removed += e - s + xf / SR
        elif t > s: removed += t - s
    return (t - removed) / TEMPO
words = [snap(w) for w in words]
for i in range(len(words) - 1):              # no overlaps after snapping
    words[i]['end'] = min(words[i]['end'], words[i + 1]['start'])
outw = [dict(word=w['word'], start=round(remap(w['start']), 3), end=round(remap(w['end']), 3)) for w in words]
json.dump(outw, open('words.json', 'w'), indent=0)
d = sf.info('voiceover.wav').duration
print(f'cuts {len(cuts)} removed {sum(e - s for s, e in cuts):.2f}s  voiceover.wav {d:.2f}s  last word ends {outw[-1]["end"]:.2f}s  words {len(outw)}')
