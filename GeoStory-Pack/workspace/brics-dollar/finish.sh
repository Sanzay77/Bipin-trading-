#!/usr/bin/env bash
# finish.sh <voice.mp3|wav> <summit.png> <port.png> <vault.png>
# Drops in the real ElevenLabs narration (Logan) and the three 9:16 AI backgrounds, re-renders only the
# photo shots (ssaa 2.0), encodes final_9x16.mp4 (+ a smaller share copy), runs QA and re-renders thumbnail 3.
# The map shots are already rendered at final quality in frames/ (they do not depend on these files).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ENGINE="$HERE/../../engine"
VOICE="$1"; SUMMIT="$2"; PORT="$3"; VAULT="$4"
cd "$HERE"; mkdir -p bg

# 1. voice -> voiceover.wav (48 kHz mono); words.json already holds this take's word timings
ffmpeg -v error -y -i "$VOICE" -ar 48000 -ac 1 voiceover.wav
python3 - <<'EOF'
import soundfile as sf, json
d = sf.info('voiceover.wav').duration; w = json.load(open('words.json'))
print(f'voice {d:.2f}s, last word ends {w[-1]["end"]:.2f}s')
assert 50 < d < 66, 'this does not look like the 58 s BRICS narration'
EOF

# 2. backgrounds -> bg/<name>.png, 1152x2048 (9:16); a 16:9 file is refused (it would be cropped badly)
python3 - "$SUMMIT" "$PORT" "$VAULT" <<'EOF'
import sys
from PIL import Image
for src, name in zip(sys.argv[1:], ['summit', 'port', 'vault']):
    im = Image.open(src).convert('RGB'); w, h = im.size
    assert h > w * 1.6, f'{name}: {w}x{h} is not a 9:16 image - use the vertical (1152x2048) generation'
    im.resize((1152, 2048), Image.LANCZOS).save(f'bg/{name}.png'); print(f'bg/{name}.png <- {src} ({w}x{h})')
EOF

# 3. scenes.json now points at bg/<name>.png; drop the photo-shot frames (and any frames past the new end)
python3 make_scenes.py
python3 - <<'EOF'
import json, math, os, soundfile as sf
s = json.load(open('scenes.json')); fps = s['fps']; nf = math.ceil((sf.info('voiceover.wav').duration + s['tail']) * fps); gone = 0
for f in range(0, 4000):
    t = f / fps; p = f'frames/{f:05d}.jpg'
    photo = any(sh['type'] == 'photo' and sh['t0'] <= t < sh['t1'] for sh in s['shots'])
    if os.path.exists(p) and (photo or f >= nf): os.remove(p); gone += 1
print(f'{gone} frames to re-render (photo shots), {nf} frames total')
EOF

# 4. render the missing frames at ssaa 2.0 and encode with the real voice (-14 LUFS)
rm -f final_layout_preview.mp4 final_9x16_silent.mp4
cd "$ENGINE"
python3 -m geostory.build "$HERE/scenes.json" --voice "$HERE/voiceover.wav" --out "$HERE/final_9x16.mp4" --procs 4 --ssaa 2.0
ffmpeg -v error -y -i "$HERE/final_9x16.mp4" -c:v libx264 -preset slow -crf 24 -c:a copy -movflags +faststart "$HERE/share_9x16.mp4"
python3 tools/qa.py "$HERE"
sed -i 's#bg/_preview_vault.png#bg/vault.png#' "$HERE/thumbs/t3.json"
python3 tools/thumbnail.py "$HERE/thumbs/t3.json" "$HERE/thumbs/thumb3.jpg"
ls -la "$HERE"/final_9x16.mp4 "$HERE"/share_9x16.mp4 "$HERE"/thumbs/thumb3.jpg
