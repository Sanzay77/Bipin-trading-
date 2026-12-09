#!/usr/bin/env python3
"""BRICS vs the US dollar - 9:16 Cartoon Short (~58.8 s), stock voice "Logan" (ElevenLabs), word timings in words.json.
Shots: world map (hook + BRICS) -> Brazil + "others" + half the people -> dollar dominance -> summit hall (photo) ->
payment network (map) -> port (photo) -> China vs India (asia map) -> vault 57% (photo) -> world map ending (70% -> 57%).
Backgrounds: bg/<name>.png (AI, 9:16 2K); falls back to bg/_preview_<name>.png (low-res layout preview)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def bg(n): return f'bg/{n}.png' if os.path.exists(os.path.join(HERE, f'bg/{n}.png')) else f'bg/_preview_{n}.png'

TEAL, ORANGE = [70, 196, 200], [236, 142, 40]            # US = teal, BRICS = orange (whole video)
CN_RED, IN_GREEN, FLASH = [222, 62, 56], [46, 160, 90], [255, 236, 190]
FILL = dict(fill_a=.8, rim=4, rim_gain=.5, sweep=False)
# Crimea: internationally recognised as Ukraine (UN GA 68/262) -> never coloured as Russia; other borders = Natural Earth de facto lines
CRIMEA = [[32.3, 45.35], [33.4, 46.25], [34.7, 46.2], [35.5, 45.55], [36.62, 45.5], [36.62, 44.95], [35.3, 44.5], [33.7, 44.3], [32.3, 45.1]]
def EXC(m): return {"exclude": [CRIMEA]} if m == "Russia" else {}
MEMBERS = ["Russia", "China", "India", "Iran", "United Arab Emirates", "Egypt", "Ethiopia", "Indonesia", "Brazil", "South Africa"]   # Saudi Arabia: status contested -> not coloured
CAP = {"washington": [-77.0, 38.9], "beijing": [116.4, 39.9], "moscow": [37.6, 55.75], "delhi": [77.2, 28.6], "brasilia": [-47.9, -15.8],
       "pretoria": [28.2, -25.7], "cairo": [31.2, 30.0], "addis": [38.7, 9.0], "tehran": [51.4, 35.7], "abudhabi": [54.4, 24.5], "jakarta": [106.8, -6.2],
       "london": [-0.1, 51.5], "lisbon": [-9.1, 38.7], "dakar": [-17.4, 14.7], "saopaulo": [-46.6, -23.5], "bogota": [-74.1, 4.7], "lagos": [3.4, 6.5], "mexico": [-99.1, 19.4]}
COIN = {"cny": "@coin:¥:#d23c3c", "inr": "@coin:₹:#e98a15", "rub": "@coin:₽:#2f5fb3", "brl": "@coin:R$:#1f9d55", "usd": "@coin:$:#3c8d4f", "new": "@coin:?:#d4a017"}

def members(t0=0.0, fill_s=1.3, fa=.8, only=None, t1=None):
    out = []
    for i, m in enumerate(only or MEMBERS):
        d = {"type": "zonefill", "t0": (t0 + i * .06) if isinstance(t0, float) and t0 > 0 else t0, "regions": [m], "color": ORANGE, "fill_s": fill_s, **dict(FILL, fill_a=fa), **EXC(m)}
        if t1: d["t1"] = t1
        out.append(d)
    return out
def flash(region, t0, dur=.6):   # quick bright pulse on a country while its name is spoken
    return {"type": "zonefill", "t0": t0, "t1": t0 + dur, "regions": [region], "color": FLASH, "fill_s": .15, "out_s": .4, **dict(FILL, fill_a=.55, rim_gain=.9), **EXC(region)}
def fly(a, b, t0, coin, dur=1.1, size=.072, arc=.25, count=1, every=.3):
    return {"type": "fly", "from": CAP[a], "to": CAP[b], "t0": t0, "dur": dur, "file": COIN[coin], "size": size, "arc": arc, "count": count, "every": every}
def x_mark(t0, t1, pos, size=300): return {"type": "bigtext", "t0": t0, "t1": t1, "text": "X", "pos": pos, "size": size, "color": [232, 36, 40], "stroke": 6}

shots = []
# ---------------------------------------------------------------- A1 0-12.3  hook: the dollar -> BRICS lights up -> China, India, Russia
shots.append({"type": "map", "t0": 0, "t1": 12.3, "plate": "world", "tilt_shift": 0,
 "camera": [{"t": 0, "lonlat": [-96, 39], "view_km": 6600, "rot": -.03, "pitch": .08}, {"t": 2.7, "lonlat": [-86, 36], "view_km": 7800, "rot": 0, "pitch": .1},
            {"t": 3.4, "lonlat": [-72, 33], "view_km": 8600}, {"t": 5.4, "lonlat": [74, 30], "view_km": 9800}, {"t": 9.0, "lonlat": [80, 32], "view_km": 9400},
            {"t": 10.1, "lonlat": [92, 40], "view_km": 8200}, {"t": 12.3, "lonlat": [88, 37], "view_km": 8600}],
 "layers": [{"type": "zonefill", "t0": 0.05, "regions": ["United States of America"], "color": TEAL, "fill_s": .6, **FILL}]
  + [fly("washington", d, 1.45 + i * .14, "usd", dur=1.1, size=.065) for i, d in enumerate(["london", "lagos", "saopaulo", "mexico", "lisbon"])]
  + members(5.45)
  + [fly("beijing", "tehran", 6.9, "cny"), fly("delhi", "abudhabi", 7.25, "inr"), fly("moscow", "delhi", 7.6, "rub"), fly("beijing", "addis", 7.95, "cny"),
     fly("delhi", "moscow", 8.3, "inr"), fly("tehran", "beijing", 8.6, "cny")]
  + [flash("China", 10.24), {"type": "fflag", "t0": 10.24, "lonlat": [104, 35], "design": "cn", "size": .1},
     flash("India", 10.96), {"type": "fflag", "t0": 10.96, "lonlat": [79, 22], "design": "in", "size": .1},
     flash("Russia", 11.68), {"type": "fflag", "t0": 11.68, "lonlat": [92, 61], "design": "ru", "size": .1},
     # the dollar bill (screen): smiles, then panics at "stopped"
     {"type": "sprite", "file": "@dollar", "t0": 0.15, "t1": 3.45, "pos": [.5, .3], "size": .58, "shake": [[0.96, 1.6]],
      "face": {"look": [[0.15, [0, 0]], [1.0, [0, .6]]], "mouth": [[0.15, "smile"], [0.96, "o"]], "brow": [[0.15, "none"], [0.96, "worried"]], "sweat": [[1.0, 3.5]]}},
     # B R I C S with the five founders' flags
     {"type": "panel", "t0": 5.45, "t1": 9.2, "box": [.05, .12, .95, .34], "alpha": .5}]
  + [{"type": "bigtext", "t0": 5.52 + i * .08, "t1": 9.2, "text": L, "pos": [.17 + i * .165, .19], "size": 150, "color": [255, 255, 255], "glow": ORANGE} for i, L in enumerate("BRICS")]
  + [{"type": "sflag", "t0": 5.62 + i * .08, "t1": 9.2, "design": f, "pos": [.17 + i * .165, .285], "size": .115} for i, f in enumerate(["br", "ru", "in", "cn", "za"])]})

# ---------------------------------------------------------------- A2 12.3-16.25  Brazil, "and others", nearly half the world's people
shots.append({"type": "map", "t0": 12.3, "t1": 16.25, "plate": "world", "tilt_shift": 0,
 "camera": [{"t": 12.3, "lonlat": [-55, -12], "view_km": 6200, "pitch": .08}, {"t": 12.9, "lonlat": [-50, -11], "view_km": 6800}, {"t": 13.4, "lonlat": [28, 4], "view_km": 9600},
            {"t": 16.25, "lonlat": [31, 6], "view_km": 9900}],
 "layers": [{"type": "zonefill", "t0": 0, "regions": ["United States of America"], "color": TEAL, "fill_s": .6, **FILL}] + members(0)
  + [flash("Brazil", 12.48), {"type": "fflag", "t0": 12.48, "t1": 13.9, "lonlat": [-52, -10], "design": "br", "size": .1}]
  + [flash(m, 13.3 + i * .06, .9) for i, m in enumerate(["South Africa", "Ethiopia", "Egypt", "United Arab Emirates", "Iran", "Indonesia"])]
  + [{"type": "bigtext", "t0": 13.2, "t1": 13.95, "text": "+6 MORE", "pos": [.5, .22], "size": 110, "color": [255, 255, 255], "glow": ORANGE},
     {"type": "panel", "t0": 13.85, "t1": 16.25, "box": [.08, .17, .92, .5], "alpha": .58},
     {"type": "pictos", "t0": 13.9, "t1": 16.0, "count": 10, "cols": 5, "h": 150, "pos": [.543, .345], "color": [235, 238, 242], "label": "~49% OF ALL PEOPLE", "size": 54},
     {"type": "pictos", "t0": 14.6, "t1": 16.0, "count": 5, "cols": 5, "h": 150, "pos": [.543, .345], "color": ORANGE}]})

# ---------------------------------------------------------------- B 16.25-20.3  for decades the dollar dominated
shots.append({"type": "map", "t0": 16.25, "t1": 20.3, "plate": "world", "tilt_shift": 0,
 "camera": [{"t": 16.25, "lonlat": [-68, 29], "view_km": 9200, "pitch": .1}, {"t": 20.3, "lonlat": [-62, 26], "view_km": 9700, "pitch": .1}],
 "layers": [{"type": "zonefill", "t0": 0, "regions": ["United States of America"], "color": TEAL, "fill_s": .6, **FILL}] + members(0, fa=.45)
  + [fly("washington", d, 18.45 + i * .12, "usd", dur=1.0, size=.06, count=2, every=.4) for i, d in enumerate(["lisbon", "dakar", "saopaulo", "bogota", "london", "lagos"])]
  + [{"type": "sprite", "file": "@dollar", "t0": 16.4, "t1": 20.3, "pos": [.5, .22], "size": .5, "bob": .01,
      "face": {"look": [[16.4, [0, 0]]], "mouth": [[16.4, "smile"], [18.44, "grin"]], "brow": [[16.4, "none"], [18.44, "up"]]}},
     {"type": "bigtext", "t0": 16.55, "t1": 18.4, "text": "SINCE 1944", "pos": [.5, .345], "size": 72, "color": [255, 255, 255], "glow": [60, 160, 90]}]})

# ---------------------------------------------------------------- C 20.3-29.35  summit hall: own currencies; no new currency needed
DELS = [("cn_delegate", .15, "cny"), ("in_delegate", .385, "inr"), ("ru_delegate", .615, "rub"), ("br_delegate", .85, "brl")]
def dscript(i):
    o = .07 * i
    return [{"t": 20.3, "state": "idle"}, {"t": 20.5 + o, "state": ["talk", "smile", "idle", "talk"][i]}, {"t": 22.85 + .2 * i, "state": "cheer"},
            {"t": 24.1 + o, "state": ["grin", "smile", "grin", "smile"][i]}, {"t": 24.8 + o, "state": ["point", "think", "think", "point"][i]},
            {"t": 26.35 + o, "state": ["talk", "smile", "talk", "think"][i]}, {"t": 28.5 + o, "state": "grin"}]
shots.append({"type": "photo", "t0": 20.3, "t1": 29.35, "image": bg("summit"), "camera": {"push": [1.0, 1.08]}, "caption_y": .53,
 "characters": [{"id": c, "at": [x, .885], "h": .19, "flip": x > .5, "script": dscript(i)} for i, (c, x, _) in enumerate(DELS)],
 "layers": [{"type": "sprite", "file": COIN[k], "t0": 22.85 + .2 * i, "t1": 26.3, "pos": [x, .645], "size": .1, "bob": .008} for i, (_, x, k) in enumerate(DELS)]
  + [{"type": "sprite", "file": "@dollar", "t0": 24.05, "t1": 29.35, "pos": [.5, .24], "size": .44, "move": [[24.05, [.5, -.12]], [24.45, [.5, .24]]], "shake": [[28.5, 29.25]],
      "face": {"look": [[24.05, [0, .7]], [28.5, [0, .2]]], "mouth": [[24.05, "frown"], [28.48, "o"]], "brow": [[24.05, "worried"]], "sweat": [[24.3, 29.4]]}},
     {"type": "sprite", "file": COIN["new"], "t0": 27.3, "t1": 29.35, "pos": [.5, .42], "size": .2},
     x_mark(27.95, 29.35, [.5, .42], 280)]})

# ---------------------------------------------------------------- D 29.35-31.55  their own payment systems (network between capitals)
NET = [("beijing", "moscow"), ("beijing", "delhi"), ("delhi", "moscow"), ("moscow", "tehran"), ("tehran", "abudhabi"), ("abudhabi", "delhi"),
       ("delhi", "jakarta"), ("beijing", "jakarta"), ("cairo", "addis"), ("cairo", "abudhabi"), ("addis", "abudhabi"), ("cairo", "moscow")]
NODES = ["beijing", "moscow", "delhi", "tehran", "abudhabi", "cairo", "addis", "jakarta"]
shots.append({"type": "map", "t0": 29.35, "t1": 31.55, "plate": "world", "tilt_shift": 0,
 "camera": [{"t": 29.35, "lonlat": [76, 28], "view_km": 10000, "pitch": .1}, {"t": 31.55, "lonlat": [76, 28], "view_km": 9000, "pitch": .1}],
 "layers": members(0, fa=.7)
  + [{"type": "marker", "t0": 29.6 + .05 * i, "lonlat": CAP[n], "color": [255, 214, 110]} for i, n in enumerate(NODES)]
  + [{"type": "route", "t0": 30.45 + .06 * i, "t1": 30.95 + .06 * i, "points": [CAP[a], CAP[b]], "color": [255, 214, 110], "width": 5, "dash": 0, "curve": .12} for i, (a, b) in enumerate(NET)]
  + [{"type": "bigtext", "t0": 30.5, "t1": 31.55, "text": "OWN PAYMENT SYSTEMS", "pos": [.5, .2], "size": 64, "color": [255, 255, 255], "glow": [255, 190, 80]}]})

# ---------------------------------------------------------------- E 31.55-34.35  port: settle trade in local currencies
shots.append({"type": "photo", "t0": 31.55, "t1": 34.35, "image": bg("port"), "camera": {"push": [1.02, 1.08]}, "caption_y": .6,
 "characters": [{"id": "trader", "at": [.3, .88], "h": .22, "script": [{"t": 31.55, "state": "idle"}, {"t": 32.25, "state": "cheer"}, {"t": 33.3, "state": "grin"}]},
                {"id": "in_delegate", "at": [.72, .88], "h": .2, "flip": True, "script": [{"t": 31.55, "state": "talk"}, {"t": 33.12, "state": "cheer"}]}],
 "layers": [{"type": "sprite", "file": COIN[k], "t0": 31.65 + .3 * i, "t1": 31.65 + .3 * i + 1.6, "pos": [-.12, .43], "size": .11, "linear": True,
             "move": [[31.65 + .3 * i, [-.12, .44 - .015 * (i % 2)]], [31.65 + .3 * i + 1.6, [1.12, .4 - .015 * (i % 2)]]]} for i, k in enumerate(["cny", "inr", "rub", "brl", "cny", "inr", "rub"])]})

# ---------------------------------------------------------------- F 34.35-41.32  China vs India across the Himalaya; common currency X
shots.append({"type": "map", "t0": 34.35, "t1": 41.32, "plate": "asia", "tilt_shift": 0,
 "camera": [{"t": 34.35, "lonlat": [92, 27], "view_km": 3500, "rot": .02, "pitch": .1}, {"t": 41.32, "lonlat": [91, 26], "view_km": 3150, "rot": 0, "pitch": .1}],
 "shakes": [{"t": 34.96, "dur": .5, "amp": 12}],
 "layers": [{"type": "zonefill", "t0": 0, "t1": 36.2, "regions": ["China"], "color": ORANGE, "fill_s": .5, "out_s": .3, **FILL},
            {"type": "zonefill", "t0": 0, "t1": 36.75, "regions": ["India"], "color": ORANGE, "fill_s": .5, "out_s": .3, **FILL},
            {"type": "zonefill", "t0": 35.92, "regions": ["China"], "color": CN_RED, "fill_s": .6, **FILL},
            {"type": "zonefill", "t0": 36.48, "regions": ["India"], "color": IN_GREEN, "fill_s": .6, **FILL},
            {"type": "face", "t0": 35.95, "region": "China", "fit": .42, "max_size": .25, "look": [[35.95, [0, 0]], [36.6, [-.8, .55]]],
             "mouth": [[35.95, "flat"], [37.3, "frown"]], "brow": [[35.95, "none"], [36.6, "angry"]]},
            {"type": "face", "t0": 36.5, "region": "India", "fit": .42, "max_size": .3, "look": [[36.5, [0, 0]], [36.9, [.8, -.55]]],
             "mouth": [[36.5, "flat"], [37.3, "frown"]], "brow": [[36.5, "none"], [36.9, "angry"]]},
            {"type": "bigtext", "t0": 34.96, "t1": 35.9, "text": "!", "pos": [.5, .3], "size": 240, "color": [232, 36, 40], "stroke": 6},
            {"type": "bigtext", "t0": 37.3, "t1": 38.6, "text": "VS", "pos": [.43, .43], "size": 130, "color": [255, 255, 255], "glow": [232, 60, 50]},
            {"type": "sprite", "file": COIN["new"], "t0": 38.65, "t1": 41.32, "pos": [.44, .44], "size": .17, "shake": [[39.8, 41.2]]},
            x_mark(40.45, 41.32, [.44, .44], 240)]})

# ---------------------------------------------------------------- G 41.32-46.4  vault: the dollar still holds ~57% of reserves
shots.append({"type": "photo", "t0": 41.32, "t1": 46.4, "image": bg("vault"), "camera": {"push": [1.0, 1.06]}, "caption_y": .52,
 "characters": [{"id": "us_official", "at": [.28, .88], "h": .22, "script": [{"t": 41.32, "state": "idle"}, {"t": 42.0, "state": "smile"}, {"t": 42.9, "state": "grin"},
                                                                             {"t": 44.3, "state": "point"}, {"t": 45.4, "state": "smile"}]}],
 "layers": [{"type": "sprite", "file": "@dollar", "t0": 41.5, "t1": 46.4, "pos": [.7, .7], "size": .4, "bob": .012,
             "face": {"look": [[41.5, [-.6, 0]], [42.9, [0, -.3]]], "mouth": [[41.5, "smile"], [42.9, "grin"]], "brow": [[41.5, "none"], [42.9, "up"]]}},
            {"type": "panel", "t0": 42.8, "t1": 46.4, "box": [.12, .12, .88, .32], "alpha": .5},
            {"type": "ticker", "t0": 42.88, "t1": 46.4, "from": 0, "to": 57, "suffix": "%", "count_s": .9, "pos": [.5, .2], "size": 130, "color": [90, 255, 110]},
            {"type": "bigtext", "t0": 44.3, "t1": 46.4, "text": "OF GLOBAL FX RESERVES", "pos": [.5, .285], "size": 44, "color": [255, 255, 255]}]})

# ---------------------------------------------------------------- H 46.4-end  can BRICS challenge? not overnight; slowly 70% -> 57%
H_COINS = [("cny", .2), ("inr", .4), ("rub", .6), ("brl", .8)]
shots.append({"type": "map", "t0": 46.4, "t1": 58.84, "plate": "world", "tilt_shift": 0, "sat": .75,
 "camera": [{"t": 46.4, "lonlat": [-38, 20], "view_km": 10000, "pitch": .1}, {"t": 52.0, "lonlat": [-33, 17], "view_km": 9500}, {"t": 58.84, "lonlat": [-30, 15], "view_km": 9100}],
 "layers": [{"type": "zonefill", "t0": 0, "regions": ["United States of America"], "color": TEAL, "fill_s": .6, **FILL}] + members(0)
  + [{"type": "sprite", "file": "@dollar", "t0": 46.5, "t1": 57.45, "pos": [.5, .27], "size": .5, "bob": .01, "shake": [[48.1, 48.7]],
      "scale_keys": [[54.4, 1.0], [57.3, .74]],
      "face": {"look": [[46.5, [0, .3]], [48.1, [0, .8]], [53.0, [0, 0]]], "mouth": [[46.5, "smile"], [48.1, "o"], [49.5, "wavy"], [53.1, "flat"], [54.5, "frown"]],
               "brow": [[46.5, "up"], [48.1, "worried"]], "sweat": [[48.3, 50.6], [54.5, 57.4]]}}]
  + [{"type": "sprite", "file": COIN[k], "t0": 47.2 + .08 * i, "t1": 50.7, "pos": [x, .6], "size": .14, "bob": .02} for i, (k, x) in enumerate(H_COINS)]
  + [{"type": "bigtext", "t0": 48.1, "t1": 50.6, "text": "VS", "pos": [.5, .45], "size": 120, "color": [255, 255, 255], "glow": ORANGE},
     {"type": "sprite", "file": COIN["new"], "t0": 52.0, "t1": 53.85, "pos": [1.2, .45], "size": .16, "move": [[52.0, [1.2, .45]], [52.45, [.72, .45]]], "shake": [[53.0, 53.8]]},
     {"type": "bigtext", "t0": 53.0, "t1": 53.85, "text": "OVERNIGHT", "pos": [.5, .58], "size": 96, "color": [255, 255, 255], "glow": [232, 60, 50], "strike": 53.4},
     # dollar share of world FX reserves (IMF COFER): ~70% (2000) -> ~57% (2026); only the two real end points are labelled
     {"type": "panel", "t0": 54.3, "t1": 57.45, "box": [.08, .42, .92, .64], "alpha": .58},
     {"type": "bigtext", "t0": 54.35, "t1": 57.45, "text": "2000", "pos": [.28, .468], "size": 48, "color": [215, 222, 230]},
     {"type": "bigtext", "t0": 54.35, "t1": 57.45, "text": "70%", "pos": [.28, .56], "size": 104, "color": [235, 238, 242]},
     {"type": "bigtext", "t0": 54.5, "t1": 57.45, "text": "→", "pos": [.5, .555], "size": 90, "color": [255, 226, 60]},
     {"type": "bigtext", "t0": 54.6, "t1": 57.45, "text": "2026", "pos": [.72, .468], "size": 48, "color": [215, 222, 230]},
     {"type": "ticker", "t0": 54.6, "t1": 57.45, "from": 70, "to": 57, "suffix": "%", "count_s": 2.6, "pos": [.72, .56], "size": 104, "color": [90, 255, 110]},
     {"type": "bigtext", "t0": 57.45, "t1": 58.84, "text": "?", "pos": [.5, .4], "size": 320, "color": [255, 226, 60], "stroke": 6}]})

spec = {"format": "9x16", "fps": 30, "tail": 0.6, "exposure": 1.05, "voice": "voiceover.wav",
        "captions": {"words": "words.json", "y": 0.715, "size": 42, "stroke": 3}, "shots": shots,
        "transitions": [{"t": 12.3, "type": "whip", "dir": -1}, {"t": 16.25, "type": "whip", "dir": -1}, {"t": 20.3, "type": "whip", "dir": 1},
                        {"t": 29.35, "type": "zoom"}, {"t": 31.55, "type": "whip", "dir": 1}, {"t": 34.35, "type": "zoom"}, {"t": 41.32, "type": "whip", "dir": 1},
                        {"t": 46.4, "type": "whip", "dir": -1}],
        "sfx": [{"t": 0.15, "name": "pop", "gain": .4}, {"t": 0.96, "name": "thud", "gain": .3}, {"t": 1.45, "name": "swish", "gain": .3},
                {"t": 3.45, "name": "whoosh_big", "gain": .25}, {"t": 5.5, "name": "chime", "gain": .3}]
               + [{"t": 5.52 + i * .08, "name": "pop", "gain": .25} for i in range(5)]
               + [{"t": t, "name": "tick", "gain": .25} for t in (6.9, 7.25, 7.6, 7.95, 8.3, 8.6)]
               + [{"t": t, "name": "flag", "gain": .35} for t in (10.24, 10.96, 11.68, 12.48)]
               + [{"t": 13.15, "name": "pop", "gain": .35}, {"t": 14.6, "name": "ding", "gain": .35}, {"t": 16.4, "name": "pop", "gain": .35}, {"t": 18.45, "name": "swish", "gain": .3}]
               + [{"t": 22.85 + .2 * i, "name": "pop", "gain": .3} for i in range(4)]
               + [{"t": 24.1, "name": "thud", "gain": .3}, {"t": 27.3, "name": "pop", "gain": .35}, {"t": 27.95, "name": "thud", "gain": .35},
                  {"t": 30.45, "name": "chime", "gain": .3}, {"t": 31.65, "name": "swish", "gain": .25}, {"t": 34.96, "name": "thud", "gain": .35},
                  {"t": 35.95, "name": "pop", "gain": .3}, {"t": 36.5, "name": "pop", "gain": .3}, {"t": 37.3, "name": "thud", "gain": .3},
                  {"t": 38.65, "name": "pop", "gain": .3}, {"t": 40.45, "name": "thud", "gain": .35}]
               + [{"t": round(42.9 + .1 * i, 2), "name": "tick", "gain": .15} for i in range(9)]
               + [{"t": 43.85, "name": "ding", "gain": .35}, {"t": 46.5, "name": "pop", "gain": .35}, {"t": 48.1, "name": "thud", "gain": .3},
                  {"t": 52.0, "name": "swish", "gain": .3}, {"t": 53.4, "name": "paper", "gain": .3}]
               + [{"t": round(54.4 + .32 * i, 2), "name": "tick", "gain": .12} for i in range(9)]
               + [{"t": 57.45, "name": "pop", "gain": .4}]
               + [{"t": tr - .05, "name": "whoosh", "gain": .3} for tr in (12.3, 16.25, 20.3, 29.35, 31.55, 34.35, 41.32, 46.4)]}
json.dump(spec, open(os.path.join(HERE, 'scenes.json'), 'w'), indent=1, ensure_ascii=False); print('scenes.json written,', len(shots), 'shots')
