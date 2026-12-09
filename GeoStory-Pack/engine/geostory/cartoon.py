"""cartoon.py - "cartoon Shorts" look (v3): word captions, photo-background shots with flat chibi characters,
cartoon map stickers (googly-eye faces on countries, price tags, crosshair, flat flags), big year stamps and money tickers.
Registered into scene.py at import time (see register())."""
import os, math, re, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from . import core as C
from . import mapfx as MX
from .core import seg, sm, e_back, e_out, e_io, clamp, lerp, blit, load_sprite, shadow, font, EASE

def _K(): return C.W / 1080.0 if C.W < C.H else C.W / 1920.0

# ------------------------------------------------------------------ extra flag designs (flat colours; RGB)
_BASE_FLAG = MX.flag_canvas
def flag_canvas(design, w=300, h=190):
    k = ('x', design, w, h)
    if k in MX._FL: return MX._FL[k]
    c = np.zeros((h, w, 3), np.uint8); LA = cv2.LINE_AA; WH = (255, 255, 255)
    def hs(*cols, ratio=None):   # horizontal stripes
        r = ratio or [1] * len(cols); tot = sum(r); y = 0
        for col, rr in zip(cols, r): y2 = y + int(round(h * rr / tot)); c[y:y2] = col; y = y2
        c[y:] = cols[-1]
    def vs(*cols):
        n = len(cols)
        for i, col in enumerate(cols): c[:, i * w // n:(i + 1) * w // n] = col
    if design == 'es':
        hs((170, 21, 27), (241, 191, 0), (170, 21, 27), ratio=[1, 2, 1]); cv2.rectangle(c, (int(w * .22), int(h * .36)), (int(w * .34), int(h * .64)), (170, 21, 27), -1, LA); cv2.rectangle(c, (int(w * .24), int(h * .4)), (int(w * .32), int(h * .6)), (241, 191, 0), -1, LA)
    elif design == 'us':
        for i in range(13): c[i * h // 13:(i + 1) * h // 13] = (178, 34, 52) if i % 2 == 0 else WH
        cw, ch = int(w * .4), 7 * h // 13; c[:ch, :cw] = (60, 59, 110)
        for r_ in range(5):
            for q in range(6): cv2.circle(c, (int(cw * (q + .5 + (r_ % 2) * .25) / 6.3), int(ch * (r_ + .6) / 5.4)), max(2, h // 60), WH, -1, LA)
    elif design == 'mx': vs((0, 104, 71), WH, (206, 17, 38)); cv2.circle(c, (w // 2, h // 2), h // 7, (140, 100, 50), -1, LA)
    elif design == 'fr': vs((0, 35, 149), WH, (237, 41, 57))
    elif design == 'it': vs((0, 146, 70), WH, (206, 43, 55))
    elif design == 'ie': vs((22, 155, 98), WH, (255, 136, 62))
    elif design == 'de': hs((0, 0, 0), (221, 0, 0), (255, 206, 0))
    elif design == 'nl': hs((174, 28, 40), WH, (33, 70, 139))
    elif design == 'ru': hs(WH, (0, 57, 166), (213, 43, 30))
    elif design == 'id': hs((206, 17, 38), WH)
    elif design == 'pl': hs(WH, (220, 20, 60))
    elif design == 'ua': hs((0, 87, 183), (255, 215, 0))
    elif design == 'jp': c[:] = WH; cv2.circle(c, (w // 2, h // 2), int(h * .3), (188, 0, 45), -1, LA)
    elif design == 'cn':
        c[:] = (238, 28, 37)
        for (fx, fy, rr) in ((.17, .27, .14), (.33, .12, .05), (.4, .22, .05), (.4, .37, .05), (.33, .47, .05)):
            pts = [(int(w * fx + math.cos(-math.pi / 2 + i * 4 * math.pi / 5) * h * rr), int(h * fy + math.sin(-math.pi / 2 + i * 4 * math.pi / 5) * h * rr)) for i in range(5)]; cv2.fillPoly(c, [np.array(pts, np.int32)], (255, 222, 0), LA)
    elif design == 'in':
        hs((255, 153, 51), WH, (19, 136, 8)); cv2.circle(c, (w // 2, h // 2), int(h * .13), (0, 0, 128), max(2, h // 60), LA)
    elif design == 'pk':
        c[:] = (1, 65, 28); c[:, :w // 4] = WH; cv2.circle(c, (int(w * .62), h // 2), int(h * .28), WH, -1, LA); cv2.circle(c, (int(w * .67), int(h * .44)), int(h * .25), (1, 65, 28), -1, LA)
    elif design == 'pt': c[:] = (255, 0, 0); c[:, :int(w * .4)] = (0, 102, 0); cv2.circle(c, (int(w * .4), h // 2), int(h * .2), (255, 255, 0), max(2, h // 40), LA)
    elif design == 'tr': c[:] = (227, 10, 23); cv2.circle(c, (int(w * .38), h // 2), int(h * .25), WH, -1, LA); cv2.circle(c, (int(w * .43), h // 2), int(h * .2), (227, 10, 23), -1, LA)
    elif isinstance(design, str) and design[:3] in ('h3:', 'v3:', 'h2:', 'v2:'):   # custom stripes: "h3:#aa0000,#ffffff,#0000aa"
        cols = [tuple(int(x.strip('#')[i:i + 2], 16) for i in (0, 2, 4)) for x in design[3:].split(',')]
        (hs if design[0] == 'h' else vs)(*cols)
    else: return _BASE_FLAG(design, w, h)
    c = cv2.copyMakeBorder(c, 3, 3, 3, 3, cv2.BORDER_CONSTANT, value=(30, 30, 30)); MX._FL[k] = c.astype(np.float32); return MX._FL[k]
MX.flag_canvas = flag_canvas

# ------------------------------------------------------------------ helpers
def _anchor(cam, mp, d, t=None):
    """screen point + natural size (px) of a map anchor: lonlat, or region = centroid/size of the region's VISIBLE part on screen."""
    if 'region' in d:
        rings = [r for poly in mp.region_rings(d['region']) for r in poly]
        if not rings: return None, 0
        q = 8; w_, h_ = C.W // q, C.H // q; m = np.zeros((h_, w_), np.uint8)
        for r in rings:
            sp = cam.projp(r) / q
            if len(sp) >= 3: cv2.fillPoly(m, [np.round(sp * 4).astype(np.int32)], 1, cv2.LINE_8, shift=2)
        ys, xs = np.nonzero(m)
        if len(xs) < 4: return None, 0
        m2 = cv2.erode(m, np.ones((5, 5), np.uint8)); ys2, xs2 = np.nonzero(m2)
        if len(xs2) > 20: ys, xs = ys2, xs2          # prefer the solid interior (keeps the face off thin edges)
        c = (float(xs.mean() * q + q / 2), float(ys.mean() * q + q / 2)); return c, float(math.sqrt(len(xs)) * q)
    p = cam.proj(*mp.px(d['lonlat'])); return p, 0
def _size(d, nat, default):
    if 'size' in d: return d['size'] * C.W
    if nat: return min(nat * d.get('fit', .5), d.get('max_size', .42) * C.W)
    return default * C.W
def _keyed(keys, t, default):
    v = default
    for k in sorted(keys or [], key=lambda k: k[0]):
        if t >= k[0]: v = k[1]
    return v
def _keyed_vec(keys, t, default=(0.0, 0.0)):
    if not keys: return default
    ks = sorted(keys, key=lambda k: k[0])
    if t <= ks[0][0]: return tuple(ks[0][1])
    for a, b in zip(ks[:-1], ks[1:]):
        if a[0] <= t <= b[0]: u = e_io(seg(t, a[0], b[0]) * 4 if b[0] - a[0] > .5 else seg(t, a[0], b[0])); return tuple(a[1][i] + (b[1][i] - a[1][i]) * clamp(u) for i in range(2))
    return tuple(ks[-1][1])
def _life(d, t, pop=.35):
    t0, t1 = d['t0'], d.get('t1', 1e9); p = e_back(seg(t, t0, t0 + pop)); out = 1 - sm(t1 - .25, t1, t); return p, out

# ------------------------------------------------------------------ map layer: googly-eye face on a country
def L_face(img, cam, mp, d, t, ctx):
    """{type:face, t0,t1, region:NAME | lonlat, size (frac of W) | fit (frac of region box), look:[[t,[dx,dy]],..], mouth:[[t,'smile|frown|o|flat|grin|wavy|none']], brow:[[t,'angry|worried|up|none']], dy}"""
    p, out = _life(d, t)
    if p <= .01 or out <= .01: return
    c, nat = _anchor(cam, mp, d)
    if c is None: return
    S = _size(d, nat, .16) * clamp(p, 0, 1.2); x, y = c[0] + d.get('dx', 0) * C.W, c[1] + d.get('dy', 0) * C.H
    r = S * .2; gap = S * .24; ol = max(2, int(r * .12)); lx, ly = _keyed_vec(d.get('look'), t)
    lx += math.sin(t * 1.3 + 1) * .12; ly += math.sin(t * .9) * .08
    blink = 1.0; ph = (t - d['t0'] + d.get('blink_ph', 0)) % 3.4
    if ph < .14: blink = abs(ph - .07) / .07 * .9 + .1
    a = out
    lay = img.copy()
    for sx in (-1, 1):
        ex, ey = x + sx * gap, y - S * .05
        cv2.ellipse(lay, (int(ex), int(ey)), (int(r), max(1, int(r * 1.12 * blink))), 0, 0, 360, (252, 252, 250), -1, cv2.LINE_AA)
        cv2.ellipse(lay, (int(ex), int(ey)), (int(r), max(1, int(r * 1.12 * blink))), 0, 0, 360, (20, 16, 14), ol, cv2.LINE_AA)
        if blink > .5:
            pr = r * .46; px_ = ex + lx * (r - pr) * .85; py_ = ey + ly * (r * 1.1 - pr) * .85
            cv2.circle(lay, (int(px_), int(py_)), int(pr), (18, 14, 12), -1, cv2.LINE_AA); cv2.circle(lay, (int(px_ - pr * .35), int(py_ - pr * .35)), max(1, int(pr * .28)), (255, 255, 255), -1, cv2.LINE_AA)
        br = _keyed(d.get('brow'), t, 'none')
        if br != 'none':
            by = ey - r * 1.45; di, do = {'angry': (.45, -.3), 'worried': (-.45, .3), 'up': (-.35, -.35)}.get(br, (0, 0))
            cv2.line(lay, (int(ex - sx * r * .8), int(by + di * r)), (int(ex + sx * r * .8), int(by + do * r)), (20, 16, 14), max(2, int(r * .2)), cv2.LINE_AA)
    mo = _keyed(d.get('mouth'), t, 'flat'); my = y + S * .32; mw = S * .18; th = max(2, int(r * .16))
    if mo == 'smile': cv2.ellipse(lay, (int(x), int(my - mw * .5)), (int(mw), int(mw * .6)), 0, 20, 160, (20, 16, 14), th, cv2.LINE_AA)
    elif mo == 'frown': cv2.ellipse(lay, (int(x), int(my + mw * .4)), (int(mw * .8), int(mw * .45)), 0, 200, 340, (20, 16, 14), th, cv2.LINE_AA)
    elif mo == 'flat': cv2.line(lay, (int(x - mw * .55), int(my)), (int(x + mw * .55), int(my)), (20, 16, 14), th, cv2.LINE_AA)
    elif mo == 'o': cv2.ellipse(lay, (int(x), int(my)), (int(mw * .38), int(mw * .5)), 0, 0, 360, (60, 20, 24), -1, cv2.LINE_AA); cv2.ellipse(lay, (int(x), int(my)), (int(mw * .38), int(mw * .5)), 0, 0, 360, (20, 16, 14), th, cv2.LINE_AA)
    elif mo == 'grin':
        cv2.ellipse(lay, (int(x), int(my - mw * .2)), (int(mw), int(mw * .7)), 0, 0, 180, (60, 20, 24), -1, cv2.LINE_AA); cv2.ellipse(lay, (int(x), int(my - mw * .2)), (int(mw), int(mw * .7)), 0, 0, 180, (20, 16, 14), th, cv2.LINE_AA)
    elif mo == 'wavy':
        pts = np.array([[x - mw * .7 + i * mw * 1.4 / 12, my + math.sin(i * 1.6) * mw * .12] for i in range(13)], np.int32); cv2.polylines(lay, [pts], False, (20, 16, 14), th, cv2.LINE_AA)
    img[:] = img * (1 - a) + lay * a

# ------------------------------------------------------------------ map layer: price tag hanging from a point
_TAGS = {}
def _tag_spr(text, color, size):
    k = (text, tuple(color), size)
    if k in _TAGS: return _TAGS[k]
    f = font('ExtraBold', size); bb = f.getbbox(text); tw, th = bb[2] - bb[0], bb[3] - bb[1]; w_ = tw + int(size * 1.5); h_ = th + int(size * .9); pad = 12
    im = Image.new('RGBA', (w_ + pad * 2, h_ + pad * 2), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); notch = h_ * .5
    poly = [(pad + notch, pad), (pad + w_, pad), (pad + w_, pad + h_), (pad + notch, pad + h_), (pad, pad + h_ / 2)]
    dr.polygon([(px + 3, py + 5) for px, py in poly], fill=(0, 0, 0, 90)); dr.polygon(poly, fill=tuple(color) + (255,))
    dr.ellipse((pad + notch * .55 - size * .12, pad + h_ / 2 - size * .12, pad + notch * .55 + size * .12, pad + h_ / 2 + size * .12), fill=(250, 246, 240, 255))
    dr.text((pad + notch * .9 + (w_ - notch * .9 - tw) / 2 - bb[0], pad + (h_ - th) / 2 - bb[1]), text, font=f, fill=(255, 255, 255, 255))
    a = np.array(im).astype(np.float32); a[..., 3] /= 255.; a[..., :3] *= a[..., 3:4]; _TAGS[k] = (a, pad + notch * .55, pad + h_ / 2); return _TAGS[k]
def L_tag(img, cam, mp, d, t, ctx):
    """{type:tag, t0,t1, lonlat|region, text:'$15M', color:[r,g,b], size:px@1080, dx,dy (frac), angle (deg, resting hang angle)}"""
    p, out = _life(d, t, .45)
    if p <= .01 or out <= .01: return
    c, _ = _anchor(cam, mp, d)
    if c is None: return
    spr, hx, hy = _tag_spr(d['text'], d.get('color', [214, 64, 92]), int(d.get('size', 44) * _K()))
    x, y = c[0] + d.get('dx', 0) * C.W, c[1] + d.get('dy', 0) * C.H; drop = (1 - clamp(e_out(seg(t, d['t0'], d['t0'] + .35)))) * .12 * C.H
    swing = math.radians(d.get('angle', -25)) + math.sin((t - d['t0']) * 6.0) * .5 * math.exp(-(t - d['t0']) * 2.2) + math.sin(t * 1.7) * .03
    sc = clamp(p, 0, 1.15)
    blit(img, spr, x, y - drop, sc, sc, swing, out, hx / spr.shape[1], hy / spr.shape[0])
    cv2.circle(img, (int(x), int(y - drop)), max(2, int(4 * _K())), (40, 40, 40), -1, cv2.LINE_AA)

# ------------------------------------------------------------------ map layer: red crosshair
def L_target(img, cam, mp, d, t, ctx):
    p, out = _life(d, t, .4)
    if p <= .01 or out <= .01: return
    c, nat = _anchor(cam, mp, d)
    if c is None: return
    R = _size(d, 0, .07) * (1 + 1.4 * (1 - clamp(e_out(seg(t, d['t0'], d['t0'] + .45))))) * (1 + .04 * math.sin(t * 6)); col = tuple(d.get('color', [222, 40, 44])); th = max(2, int(5 * _K()))
    lay = img.copy(); x, y = c[0] + d.get('dx', 0) * C.W, c[1] + d.get('dy', 0) * C.H; rot = (1 - clamp(e_out(seg(t, d['t0'], d['t0'] + .5)))) * 1.2
    cv2.circle(lay, (int(x), int(y)), int(R), col, th, cv2.LINE_AA); cv2.circle(lay, (int(x), int(y)), int(R * .45), col, th, cv2.LINE_AA)
    for i in range(4):
        a_ = rot + i * math.pi / 2; cv2.line(lay, (int(x + math.cos(a_) * R * .2), int(y + math.sin(a_) * R * .2)), (int(x + math.cos(a_) * R * 1.3), int(y + math.sin(a_) * R * 1.3)), col, th, cv2.LINE_AA)
    a = out * clamp(p); img[:] = img * (1 - a) + lay * a

# ------------------------------------------------------------------ map layer: flat flag sticker (pops in)
def L_fflag(img, cam, mp, d, t, ctx):
    """{type:fflag, t0,t1, lonlat|region, design:'es', size: frac of W (flag width, default .075)}"""
    p, out = _life(d, t, .3)
    if p <= .01 or out <= .01: return
    c, _ = _anchor(cam, mp, d)
    if c is None: return
    src = flag_canvas(d['design']); fw = max(8, int(_size(d, 0, .075))); fh = int(fw * src.shape[0] / src.shape[1]); cl = cv2.resize(src, (fw, fh), interpolation=cv2.INTER_AREA)
    b = max(2, int(fw * .045)); cl = cv2.copyMakeBorder(cl, b, b, b, b, cv2.BORDER_CONSTANT, value=(250, 248, 244))
    spr = np.concatenate([cl, np.ones(cl.shape[:2] + (1,), np.float32)], 2)
    x, y = c[0] + d.get('dx', 0) * C.W, c[1] + d.get('dy', 0) * C.H; sc = clamp(p, 0, 1.2)
    shadow(img, x + 3, y + fh * .5, fw * .5, fh * .12, .35 * out, max(2, fw * .06)); blit(img, spr, x, y, sc, sc, math.sin(t * 2.1 + x) * .03, out)

# ------------------------------------------------------------------ screen layers
_BIG = {}
def _txt(text, wt, size, fill, glow=None, stroke=0):
    k = (text, wt, size, tuple(fill), tuple(glow) if glow else None, stroke)
    if k in _BIG: return _BIG[k]
    sp = C.text_spr(text, wt, size, tuple(fill), stroke, (20, 20, 20), True).copy()
    if glow:
        a = sp[..., 3]; g = cv2.GaussianBlur(a, (0, 0), size * .18) * 1.6; gl = np.clip(g, 0, 1)
        sp[..., :3] = sp[..., :3] + (1 - a[..., None]) * gl[..., None] * np.array(glow, np.float32) * .9; sp[..., 3] = np.clip(np.maximum(a, gl * .9), 0, 1)
    _BIG[k] = sp; return sp
def S_bigtext(img, d, t, ctx):
    """{type:bigtext, text:'1819', pos:[x,y], size:120, color, t0,t1}  big bold pop-in stamp (years, short shouts)"""
    p, out = _life(d, t, .35)
    if p <= .01 or out <= .01: return
    sp = _txt(d['text'], d.get('wt', 'ExtraBold'), int(d.get('size', 120) * _K()), d.get('color', [255, 255, 255]), d.get('glow'), d.get('stroke', 0))
    blit(img, sp, d.get('pos', [.5, .45])[0] * C.W, d.get('pos', [.5, .45])[1] * C.H, p, p, d.get('rot', 0), out)
def S_ticker(img, d, t, ctx):
    """{type:ticker, label:'DEBT: ', from:0, to:5000000, prefix:'$', t0, t1, count_s:1.2, pos:[x,y], size:54, color (number glow), strike:t}"""
    p, out = _life(d, t, .3)
    if p <= .01 or out <= .01: return
    u = e_out(seg(t, d['t0'], d['t0'] + d.get('count_s', 1.2))); v = d.get('from', 0) + (d['to'] - d.get('from', 0)) * u
    num = d.get('prefix', '') + (f"{v:,.{d.get('decimals', 0)}f}") + d.get('suffix', ''); sz = int(d.get('size', 54) * _K()); col = d.get('color', [90, 255, 110])
    lab = _txt(d.get('label', ''), 'ExtraBold', sz, [255, 255, 255]) if d.get('label') else None; nm = _txt(num, 'ExtraBold', sz, [235, 255, 235], glow=col)
    wl = (lab.shape[1] - 60) if lab is not None else 0; wn = nm.shape[1] - 60; x0 = d.get('pos', [.5, .3])[0] * C.W - (wl + wn) / 2; y = d.get('pos', [.5, .3])[1] * C.H
    if lab is not None: blit(img, lab, x0 + lab.shape[1] / 2 - 30, y, p, p, 0, out)
    blit(img, nm, x0 + wl + nm.shape[1] / 2 - 30, y, p, p, 0, out)
    if 'strike' in d and t >= d['strike']:
        q = e_out(seg(t, d['strike'], d['strike'] + .3)); cv2.line(img, (int(x0 - 10), int(y)), (int(x0 - 10 + (wl + wn + 20) * q), int(y)), (220, 30, 40), max(3, int(sz * .12)), cv2.LINE_AA)

# ------------------------------------------------------------------ captions (word-timed, bottom-centre, like the reference Shorts)
_CAP = {}
def _cap_groups(spec):
    cfg = spec['captions']; key = id(cfg)
    if key in _CAP: return _CAP[key]
    words = cfg.get('words')
    if isinstance(words, str): words = json.load(open(os.path.join(spec.get('_root', '.'), words)))
    mx = cfg.get('max_words', 3); mc = cfg.get('max_chars', 22); groups = []; cur = []
    def flush():
        if cur: groups.append({'t0': cur[0]['start'], 't1': cur[-1]['end'], 'text': ' '.join(w['_t'] for w in cur)}); cur.clear()
    for i, w in enumerate(words):
        txt = re.sub(r'[,.;:!"“”]+$', '', re.sub(r'^["“”]+', '', w['word'].strip()))
        if not txt: continue
        w = dict(w, _t=txt)
        if cur and (len(cur) >= mx or len(' '.join(x['_t'] for x in cur)) + len(txt) + 1 > mc or w['start'] - cur[-1]['end'] > .45): flush()
        cur.append(w)
        if re.search(r'[.?!,;:]["”]?$', words[i]['word']): flush()
    flush()
    for a, b in zip(groups[:-1], groups[1:]): a['t1'] = min(b['t0'], max(a['t1'], a['t0'] + .25) + .35)
    if groups: groups[-1]['t1'] += .5
    _CAP[key] = groups; return groups
def _shear(sp, k):
    h, w = sp.shape[:2]; M = np.float32([[1, -k, k * h * .5], [0, 1, 0]]); return cv2.warpAffine(sp, M, (w, h), flags=cv2.INTER_LINEAR, borderValue=0)
def draw_captions(img, spec, t):
    cfg = spec.get('captions')
    if not cfg or cfg.get('off'): return
    gs = _cap_groups(spec); g = next((g for g in gs if g['t0'] - .02 <= t < g['t1']), None)
    if not g: return
    ital = any(a <= g['t0'] + .01 < b for a, b in cfg.get('italic', []))
    size = int(cfg.get('size', 40) * _K()); k = ('cap', g['text'], size, ital)
    if k not in _BIG:
        sp = C.text_spr(g['text'], cfg.get('weight', 'SemiBold'), size, tuple(cfg.get('color', [255, 255, 255])), 0, (0, 0, 0), True)
        _BIG[k] = _shear(sp, .2) if ital else sp
    p = clamp(seg(t, g['t0'], g['t0'] + .08)); sc = .94 + .06 * p
    y = cfg.get('y', .715)
    for sh in spec['shots']:
        if sh['t0'] <= t < sh['t1'] and 'caption_y' in sh: y = sh['caption_y']
    blit(img, _BIG[k], C.W * .5, C.H * y, sc, sc, 0, p)

# ------------------------------------------------------------------ photo shot (AI background image + flat chibi characters)
_IMG = {}
def _photo(path):
    if path not in _IMG:
        im = cv2.imread(path, cv2.IMREAD_COLOR)
        if im is None: raise FileNotFoundError(path)
        _IMG[path] = im[:, :, ::-1].astype(np.float32)
    return _IMG[path]
def render_photo(shot, t, ctx, scene):
    """{type:photo, t0,t1, image:'bg/village.png', camera:{push:[1.0,1.1], pan:[x0,y0,x1,y1] (frac of frame)}, characters:[{id, at:[x,y] (feet, frame frac), h:.24 (frac of H),
        flip, enter:{from:[x,y],t0,t1}, script:[{t,state}|{t,move_to:[x,y],dur}|{t,jump:.1,dur}|{t,shake:.6}], exit:{to,t0,t1}}], layers:[screen layers]}"""
    W, H = C.W, C.H; src = _photo(os.path.join(ctx['ws'].root, shot['image'])); u = seg(t, shot['t0'], shot['t1']); ca = shot.get('camera', {})
    pu = ca.get('push', [1.0, 1.08]); k = lerp(pu[0], pu[1], e_io(u)); pn = ca.get('pan', [0, 0, 0, 0]); px = lerp(pn[0], pn[2], e_io(u)) * W; py = lerp(pn[1], pn[3], e_io(u)) * H
    sh, sw = src.shape[:2]; base = max(W / sw, H / sh)            # cover-fit at k=1
    s = base * k; M = np.float32([[s, 0, W / 2 - sw * s / 2 + px], [0, s, H / 2 - sh * s / 2 + py]])
    img = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_LINEAR if s >= 1 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    tf = lambda x, y: (W / 2 + (x * W - W / 2) * k + px, H / 2 + (y * H - H / 2) * k + py)
    chars = []
    for c in shot.get('characters', []):
        if 'enter' in c and t < c['enter']['t0']: continue
        if 'exit' in c and t > c['exit']['t1']: continue
        st, pos, moving, jump, shake, say = scene.char_state(c, t); chars.append((pos[1], c, st, pos, moving, jump, shake))
    for _, c, st, pos, moving, jump, shake in sorted(chars, key=lambda a: a[0]):
        x, y = tf(pos[0], pos[1]); h = c.get('h', .24) * H * k; spr = load_sprite(os.path.join(ctx['ws'].chars, c['id'], st + '.png'), .5); f = h / spr.shape[0]
        bob = abs(math.sin(t * 9)) * .025 * h if moving else 0; tilt = (math.sin(t * 9) * .03 if moving else 0) + shake * .05 * math.sin(t * 40); br = math.sin(t * 5 + hash(c['id']) % 7) * .01
        ep = seg(t, c['enter']['t0'], c['enter']['t0'] + .25) if 'enter' in c else 1; fl = -1 if c.get('flip') else 1
        shadow(img, x, y - h * .01, h * .3 * (1 - .4 * jump), h * .045, .4 * ep, max(2, h * .03))
        blit(img, spr, x + shake * h * .012 * math.sin(t * 55), y - bob - jump * h, f * fl * (1 - br * .6), f * (1 + br), tilt, ep, .5, c.get('anchor_y', .99))
    return img

# ------------------------------------------------------------------ registration
def register(scene):
    scene.MAP_LAYERS.update({'face': L_face, 'tag': L_tag, 'target': L_target, 'fflag': L_fflag})
    scene.SCREEN_LAYERS.update({'bigtext': S_bigtext, 'ticker': S_ticker})
