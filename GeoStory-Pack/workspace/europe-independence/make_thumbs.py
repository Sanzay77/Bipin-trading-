#!/usr/bin/env python3
"""3 fresh 9:16 thumbnails (1080x1920) for "Why Is Europe Becoming More Independent of America?" - built with engine/tools/thumbnail.py.
Reuses the colours and helpers of make_scenes.py (everything above its shot list)."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ENGINE = os.path.join(HERE, '..', '..', 'engine')
src = open(os.path.join(HERE, 'make_scenes.py')).read().split('shots = []')[0]; G = {'__file__': os.path.join(HERE, 'make_scenes.py')}; exec(src, G)
K, zf, card, badge, mbadge, CRIMEA = G['K'], G['zf'], G['card'], G['badge'], G['mbadge'], G['CRIMEA']
TEAL, BLUE, CRIMSON, EUROPE, LL = G['TEAL'], G['BLUE'], G['CRIMSON'], G['EUROPE'], G['LL']
OUT = os.path.join(HERE, 'thumbs'); os.makedirs(OUT, exist_ok=True)
def still(plate, lonlat, view, rot=0.0, pitch=0.0): return [K(0, lonlat, view, rot, pitch, None), K(1, lonlat, view, rot, pitch, 'lin')]
T = {
 # 1: the whole Atlantic - America teal, Europe blue, a shield over Europe
 't1': {"shot": {"type": "map", "plate": "atlantic", "camera": still('atlantic', [-38, 45], 9200, -.28, -.38),
                 "layers": [zf(["United States of America"], TEAL, -5, fa=.8), zf(EUROPE, BLUE, -5, fa=.75),
                            {"type": "route", "t0": -3, "t1": -2, "points": [LL["washington"], LL["brussels"]], "color": [235, 245, 255], "width": 7, "dash": 26, "curve": .2, "until": 9},
                            {"type": "sflag", "design": "us", "t0": -3, "pos": [.27, .58], "size": .3},
                            {"type": "sflag", "design": "eu", "t0": -3, "pos": [.73, .47], "size": .3},
                            badge("question", -3, 9, [.5, .68], size=.16)]},
        "text": {"words": ["EUROPE", "BREAKING", "AWAY?"], "highlight": ["AWAY?"], "pos": "top", "size": 92}},
 # 2: Poland lit crimson with the spending bars (the hook number of the video)
 't2': {"shot": {"type": "map", "plate": "europe", "camera": still('europe', [19.2, 51.0], 1500, 0, -.08),
                 "layers": [zf(["Poland"], CRIMSON, -5, fa=.78),
                            {"type": "fflag", "t0": -3, "lonlat": LL["warsaw"], "design": "pl", "size": .2, "dy": .06},
                            {"type": "bars", "t0": -3, "title": "DEFENSE SPENDING, % OF GDP", "decimals": 2, "unit": "%", "scale": 1.6, "bar_x": .33, "bar_w": .39,
                             "rows": [["POLAND", 4.48, True, CRIMSON], ["U.S.", 3.22, False, TEAL]]}]},
        "text": {"words": ["POLAND", "VS", "AMERICA"], "highlight": ["POLAND"], "pos": "bottom", "size": 108}},
 # 3: Europe rearming - the continent blue, tanks photo card, arrow up
 't3': {"shot": {"type": "map", "plate": "europe", "camera": still('europe', [12.5, 50.5], 2650, 0, -.12),
                 "layers": [zf(EUROPE, BLUE, -5, fa=.7),
                            dict(card("tanks", -3, 9, [.66, .5], size=.48), rot=.05),
                            badge("up", -3, 9, [.86, .37], size=.17)]},
        "text": {"words": ["EUROPE", "IS", "REARMING"], "highlight": ["REARMING"], "pos": "top", "size": 112}},
}
for name, d in T.items():
    spec = {"workspace": HERE, "format": "9x16", "t": .5, "tint": [1.08, 1.08, 1.08], **d}
    p = os.path.join(OUT, name + '.json'); json.dump(spec, open(p, 'w'), indent=1)
    subprocess.run([sys.executable, os.path.join(ENGINE, 'tools', 'thumbnail.py'), p, os.path.join(OUT, name.replace('t', 'thumb') + '.jpg')], check=True)
