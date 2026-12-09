#!/usr/bin/env python3
"""WORLD UNFOLDED - "Why Is Europe Becoming More Independent of America?"  9:16 Short (~59.4 s).
Voice: ElevenLabs stock voice "Logan" (voiceover.wav; word timings in words.json). Music: music.wav (original, made by make_music.py).
Story on floating, bright maps:  Poland close-up (hook) -> Europe (spending bars, Europe rearms) -> Atlantic (America, channel ident,
1949 NATO, US troops, Cold War) -> Europe (2022 invasion, Germany, EU loans) -> Atlantic (Greenland tariffs, US strategy) ->
Europe (the catch: satellites + nuclear shield) -> Atlantic (June 2026 cuts, Europe fills the gap, zoom out: stronger or weaker?).
Colours (whole video): USA teal, Europe/EU blue, Poland crimson (hook), Russia dark red, Ukraine gold, Germany amber, Denmark coral,
Greenland ice, the other tariffed countries violet. Crimea is never coloured as Russia (UN GA 68/262)."""
import json, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))

TEAL, BLUE, CRIMSON, RUS, GOLD = [70, 196, 200], [64, 120, 255], [235, 50, 80], [190, 30, 35], [255, 205, 40]
AMBER, CORAL, ICE, VIOLET, FLASH = [255, 170, 30], [255, 90, 90], [120, 230, 255], [170, 110, 255], [255, 236, 190]
GREEN, RED, CREAM = [80, 230, 120], [255, 80, 80], [255, 244, 222]
CRIMEA = [[32.3, 45.35], [33.4, 46.25], [34.7, 46.2], [35.5, 45.55], [36.62, 45.5], [36.62, 44.95], [35.3, 44.5], [33.7, 44.3], [32.3, 45.1]]
EU27 = ["Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Ireland",
        "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal", "Romania", "Slovakia", "Slovenia", "Spain", "Sweden"]
EUROPE = EU27 + ["United Kingdom", "Norway"]
FOUNDERS = ["United Kingdom", "France", "Belgium", "Netherlands", "Luxembourg", "Norway", "Denmark", "Iceland", "Italy", "Portugal"]   # + USA, Canada = 12 (4 Apr 1949)
TARIFFED = ["Norway", "Sweden", "Finland", "United Kingdom", "Netherlands", "Germany", "France"]                                     # + Denmark = 8 (17 Jan 2026)
LL = {"warsaw": [21.01, 52.23], "washington": [-77.04, 38.9], "brussels": [4.42, 50.88], "london": [-0.13, 51.5], "paris": [2.35, 48.86], "rome": [12.5, 41.9],
      "berlin": [13.4, 52.52], "kyiv": [30.52, 50.45], "moscow": [37.62, 55.75], "copenhagen": [12.57, 55.68], "bucharest": [26.1, 44.43], "vilnius": [25.28, 54.69],
      "madrid": [-3.7, 40.42], "ottawa": [-75.7, 45.42], "lisbon": [-9.14, 38.72], "oslo": [10.75, 59.91]}
FLOAT = {"amp": 8, "tilt": .03}
_C = {}
def centroids(plate):
    if plate not in _C:
        _C[plate] = {}
        for r in json.load(open(os.path.join(HERE, 'plates', plate + '_regions.json'))):
            ring = max((p[0] for p in r['polygons']), key=len); _C[plate][r['name']] = np.array(ring, float).mean(axis=0)
    return _C[plate]
def zf(regions, color, t0, fill_s=1.0, fa=.75, t1=None, out_s=.5, polygons=None, rim_gain=.55):
    d = {"type": "zonefill", "t0": round(t0, 3), "regions": regions, "color": color, "fill_s": fill_s, "out_s": out_s, "fill_a": fa, "rim": 4, "rim_gain": rim_gain, "sweep": False}
    if t1 is not None: d["t1"] = round(t1, 3)
    if "Russia" in regions: d["exclude"] = [CRIMEA]
    if polygons: d["polygons"] = polygons
    return d
def wave(regions, color, t0, src, plate, span=.6, **kw):   # countries light up one after another, spreading out from src
    C = centroids(plate); dist = {r: math.hypot(*(C[r] - np.array(src))) for r in regions}; mx = max(dist.values()) or 1
    return [zf([r], color, t0 + span * dist[r] / mx, **kw) for r in sorted(regions, key=dist.get)]
def flash(regions, t0, dur=.55):   # quick bright pulse on the spoken word
    return zf(regions, FLASH, t0, fill_s=.12, fa=.5, t1=t0 + dur, out_s=.4, rim_gain=.9)
def K(t, lonlat, view, rot=0.0, pitch=0.0, ease='io'):
    k = {"t": round(t, 3), "lonlat": lonlat, "view_km": view, "rot": rot, "pitch": pitch}
    if ease: k["ease"] = ease
    return k
def card(name, t0, t1, pos, size=.38, rot=.04, enter='right'):
    x, y = pos; frm = {'right': [1.3, y], 'left': [-.3, y], 'up': [x, -.2]}[enter]
    return {"type": "sprite", "file": f"assets/card_{name}.png", "t0": t0, "t1": t1, "pos": pos, "size": size, "rot": rot, "bob": .004, "move": [[t0, frm], [t0 + .32, pos]]}
def badge(name, t0, t1, pos, size=.15, **kw): return dict({"type": "sprite", "file": f"assets/badge_{name}.png", "t0": t0, "t1": t1, "pos": pos, "size": size, "bob": .006}, **kw)
def mbadge(name, t0, t1, lonlat, size=.12, **kw): return dict({"type": "msprite", "file": f"assets/badge_{name}.png", "t0": t0, "t1": t1, "lonlat": lonlat, "size": size}, **kw)
def chip(text, t0, t1, y, size=36, x=.5, color=None, **kw):
    d = {"type": "text", "text": text, "t0": t0, "t1": t1, "pos": [x, y], "size": size}
    if color: d["color"] = color
    return dict(d, **kw)
def date(text, t0, t1, y=.305): return {"type": "date", "text": text, "t0": t0, "t1": t1, "y": y, "size": 40}
def big(text, t0, t1, y, size=150, color=CREAM, glow=None, x=.5, stroke=5, **kw):
    d = {"type": "bigtext", "text": text, "t0": t0, "t1": t1, "pos": [x, y], "size": size, "color": color, "stroke": stroke}
    if glow: d["glow"] = glow
    return dict(d, **kw)
def fly(a, b, t0, file, dur=1.0, size=.07, arc=.22, **kw): return dict({"type": "fly", "from": LL[a] if isinstance(a, str) else a, "to": LL[b] if isinstance(b, str) else b, "t0": t0, "dur": dur, "file": file, "size": size, "arc": arc}, **kw)
EURO = "@coin:€:#d4a017"

shots = []
# ===================================================================== A+B 0-6.05  hook: fast zoom onto Poland, spending bars, Europe is rearming
B = {"type": "map", "t0": 0, "t1": 6.05, "plate": "europe", "tilt_shift": 0, "float": FLOAT, "speed_blur": .8,
 "camera": [K(0, [19.4, 52.0], 1750, 0, -.06, None), K(.7, [19.4, 52.0], 1000, 0, 0, 'io'), K(1.5, [19.3, 52.0], 950, 0, 0, 'lin'),
            K(2.5, [17.5, 51.6], 1450, 0, 0, 'out'), K(4.15, [16.8, 51.4], 1600, 0, 0, 'lin'),
            K(5.3, [12.5, 50.6], 2800, 0, -.12, 'ramp'), K(6.05, [12.0, 50.5], 2850, 0, -.12, 'lin')],
 "layers": [zf(["Poland"], CRIMSON, -.6, fill_s=.5, fa=.62, t1=4.75, out_s=.45), flash(["Poland"], .08, .5),
            {"type": "marker", "t0": .2, "t1": 2.2, "lonlat": LL["warsaw"], "label": "WARSAW", "label_dy": -72},
            {"type": "fflag", "t0": .35, "t1": 4.6, "lonlat": LL["warsaw"], "design": "pl", "size": .15, "dy": .075}]
   + wave(EUROPE, BLUE, 4.28, LL["warsaw"], "europe", span=.75, fill_s=.7, fa=.62)
   + [{"type": "bars", "t0": 2.25, "t1": 4.15, "title": "DEFENSE SPENDING, % OF GDP", "decimals": 2, "unit": "%", "scale": 1.6, "bar_x": .33, "bar_w": .39,
       "rows": [["POLAND", 4.48, True, CRIMSON], ["U.S.", 3.22, False, TEAL]]},
      chip("NATO estimates, 2025", 2.6, 4.1, .3, size=28),
      card("tanks", 4.82, 6.0, [.72, .33], size=.4),
      badge("up", 5.44, 6.0, [.88, .2], size=.12)]}
shots.append(B)

# ===================================================================== C 6.05-8.3  ...and America is part of the reason
shots.append({"type": "map", "t0": 6.05, "t1": 8.3, "plate": "atlantic", "tilt_shift": 0, "float": FLOAT, "speed_blur": .8,
 "camera": [K(6.05, [-72, 41], 7400, 0, -.12, None), K(6.75, [-84, 41.5], 6300, 0, -.12, 'out'), K(8.3, [-83, 41.5], 6000, 0, -.12, 'lin')],
 "layers": [zf(["United States of America"], TEAL, 6.22, fill_s=.7, fa=.72),
            {"type": "marker", "t0": 6.5, "lonlat": LL["washington"], "label": "WASHINGTON", "label_dy": -78},
            {"type": "route", "t0": 6.7, "t1": 7.9, "points": [LL["washington"], LL["brussels"]], "color": TEAL, "width": 6, "dash": 22, "curve": .22},
            mbadge("question", 7.5, 8.3, [-98, 40], size=.17)]})

# ===================================================================== D+E 8.3-19.45  ident, 1949 NATO, US troops, Cold War
shots.append({"type": "map", "t0": 8.3, "t1": 19.45, "plate": "atlantic", "tilt_shift": 0, "float": FLOAT, "speed_blur": .7,
 "camera": [K(8.3, [-39, 45], 8500, -.24, -.34, None), K(10.25, [-38, 45], 9200, -.28, -.38, 'out'), K(13.7, [-36, 45.5], 9000, -.36, -.34, 'lin'),
            K(15.0, [6, 50.5], 4300, 0, -.1, 'ramp'), K(19.45, [8, 50.5], 3900, 0, -.1, 'lin')],
 "layers": [zf(["United States of America"], TEAL, 8.3, fill_s=.05, fa=.7, t1=10.35, out_s=.3)]
   + [zf(EUROPE, BLUE, 8.3, fill_s=.05, fa=.55, t1=10.35, out_s=.3)]
   + [zf(["United States of America"], TEAL, 11.83, fill_s=.8, fa=.72), zf(["Canada"], TEAL, 13.33, fill_s=.8, fa=.45)]
   + wave(FOUNDERS, BLUE, 12.25, LL["london"], "atlantic", span=.5, fill_s=.7, fa=.68, t1=17.9, out_s=.5)
   + [mbadge("handshake", 13.1, 14.3, [-38, 47.5], size=.17),
      {"type": "route", "t0": 13.1, "t1": 13.9, "until": 14.6, "points": [LL["washington"], LL["oslo"]], "color": TEAL, "width": 5, "dash": 20, "curve": .2},
      {"type": "route", "t0": 13.2, "t1": 14.0, "until": 14.6, "points": [LL["washington"], LL["paris"]], "color": TEAL, "width": 5, "dash": 20, "curve": .14},
      {"type": "route", "t0": 13.3, "t1": 14.1, "until": 14.6, "points": [LL["washington"], LL["lisbon"]], "color": TEAL, "width": 5, "dash": 20, "curve": .1},
      # US troops arrive in West Germany and stay
      fly("washington", [7.6, 49.8], 14.62, "assets/badge_helmet.png", dur=1.0, size=.075, arc=.18, stay=True, t1=19.45),
      fly("washington", [9.4, 50.9], 14.77, "assets/badge_helmet.png", dur=1.0, size=.075, arc=.2, stay=True, t1=19.45),
      fly("washington", [10.6, 49.3], 14.92, "assets/badge_helmet.png", dur=1.0, size=.075, arc=.22, stay=True, t1=19.45),
      {"type": "label", "t0": 15.7, "t1": 17.0, "lonlat": [9.2, 51.0], "dy": -95, "text": "U.S. TROOPS", "size": 30},
      # the Iron Curtain (drawn north -> south), fades when the Cold War ends
      {"type": "route", "t0": 15.45, "t1": 16.35, "until": 17.55, "points": [[10.9, 54.0], [10.6, 52.6], [10.5, 51.5], [12.1, 50.3], [13.8, 48.8], [15.0, 48.9], [16.5, 47.9], [16.4, 46.6], [13.8, 45.6]],
       "color": [235, 60, 60], "width": 7, "dash": 18, "curve": 0},
      {"type": "label", "t0": 15.8, "t1": 17.4, "lonlat": [15.6, 50.9], "dy": 0, "text": "IRON CURTAIN", "size": 30, "color": [255, 200, 200]}]
   + [zf(EUROPE, BLUE, 17.59, fill_s=.6, fa=.5)]
   + [mbadge("helmet", 17.62 + .05 * i, 19.0, ll, size=.075, scale_keys=[[17.98, 1.0], [18.6, .3]]) for i, ll in enumerate([[2.4, 47.0], [-1.9, 52.6], [12.4, 43.2], [-3.6, 40.2], [16.0, 62.0]])]
   + [chip("THIS IS", 8.35, 10.15, .345, size=34),
      badge("globe", 8.4, 10.15, [.5, .265], size=.15),
      big("WORLD", 8.95, 10.15, .425, size=158, color=[255, 255, 255], glow=[90, 170, 255]),
      big("UNFOLDED", 9.28, 10.15, .51, size=122, color=[255, 222, 120], glow=[255, 150, 40]),
      big("1949", 10.34, 12.95, .215, size=210, color=CREAM, glow=[255, 190, 90]),
      chip("NATO · 12 FOUNDING MEMBERS", 13.33, 15.2, .215, size=36),
      card("coldwar", 16.25, 17.2, [.27, .25], size=.34, rot=-.04, enter='left'),
      big("1991", 17.17, 19.35, .215, size=200, color=CREAM, glow=[255, 190, 90]),
      badge("down", 18.0, 19.35, [.78, .33], size=.16)]})

# ===================================================================== F 19.45-23.5  2022: Russia's full-scale invasion of Ukraine
shots.append({"type": "map", "t0": 19.45, "t1": 23.5, "plate": "europe", "tilt_shift": 0, "float": FLOAT, "speed_blur": .7,
 "shakes": [{"t": 19.8, "dur": .45, "amp": 12}, {"t": 22.36, "dur": .55, "amp": 15}],
 "camera": [K(19.45, [31.0, 50.6], 2050, 0, -.08, None), K(23.5, [32.0, 50.0], 1700, 0, -.08, 'lin')],
 "layers": [zf(["Russia"], RUS, 20.89, fill_s=.9, fa=.72),
            {"type": "fflag", "t0": 20.95, "lonlat": LL["moscow"], "design": "ru", "size": .12, "dy": -.02},
            {"type": "arrow", "t0": 21.3, "t1": 22.1, "points": [[27.6, 52.1], [30.2, 50.75]], "color": [225, 40, 45], "width": 22, "curve": .12},
            {"type": "arrow", "t0": 21.4, "t1": 22.2, "points": [[37.6, 51.3], [36.1, 49.95]], "color": [225, 40, 45], "width": 22, "curve": .1},
            {"type": "arrow", "t0": 21.5, "t1": 22.3, "points": [[40.2, 48.4], [38.0, 47.9]], "color": [225, 40, 45], "width": 22, "curve": -.1},
            {"type": "arrow", "t0": 21.6, "t1": 22.4, "points": [[34.2, 45.6], [33.5, 46.75]], "color": [225, 40, 45], "width": 22, "curve": .1},
            zf(["Ukraine"], GOLD, 22.98, fill_s=.8, fa=.8, polygons=[CRIMEA]),
            {"type": "fflag", "t0": 23.0, "lonlat": [31.4, 49.0], "design": "ua", "size": .14},
            {"type": "marker", "t0": 23.05, "lonlat": LL["kyiv"], "label": "KYIV", "label_dy": -70},
            big("2022", 19.8, 21.4, .215, size=210, color=[255, 255, 255], glow=[255, 70, 60]),
            date("FEB 24, 2022", 20.1, 23.35)]})

# ===================================================================== G+H 23.5-31.95  Germany changes its constitution; EU loans for European-made weapons
shots.append({"type": "map", "t0": 23.5, "t1": 31.95, "plate": "europe", "tilt_shift": 0, "float": FLOAT, "speed_blur": .8,
 "camera": [K(23.5, [10.4, 51.4], 1350, 0, -.06, None), K(26.95, [10.4, 51.2], 1150, 0, -.06, 'lin'), K(28.0, [12.0, 50.6], 2800, 0, -.12, 'ramp'),
            K(31.95, [12.5, 50.6], 2700, 0, -.12, 'lin')],
 "layers": [zf(["Germany"], AMBER, 23.96, fill_s=.8, fa=.78, t1=27.45),
            {"type": "fflag", "t0": 24.0, "t1": 27.45, "lonlat": LL["berlin"], "design": "de", "size": .13, "dy": -.035},
            mbadge("scroll", 24.5, 26.95, [10.4, 51.2], size=.16, dx=-.2, dy=.02),
            mbadge("money", 26.1, 26.95, [10.4, 51.2], size=.14, dx=.21, dy=.03)]
   + wave(EU27, BLUE, 27.26, LL["brussels"], "europe", span=.7, fill_s=.7, fa=.62)
   + [{"type": "marker", "t0": 27.35, "lonlat": LL["brussels"], "label": "BRUSSELS", "label_dy": -72},
      {"type": "fflag", "t0": 27.45, "lonlat": LL["brussels"], "design": "eu", "size": .12, "dy": .045}]
   + [fly("brussels", c, 29.45 + .1 * i, EURO, dur=.95, size=.06, arc=.25) for i, c in enumerate(["warsaw", "bucharest", "vilnius", "madrid", "rome", "paris"])]
   + [date("MARCH 2025", 24.5, 26.1),
      big("DEBT BRAKE", 25.05, 26.95, .215, size=120, color=[255, 255, 255], glow=AMBER),
      chip("DEFENSE ABOVE 1% OF GDP: EXEMPT", 26.15, 26.95, .29, size=32),
      {"type": "ticker", "t0": 28.04, "t1": 31.9, "from": 0, "to": 150, "prefix": "€", "suffix": " BILLION", "count_s": 1.0, "pos": [.5, .215], "size": 86, "color": [255, 214, 90]},
      chip("IN LOANS", 30.06, 31.9, .29, size=36),
      card("factory", 30.6, 31.9, [.72, .44], size=.36)]})

# ===================================================================== I 31.95-37.2  January 2026: tariffs on Denmark and others over Greenland
shots.append({"type": "map", "t0": 31.95, "t1": 37.2, "plate": "atlantic", "tilt_shift": 0, "float": FLOAT, "speed_blur": .8,
 "camera": [K(31.95, [-79, 40.5], 6000, 0, -.12, None), K(34.35, [-78, 40.5], 5500, 0, -.12, 'lin'), K(35.6, [-22, 62], 8200, -.18, -.16, 'ramp'),
            K(37.2, [-21, 62.2], 8000, -.18, -.16, 'lin')],
 "layers": [zf(["United States of America"], TEAL, 33.87, fill_s=.7, fa=.72),
            {"type": "marker", "t0": 33.9, "lonlat": LL["washington"], "label": "WASHINGTON", "label_dy": -78},
            zf(["Denmark"], CORAL, 35.47, fill_s=.5, fa=.85),
            {"type": "tag", "t0": 35.5, "t1": 36.4, "lonlat": [9.3, 56.2], "text": "10% TARIFF", "color": [214, 52, 70], "size": 40, "angle": -12, "dx": -.24, "dy": -.01},
            zf(TARIFFED, VIOLET, 35.85, fill_s=.6, fa=.5),
            zf(["Greenland"], ICE, 36.45, fill_s=.7, fa=.55),
            {"type": "fflag", "t0": 36.6, "lonlat": [-41, 72.5], "design": "gl", "size": .13},
            big("TARIFFS", 34.6, 35.45, .215, size=150, color=[255, 255, 255], glow=[255, 70, 70]),
            big("JANUARY 2026", 32.16, 34.45, .215, size=112, color=[255, 255, 255], glow=[90, 170, 255]),
            chip("10% TARIFFS ON 8 COUNTRIES", 35.9, 37.15, .29, size=34)]
   + [{"type": "sflag", "design": f, "t0": round(35.9 + .06 * i, 2), "t1": 37.15, "pos": [round(.5 + (i - 3.5) * .108, 3), .215], "size": .088} for i, f in enumerate(["dk", "no", "se", "fi", "uk", "nl", "de", "fr"])]})

# ===================================================================== J 37.2-41.6  days later: a new US strategy asks Europe to lead its own defense
shots.append({"type": "map", "t0": 37.2, "t1": 41.6, "plate": "atlantic", "tilt_shift": 0, "float": FLOAT, "speed_blur": .6,
 "camera": [K(37.2, [-39, 45], 8500, -.24, -.34, None), K(41.6, [-38, 45], 9200, -.28, -.38, 'out')],
 "layers": [zf(["United States of America"], TEAL, 37.2, fill_s=.05, fa=.7), flash(["United States of America"], 38.36),
            zf(EUROPE, BLUE, 39.6, fill_s=.7, fa=.62),
            fly("washington", "brussels", 39.95, "assets/badge_shield.png", dur=1.0, size=.11, arc=.25, stay=True, t1=41.6),
            date("JAN 23, 2026", 37.3, 38.1),
            big("NEW U.S. STRATEGY", 38.13, 41.45, .215, size=88, color=[255, 255, 255], glow=[40, 160, 170]),
            chip("NATIONAL DEFENSE STRATEGY", 38.4, 41.45, .275, size=30),
            badge("scroll", 38.5, 41.45, [.5, .345], size=.12)],
 "fx": [{"type": "ripple", "t0": 40.85, "lonlat": LL["brussels"], "radius_km": 1500, "rings": 3, "dur": 1.6, "color": [200, 230, 255]}]})

# ===================================================================== K 41.6-48.75  the catch: US spy satellites, US nuclear shield, years to replace
shots.append({"type": "map", "t0": 41.6, "t1": 48.75, "plate": "europe", "tilt_shift": 0, "float": FLOAT, "speed_blur": .6,
 "shakes": [{"t": 41.62, "dur": .5, "amp": 14}],
 "camera": [K(41.6, [12, 50.5], 2850, 0, -.12, None), K(42.6, [12, 50.5], 2550, 0, -.12, 'out'), K(48.75, [12.5, 50.6], 2400, 0, -.12, 'lin')],
 "layers": wave(EUROPE, BLUE, 42.75, LL["berlin"], "europe", span=.5, fill_s=.6, fa=.62)
   + [mbadge("shield", 45.6, 46.9, [11.5, 50.0], size=.24),
      mbadge("nuclear", 45.93, 46.9, [11.5, 50.0], size=.1, dx=.1, dy=-.07),
      mbadge("hourglass", 46.94, 48.6, [11.5, 50.0], size=.17, spin=1.1),
      badge("warning", 41.7, 42.65, [.5, .3], size=.26, shake=[[41.7, 42.2]]),
      card("satellite", 44.2, 45.85, [.72, .38], size=.36),
      {"type": "sprite", "file": "assets/badge_satellite.png", "t0": 44.3, "t1": 47.4, "size": .11, "linear": True, "move": [[44.3, [-.1, .13]], [47.4, [1.1, .09]]]},
      {"type": "sprite", "file": "assets/badge_satellite.png", "t0": 44.6, "t1": 47.6, "size": .09, "linear": True, "move": [[44.6, [1.1, .21]], [47.6, [-.1, .25]]]}],
 "fx": [{"type": "beam", "t0": 44.5, "t1": 46.2, "lonlat": LL["berlin"], "color": [120, 200, 255], "height": .24, "width": .03},
        {"type": "beam", "t0": 44.65, "t1": 46.2, "lonlat": LL["paris"], "color": [120, 200, 255], "height": .24, "width": .03},
        {"type": "beam", "t0": 44.8, "t1": 46.2, "lonlat": LL["london"], "color": [120, 200, 255], "height": .24, "width": .03},
        {"type": "zone", "t0": 45.65, "t1": 46.95, "lonlat": [11.5, 50.0], "radius_km": 1500, "color": TEAL, "fill_a": .14}]})

# ===================================================================== L+M 48.75-end  June 2026: US trims NATO forces, Europe fills most of the gap; zoom out
US_JET = dict(kind="vehicle", asset="jet", length_km=330, wake=False)
EU_JET = dict(kind="vehicle", asset="jet", length_km=300, wake=False)
shots.append({"type": "map", "t0": 48.75, "t1": 60.5, "plate": "atlantic", "tilt_shift": 0, "float": FLOAT, "speed_blur": .7,
 "camera": [K(48.75, [-8, 48.5], 6800, -.06, -.2, None), K(54.6, [-10, 48.0], 6400, -.06, -.2, 'lin'), K(56.3, [-38, 45], 9000, -.28, -.38, 'ramp'),
            K(60.5, [-38, 45], 9200, -.28, -.38, 'lin')],
 "layers": [zf(["United States of America"], TEAL, 50.45, fill_s=.7, fa=.72),
            zf(EUROPE, BLUE, 48.75, fill_s=.4, fa=.45), flash(EUROPE, 52.98, .7), zf(EUROPE, BLUE, 53.0, fill_s=.5, fa=.68),
            zf(["Canada"], TEAL, 55.0, fill_s=.8, fa=.45),
            flash(["United States of America", "Canada"] + EUROPE, 56.37, .8),
            big("JUNE 2026", 49.09, 50.95, .215, size=112, color=[255, 255, 255], glow=[90, 170, 255]),
            badge("scissors", 51.15, 52.4, [.2, .3], size=.15),
            card("carrier", 51.6, 52.95, [.72, .40], size=.36),
            badge("check", 53.37, 54.6, [.5, .3], size=.17),
            big("STRONGER?", 56.68, 60.5, .2, size=110, color=GREEN, glow=[20, 120, 50]),
            badge("up", 56.75, 60.5, [.085, .2], size=.11),
            big("WEAKER?", 57.46, 60.5, .29, size=110, color=RED, glow=[150, 20, 20]),
            badge("down", 57.5, 60.5, [.9, .29], size=.11),
            big("WORLD UNFOLDED", 58.2, 60.5, .43, size=88, color=[255, 255, 255], glow=[90, 170, 255]),
            chip("COMMENT: STRONGER OR WEAKER?", 58.45, 60.5, .495, size=32)],
 "actors": [dict(US_JET, id="us1", label="U.S. JETS", label_show=[51.1, 52.6], keys=[{"t": 51.0, "lonlat": [8.0, 49.8]}, {"t": 54.2, "lonlat": [-48.0, 45.0]}], show=[51.0, 54.2]),
            dict(US_JET, id="us2", keys=[{"t": 51.25, "lonlat": [12.5, 45.5]}, {"t": 54.4, "lonlat": [-46.0, 40.0]}], show=[51.25, 54.4]),
            dict(US_JET, id="us3", keys=[{"t": 51.5, "lonlat": [0.5, 52.4]}, {"t": 54.5, "lonlat": [-50.0, 50.0]}], show=[51.5, 54.5]),
            dict(kind="vehicle", asset="carrier", id="cv", length_km=360, keys=[{"t": 51.3, "lonlat": [4.0, 38.6]}, {"t": 52.6, "lonlat": [-5.4, 36.0]}, {"t": 54.6, "lonlat": [-20.0, 36.4]}], show=[51.3, 54.6]),
            dict(EU_JET, id="eu1", label="EUROPE", label_show=[53.3, 54.6], keys=[{"t": 53.1, "lonlat": [-1.5, 47.5]}, {"t": 54.6, "lonlat": [17.0, 52.5]}], show=[53.1, 54.65]),
            dict(EU_JET, id="eu2", keys=[{"t": 53.25, "lonlat": [2.0, 44.0]}, {"t": 54.6, "lonlat": [18.5, 49.0]}], show=[53.25, 54.65]),
            dict(EU_JET, id="eu3", keys=[{"t": 53.4, "lonlat": [-3.0, 53.5]}, {"t": 54.65, "lonlat": [16.0, 56.0]}], show=[53.4, 54.7])]})

GREEN_CARD = card("greenland", 36.45, 38.3, [.62, .58], size=.34, enter='right')
spec = {"format": "9x16", "fps": 30, "tail": 1.3, "fade_in": 0.0, "fade_out": .5, "exposure": 1.05, "vignette": .35, "bloom": {"thr": 210, "amt": .2},
        "voice": "voiceover.wav", "music": {"file": "music.wav", "db": -19, "duck_db": 4},
        "captions": {"words": "words.json", "y": .715, "size": 42, "stroke": 3, "hide": [[8.25, 10.2]]},
        "shots": shots, "overlays": [GREEN_CARD],
        "grade": [{"t0": 10.25, "t1": 19.35, "type": "sepia", "amt": .3}, {"t0": 19.45, "t1": 23.45, "type": "cold", "amt": .35},
                  {"t0": 41.6, "t1": 42.9, "type": "desat", "amt": .8}, {"t0": 54.6, "type": "warm", "amt": .22}],
        "transitions": [{"t": 6.05, "type": "whip", "dir": -1}, {"t": 8.3, "type": "flash"}, {"t": 10.28, "type": "zoom"},
                        {"t": 19.45, "type": "whip", "dir": 1}, {"t": 23.5, "type": "whip", "dir": -1}, {"t": 31.95, "type": "whip", "dir": -1},
                        {"t": 37.2, "type": "zoom"}, {"t": 41.6, "type": "flash"}, {"t": 48.75, "type": "whip", "dir": -1}]}
S = lambda t, n, g=.3: {"t": round(t, 2), "name": n, "gain": g}
spec["sfx"] = ([S(0.0, 'whoosh', .3), S(.08, 'zap_in', .3), S(.2, 'pop', .3), S(.35, 'flag_snap', .25), S(1.42, 'whoosh', .22), S(2.25, 'swish', .3), S(3.18, 'ding', .25),
                S(4.28, 'sparkle', .3), S(4.82, 'pop', .4), S(5.44, 'pop', .3), S(5.98, 'whoosh_big', .35), S(6.22, 'zap_in', .25), S(6.5, 'pop', .3), S(7.5, 'pop', .3),
                S(8.3, 'whoosh_big', .3), S(8.4, 'pop', .3), S(8.95, 'sparkle', .35), S(9.28, 'chime', .3), S(10.3, 'seal', .45), S(11.83, 'zap_in', .25),
                S(12.25, 'sparkle', .25), S(13.1, 'pop', .35), S(13.33, 'ding', .3), S(13.85, 'whoosh', .3), S(14.6, 'swish', .2), S(14.75, 'swish', .2),
                S(14.9, 'swish', .2), S(15.45, 'slice', .3), S(15.7, 'pop', .25), S(16.25, 'pop', .35), S(17.17, 'thud', .35), S(17.6, 'pop', .2),
                S(17.98, 'swish', .2), S(18.0, 'pop', .3), S(19.4, 'whoosh_big', .35), S(19.8, 'boom', .3), S(20.1, 'tick', .25), S(20.89, 'zap_in', .25),
                S(21.3, 'whoosh', .25), S(22.36, 'boom', .22), S(22.98, 'chime', .25), S(23.05, 'pop', .25), S(23.45, 'whoosh', .3), S(24.0, 'flag_snap', .3),
                S(24.5, 'scroll', .35), S(25.05, 'thud', .3), S(26.15, 'ding', .3), S(26.95, 'whoosh', .3), S(27.26, 'sparkle', .3), S(27.45, 'flag_snap', .2)]
               + [S(28.04 + .11 * i, 'tick', .15) for i in range(9)]
               + [S(29.05, 'ding', .3)] + [S(29.45 + .1 * i, 'pop', .18) for i in range(6)]
               + [S(30.06, 'pop', .25), S(30.6, 'pop', .4), S(31.9, 'whoosh_big', .35), S(32.16, 'tick', .3), S(33.9, 'pop', .3), S(34.4, 'whoosh', .3),
                  S(34.6, 'thud', .4), S(35.5, 'paper', .35)]
               + [S(35.9 + .06 * i, 'pop', .18) for i in range(8)]
               + [S(36.45, 'sparkle', .3), S(36.5, 'pop', .3), S(37.15, 'whoosh', .3), S(37.3, 'tick', .3), S(38.15, 'scroll', .3), S(39.6, 'sparkle', .25),
                  S(39.95, 'swish', .3), S(40.85, 'sonar', .3), S(41.6, 'thud', .45), S(41.72, 'pop', .35), S(42.75, 'sparkle', .2), S(44.2, 'pop', .35),
                  S(44.45, 'sonar', .2), S(45.6, 'riser', .25), S(45.95, 'ding', .25)]
               + [S(46.94 + .45 * i, 'clock', .3) for i in range(4)]
               + [S(48.7, 'whoosh_big', .35), S(49.1, 'tick', .3), S(50.45, 'zap_in', .25), S(51.0, 'jet', .3), S(51.15, 'slice', .3), S(51.6, 'pop', .35),
                  S(52.98, 'sparkle', .25), S(53.37, 'ding', .35), S(53.3, 'jet', .22), S(54.65, 'whoosh_big', .35), S(56.37, 'chime', .3), S(56.68, 'pop', .4),
                  S(57.46, 'pop', .4), S(58.2, 'sparkle', .3)])
json.dump(spec, open(os.path.join(HERE, 'scenes.json'), 'w'), indent=1, ensure_ascii=False)
print('scenes.json written,', len(shots), 'shots,', sum(len(s.get('layers', [])) for s in shots), 'layers,', len(spec['sfx']), 'sfx')
