#!/usr/bin/env python3
"""Cartoon Shorts reference (12 s test): map with flat fills + flag/face/tag/year stickers -> photo scene with flat chibi characters + money ticker.
Copy to workspace/<slug>/make_scenes.py and replace the content. Needs: plates/nam (build_plate.py --name nam --bbox -128 4 -52 58 --width 4096),
bg/<name>.png (AI background), characters/ (make_sprites.js characters.json), words.json + voiceover.wav (ElevenLabs stock voice)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
# sub-national areas = hand-made lon/lat polygons (zonefill clips them to the coastline)
FL = [[-87.6, 31.0], [-85.0, 31.0], [-84.9, 30.7], [-82.2, 30.57], [-81.5, 30.72], [-81.4, 30.0], [-80.6, 28.4], [-80.0, 26.8], [-80.1, 25.4], [-81.1, 25.1],
      [-81.8, 26.1], [-82.8, 27.9], [-82.7, 28.9], [-83.7, 29.9], [-84.4, 29.9], [-85.4, 29.7], [-86.5, 30.4], [-87.6, 30.3]]
TEAL, ORANGE = [70, 196, 200], [236, 142, 40]      # one flat colour per power for the whole video
FILL = dict(fill_a=.8, rim=4, rim_gain=.5, sweep=False)
spec = {"format": "9x16", "fps": 30, "tail": 0.6, "exposure": 1.05, "voice": "voiceover.wav",
 "captions": {"words": "words.json", "y": 0.715, "size": 40},
 "shots": [
  {"type": "map", "t0": 0, "t1": 6.3, "plate": "nam", "tilt_shift": 0,
   "camera": [{"t": 0, "lonlat": [-95, 38], "view_km": 3600, "rot": -.08, "pitch": .1}, {"t": 3.0, "lonlat": [-88, 33], "view_km": 2600, "rot": 0, "pitch": .12},
              {"t": 6.3, "lonlat": [-83, 29.5], "view_km": 1500, "rot": .04, "pitch": .1}],
   "layers": [
    {"type": "zonefill", "t0": 0.1, "regions": ["United States of America"], "color": TEAL, "fill_s": .6, **FILL},
    {"type": "zonefill", "t0": 1.5, "polygons": [FL], "color": ORANGE, "fill_s": .5, **dict(FILL, fill_a=.88)},          # "Spain handed Florida"
    {"type": "fflag", "t0": 1.6, "t1": 3.2, "lonlat": [-82.0, 28.3], "design": "es", "size": .09},
    {"type": "face", "t0": 2.0, "t1": 6.3, "region": "United States of America", "fit": .45, "dy": -.02,
     "look": [[2.0, [0, 0]], [2.6, [.8, .6]]], "mouth": [[2.0, "flat"], [4.4, "grin"]], "brow": [[2.0, "none"], [4.4, "up"]]},
    {"type": "fflag", "t0": 3.3, "lonlat": [-82.0, 28.3], "design": "us", "size": .09},                                  # "to the United States"
    {"type": "tag", "t0": 4.5, "lonlat": [-80.2, 26.4], "text": "$0", "dx": .02}]},                                       # "not a single cent"
  {"type": "photo", "t0": 6.3, "t1": 12.3, "image": "bg/plaza.png", "camera": {"push": [1.0, 1.08]}, "caption_y": .6,
   "characters": [
    {"id": "spanish_envoy", "at": [.3, .86], "h": .26, "script": [{"t": 6.3, "state": "worried"}, {"t": 8.9, "state": "shock"}, {"t": 10.2, "state": "worried"}]},
    {"id": "us_general", "at": [.72, .86], "h": .27, "flip": True, "enter": {"from": [1.2, .86], "t0": 6.4, "t1": 7.6},
     "script": [{"t": 7.6, "state": "point"}, {"t": 9.0, "state": "smile"}]}],
   "layers": [{"type": "ticker", "t0": 8.85, "label": "CLAIMS: ", "prefix": "$", "from": 0, "to": 5000000, "count_s": 1.1, "pos": [.5, .33], "size": 58}]}],
 "overlays": [{"type": "bigtext", "t0": 0.25, "t1": 1.6, "text": "1819", "pos": [.5, .52], "size": 130}],
 "transitions": [{"t": 6.3, "type": "whip", "dir": 1}],
 "sfx": [{"t": 0.25, "name": "pop", "gain": .4}, {"t": 1.6, "name": "pop", "gain": .35}, {"t": 3.3, "name": "flag", "gain": .4}, {"t": 4.5, "name": "ding", "gain": .4},
         {"t": 6.3, "name": "whoosh", "gain": .35}, {"t": 8.9, "name": "tick", "gain": .3}]}
json.dump(spec, open(os.path.join(HERE, 'scenes.json'), 'w'), indent=1); print('scenes.json written')
