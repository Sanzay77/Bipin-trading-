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
    elif design == 'br':
        c[:] = (0, 156, 59); cv2.fillPoly(c, [np.array([(int(w * .085), h // 2), (w // 2, int(h * .1)), (int(w * .915), h // 2), (w // 2, int(h * .9))], np.int32)], (255, 223, 0), LA)
        cv2.circle(c, (w // 2, h // 2), int(h * .23), (0, 39, 118), -1, LA); cv2.ellipse(c, (w // 2, int(h * .78)), (int(h * .42), int(h * .36)), 0, 232, 308, WH, max(2, h // 40), LA)
    elif design == 'za':
        c[:h // 2] = (224, 60, 49); c[h // 2:] = (0, 35, 149); m = (int(w * .42), h // 2)
        for col, th in ((WH, int(h * .36)), ((0, 122, 77), int(h * .2))):
            cv2.line(c, (0, 0), m, col, th, LA); cv2.line(c, (0, h), m, col, th, LA); cv2.line(c, m, (w, h // 2), col, th, LA)
        cv2.fillPoly(c, [np.array([(0, int(h * .12)), (int(w * .33), h // 2), (0, int(h * .88))], np.int32)], (255, 182, 18), LA)
        cv2.fillPoly(c, [np.array([(0, int(h * .22)), (int(w * .26), h // 2), (0, int(h * .78))], np.int32)], (0, 0, 0), LA)
    elif design == 'eg': hs((206, 17, 38), WH, (0, 0, 0)); cv2.circle(c, (w // 2, h // 2), int(h * .1), (192, 147, 0), -1, LA)
    elif design == 'et':
        hs((7, 137, 48), (252, 221, 9), (218, 18, 26)); cv2.circle(c, (w // 2, h // 2), int(h * .24), (15, 71, 175), -1, LA)
        pts = [(int(w / 2 + math.cos(-math.pi / 2 + i * 4 * math.pi / 5) * h * .17), int(h / 2 + math.sin(-math.pi / 2 + i * 4 * math.pi / 5) * h * .17)) for i in range(6)]
        cv2.polylines(c, [np.array(pts, np.int32)], False, (252, 221, 9), max(2, h // 45), LA)
    elif design == 'ir': hs((35, 159, 64), WH, (218, 0, 0)); cv2.circle(c, (w // 2, h // 2), int(h * .1), (218, 0, 0), max(2, h // 40), LA)
    elif design == 'ae': hs((0, 115, 47), WH, (0, 0, 0)); c[:, :w // 4] = (255, 0, 0)
    elif design == 'eu':   # 12 gold stars on blue
        c[:] = (0, 51, 153); R_ = h * .3; rs = h * .055
        for i in range(12):
            a0 = i * math.pi / 6; sx_, sy_ = w / 2 + math.cos(a0) * R_, h / 2 + math.sin(a0) * R_
            pts = [(sx_ + math.cos(-math.pi / 2 + j * math.pi / 5) * (rs if j % 2 == 0 else rs * .42), sy_ + math.sin(-math.pi / 2 + j * math.pi / 5) * (rs if j % 2 == 0 else rs * .42)) for j in range(10)]
            cv2.fillPoly(c, [np.round(np.array(pts) * 16).astype(np.int32)], (255, 204, 0), LA, shift=4)
    elif design in ('no', 'se', 'fi'):   # Nordic crosses
        bg, cr, inner = {'no': ((186, 12, 47), WH, (0, 32, 91)), 'se': ((0, 106, 167), (254, 204, 0), None), 'fi': (WH, (0, 47, 108), None)}[design]; c[:] = bg; cx_ = int(w * .36); a_ = int(h * .14); b_ = int(h * .07)
        cv2.rectangle(c, (0, h // 2 - a_), (w, h // 2 + a_), cr, -1); cv2.rectangle(c, (cx_ - a_, 0), (cx_ + a_, h), cr, -1)
        if inner: cv2.rectangle(c, (0, h // 2 - b_), (w, h // 2 + b_), inner, -1); cv2.rectangle(c, (cx_ - b_, 0), (cx_ + b_, h), inner, -1)
    elif design == 'gl':   # Greenland: white over red, counter-changed disc
        RED = (200, 16, 46); c[:h // 2] = WH; c[h // 2:] = RED; cx_, R_ = int(w * .37), int(h * .33)
        cv2.ellipse(c, (cx_, h // 2), (R_, R_), 0, 180, 360, RED, -1, LA); cv2.ellipse(c, (cx_, h // 2), (R_, R_), 0, 0, 180, WH, -1, LA)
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
def _lin_vec(keys, t):
    ks = sorted(keys, key=lambda k: k[0])
    if t <= ks[0][0]: return tuple(ks[0][1])
    for a, b in zip(ks[:-1], ks[1:]):
        if a[0] <= t <= b[0]: u = seg(t, a[0], b[0]); return tuple(a[1][i] + (b[1][i] - a[1][i]) * u for i in range(2))
    return tuple(ks[-1][1])
def _life(d, t, pop=.35):
    t0, t1 = d['t0'], d.get('t1', 1e9); p = e_back(seg(t, t0, t0 + pop)); out = 1 - sm(t1 - .25, t1, t); return p, out

# ------------------------------------------------------------------ map layer: googly-eye face on a country
def _draw_face(img, x, y, S, d, t, a):
    """googly-eye face centred at (x, y), size S px. d: look, mouth, brow, sweat, blink_ph."""
    r = S * .2; gap = S * .24; ol = max(2, int(r * .12)); lx, ly = _keyed_vec(d.get('look'), t)
    lx += math.sin(t * 1.3 + 1) * .12; ly += math.sin(t * .9) * .08
    blink = 1.0; ph = (t - d['t0'] + d.get('blink_ph', 0)) % 3.4
    if ph < .14: blink = abs(ph - .07) / .07 * .9 + .1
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
    sw = d.get('sweat')
    if sw and (sw is True or any(a_ <= t <= b_ for a_, b_ in sw)):
        for k in range(2):
            ph2 = ((t * .9 + k * .5) % 1.0); dx_ = (-1 if k == 0 else 1) * S * .5; dy_ = -S * .25 + ph2 * S * .45; rr = S * .055
            pts = np.array([[x + dx_, y + dy_ - rr * 2.2], [x + dx_ - rr, y + dy_], [x + dx_ + rr, y + dy_]], np.int32)
            cv2.fillPoly(lay, [pts], (150, 215, 250), cv2.LINE_AA); cv2.circle(lay, (int(x + dx_), int(y + dy_)), int(rr), (150, 215, 250), -1, cv2.LINE_AA)
    img[:] = img * (1 - a) + lay * a
def L_face(img, cam, mp, d, t, ctx):
    """{type:face, t0,t1, region:NAME | lonlat, size (frac of W) | fit (frac of visible region), max_size, look:[[t,[dx,dy]],..], mouth:[[t,'smile|frown|o|flat|grin|wavy|none']], brow:[[t,'angry|worried|up|none']], sweat, dx, dy}"""
    p, out = _life(d, t)
    if p <= .01 or out <= .01: return
    c, nat = _anchor(cam, mp, d)
    if c is None: return
    S = _size(d, nat, .16) * clamp(p, 0, 1.2); _draw_face(img, c[0] + d.get('dx', 0) * C.W, c[1] + d.get('dy', 0) * C.H, S, d, t, out)
def S_face(img, d, t, ctx):
    """screen-anchored face: {type:sface, pos:[x,y], size (frac W), look, mouth, brow, sweat, t0, t1}"""
    p, out = _life(d, t)
    if p <= .01 or out <= .01: return
    _draw_face(img, d['pos'][0] * C.W, d['pos'][1] * C.H, d.get('size', .2) * C.W * clamp(p, 0, 1.2), d, t, out)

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
def _glow_pad(size): return int(size * .45)
def _txt(text, wt, size, fill, glow=None, stroke=0):
    k = (text, wt, size, tuple(fill), tuple(glow) if glow else None, stroke)
    if k in _BIG: return _BIG[k]
    sp = C.text_spr(text, wt, size, tuple(fill), stroke, (20, 20, 20), True).copy()
    if glow:
        e = _glow_pad(size); sp = np.pad(sp, ((e, e), (e, e), (0, 0)))   # room for the whole glow: no clipped "tile" edges (worst at ssaa 2.0)
        a = sp[..., 3]; g = cv2.GaussianBlur(a, (0, 0), size * .18) * 1.6; gl = np.clip(g, 0, 1)
        sp[..., :3] = sp[..., :3] + (1 - a[..., None]) * gl[..., None] * np.array(glow, np.float32) * .9; sp[..., 3] = np.clip(np.maximum(a, gl * .9), 0, 1)
    _BIG[k] = sp; return sp
def S_bigtext(img, d, t, ctx):
    """{type:bigtext, text:'1819', pos:[x,y], size:120, color, t0,t1}  big bold pop-in stamp (years, short shouts)"""
    p, out = _life(d, t, .35)
    if p <= .01 or out <= .01: return
    sz = int(d.get('size', 120) * _K()); sp = _txt(d['text'], d.get('wt', 'ExtraBold'), sz, d.get('color', [255, 255, 255]), d.get('glow'), int(round(d.get('stroke', 0) * _K())))   # stroke in px @1080 wide, scaled like the text
    blit(img, sp, d.get('pos', [.5, .45])[0] * C.W, d.get('pos', [.5, .45])[1] * C.H, p, p, d.get('rot', 0), out)
    if 'strike' in d and t >= d['strike']:
        q = e_out(seg(t, d['strike'], d['strike'] + .3)); x = d.get('pos', [.5, .45])[0] * C.W; y = d.get('pos', [.5, .45])[1] * C.H; hw = (sp.shape[1] - 60 - (2 * _glow_pad(sz) if d.get('glow') else 0)) / 2 * p
        cv2.line(img, (int(x - hw - 12), int(y + 4)), (int(x - hw - 12 + (2 * hw + 24) * q), int(y - 4)), (225, 30, 40), max(4, int(sp.shape[0] * .09)), cv2.LINE_AA)
def S_ticker(img, d, t, ctx):
    """{type:ticker, label:'DEBT: ', from:0, to:5000000, prefix:'$', t0, t1, count_s:1.2, pos:[x,y], size:54, color (number glow), strike:t}"""
    p, out = _life(d, t, .3)
    if p <= .01 or out <= .01: return
    u = e_out(seg(t, d['t0'], d['t0'] + d.get('count_s', 1.2))); v = d.get('from', 0) + (d['to'] - d.get('from', 0)) * u
    num = d.get('prefix', '') + (f"{v:,.{d.get('decimals', 0)}f}" if d.get('sep', True) else f"{v:.{d.get('decimals', 0)}f}") + d.get('suffix', ''); sz = int(d.get('size', 54) * _K()); col = d.get('color', [90, 255, 110])
    lab = _txt(d.get('label', ''), 'ExtraBold', sz, [255, 255, 255]) if d.get('label') else None; nm = _txt(num, 'ExtraBold', sz, [235, 255, 235], glow=col)
    wl = (lab.shape[1] - 60) if lab is not None else 0; e = _glow_pad(sz); wn = nm.shape[1] - 60 - 2 * e; x0 = d.get('pos', [.5, .3])[0] * C.W - (wl + wn) / 2; y = d.get('pos', [.5, .3])[1] * C.H
    if lab is not None: blit(img, lab, x0 + lab.shape[1] / 2 - 30, y, p, p, 0, out)
    blit(img, nm, x0 + wl + nm.shape[1] / 2 - 30 - e, y, p, p, 0, out)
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
    if any(a <= t < b for a, b in cfg.get('hide', [])): return   # e.g. hide the captions while a big on-screen title says the same words
    gs = _cap_groups(spec); g = next((g for g in gs if g['t0'] - .02 <= t < g['t1']), None)
    if not g: return
    ital = any(a <= g['t0'] + .01 < b for a, b in cfg.get('italic', []))
    size = int(cfg.get('size', 40) * _K()); st = int(round(cfg.get('stroke', 0) * _K())); k = ('cap', g['text'], size, ital, st)
    if k not in _BIG:   # optional thin dark outline ("stroke": px at 1080 wide) keeps small captions readable on bright photo backgrounds
        sp = C.text_spr(g['text'], cfg.get('weight', 'SemiBold'), size, tuple(cfg.get('color', [255, 255, 255])), st, tuple(cfg.get('stroke_color', [16, 20, 28])), True)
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


# ------------------------------------------------------------------ built-in cartoon sprites: '@dollar' banknote, '@coin:<symbol>:<hex colour>'
_BSPR = {}
def builtin(name, ws_root=None):
    if name in _BSPR: return _BSPR[name]
    if name == '@dollar':
        w_, h_ = 620, 280; im = Image.new('RGBA', (w_ + 24, h_ + 24), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); o = 12
        dr.rounded_rectangle((o + 4, o + 8, o + w_ + 4, o + h_ + 8), 26, fill=(0, 0, 0, 80))
        dr.rounded_rectangle((o, o, o + w_, o + h_), 26, fill=(196, 226, 178, 255), outline=(52, 104, 62, 255), width=10)
        dr.rounded_rectangle((o + 26, o + 26, o + w_ - 26, o + h_ - 26), 18, outline=(92, 150, 96, 255), width=5)
        dr.ellipse((o + w_ / 2 - 95, o + h_ / 2 - 95, o + w_ / 2 + 95, o + h_ / 2 + 95), fill=(222, 240, 206, 255), outline=(52, 104, 62, 255), width=7)
        f = font('ExtraBold', 150); bb = f.getbbox('$'); dr.text((o + w_ / 2 - (bb[0] + bb[2]) / 2, o + h_ / 2 - (bb[1] + bb[3]) / 2), '$', font=f, fill=(40, 96, 52, 255))
        f2 = font('ExtraBold', 54)
        for (cx_, cy_) in ((o + 62, o + 66), (o + w_ - 62, o + h_ - 66)):
            bb = f2.getbbox('$'); dr.text((cx_ - (bb[0] + bb[2]) / 2, cy_ - (bb[1] + bb[3]) / 2), '$', font=f2, fill=(52, 104, 62, 255))
    elif name.startswith('@coin:'):
        _, sym, hexc = name.split(':', 2); col = tuple(int(hexc.strip('#')[k:k + 2], 16) for k in (0, 2, 4)); R = 120; im = Image.new('RGBA', (R * 2 + 30, R * 2 + 30), (0, 0, 0, 0)); dr = ImageDraw.Draw(im); o = 12
        dark = tuple(int(c * .62) for c in col); light = tuple(min(255, int(c + (255 - c) * .45)) for c in col)
        dr.ellipse((o + 5, o + 9, o + 2 * R + 5, o + 2 * R + 9), fill=(0, 0, 0, 80)); dr.ellipse((o, o, o + 2 * R, o + 2 * R), fill=dark + (255,))
        dr.ellipse((o + 12, o + 10, o + 2 * R - 12, o + 2 * R - 14), fill=col + (255,)); dr.ellipse((o + 30, o + 28, o + 2 * R - 30, o + 2 * R - 32), outline=light + (255,), width=6)
        fs = 120 if len(sym) == 1 else 84; f = font('ExtraBold', fs); bb = f.getbbox(sym); dr.text((o + R - (bb[0] + bb[2]) / 2, o + R - 2 - (bb[1] + bb[3]) / 2), sym, font=f, fill=(255, 255, 255, 255))
    else:
        sp = load_sprite(os.path.join(ws_root, name), 1.0, crop=False); _BSPR[name] = sp; return sp
    a = np.array(im).astype(np.float32); a[..., 3] /= 255.; a[..., :3] *= a[..., 3:4]; _BSPR[name] = a; return a
def S_sprite(img, d, t, ctx):
    """{type:sprite, file:'@dollar'|'@coin:¥:#d23c3c'|'assets/x.png', pos:[x,y], size: frac of W (sprite width), t0,t1, rot, bob, shake:[[t0,t1]], move:[[t,[x,y]],..], scale_keys:[[t,k],..], face:{look,mouth,brow,sweat}}"""
    p, out = _life(d, t, .35)
    if p <= .01 or out <= .01: return
    spr = builtin(d['file'], ctx['ws'].root); pos = (_lin_vec(d['move'], t) if d.get('linear') else _keyed_vec(d.get('move'), t, tuple(d['pos']))) if d.get('move') else tuple(d['pos'])
    k = 1.0
    if d.get('scale_keys'):
        ks = sorted(d['scale_keys'], key=lambda q: q[0]); k = ks[0][1] if t <= ks[0][0] else ks[-1][1]
        for a_, b_ in zip(ks[:-1], ks[1:]):
            if a_[0] <= t <= b_[0]: k = a_[1] + (b_[1] - a_[1]) * e_io(seg(t, a_[0], b_[0]))
    wpx = d.get('size', .4) * C.W * k; f = wpx / spr.shape[1] * clamp(p, 0, 1.2); x, y = pos[0] * C.W, pos[1] * C.H + math.sin(t * 2.4) * d.get('bob', .006) * C.H
    rot = d.get('rot', 0) + math.sin(t * 1.9) * .03
    for a_, b_ in d.get('shake', []):
        if a_ <= t <= b_: x += math.sin(t * 60) * .008 * C.W; rot += math.sin(t * 47) * .05
    blit(img, spr, x, y, f, f, rot, out)
    if d.get('face'):
        fd = dict(d['face'], t0=d['t0']); _draw_face(img, x, y + spr.shape[0] * f * .02, spr.shape[0] * f * .62, fd, t, out)

# ------------------------------------------------------------------ map layer: things flying along an arc (coins between capitals)
def L_fly(img, cam, mp, d, t, ctx):
    """{type:fly, from:[lon,lat], to:[lon,lat], t0, dur:1.2, file:'@coin:¥:#d23c3c', size:.06 (frac W), arc:.25, count:1, every:.3, stay:false, trail:true}"""
    n = d.get('count', 1); dur = d.get('dur', 1.2); spr = builtin(d['file'], ctx['ws'].root)
    a = cam.proj(*mp.px(d['from'])); b = cam.proj(*mp.px(d['to'])); dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1; nx, ny = -dy / L, dx / L
    if ny > 0: nx, ny = -nx, -ny                                            # arc bulges upward on screen
    for i in range(n):
        ts = d['t0'] + i * d.get('every', .3); u = (t - ts) / dur
        if u < 0 or (u > 1 and not (d.get('stay') and i == n - 1)) or t > d.get('t1', 1e9): continue
        u = clamp(u); e = e_io(u); h = math.sin(e * math.pi) * L * d.get('arc', .25)
        x, y = a[0] + dx * e + nx * h, a[1] + dy * e + ny * h; wpx = d.get('size', .06) * C.W; f = wpx / spr.shape[1]
        if d.get('trail', True) and u < 1:
            for k in range(1, 7):
                e2 = e_io(clamp(u - k * .03)); h2 = math.sin(e2 * math.pi) * L * d.get('arc', .25); MX.soft(img, a[0] + dx * e2 + nx * h2, a[1] + dy * e2 + ny * h2, wpx * .22 * (1 - k / 8), (255, 240, 200), .25 * (1 - k / 7), True)
        pop = e_back(clamp(u * 5)) if u < .2 else 1.0
        blit(img, spr, x, y, f * pop, f * pop, math.sin(t * 6 + i) * .2, 1.0)

# ------------------------------------------------------------------ map-anchored sprite (badge/icon pinned to a place; rides the floating map)
def L_msprite(img, cam, mp, d, t, ctx):
    """{type:msprite, lonlat|region, file:'assets/badge_x.png'|'@coin:..', size: frac of W, t0, t1, dx, dy (frac), bob, rot, spin (rad/s), scale_keys:[[t,k],..]}"""
    p, out = _life(d, t, .35)
    if p <= .01 or out <= .01: return
    c, _ = _anchor(cam, mp, d)
    if c is None: return
    spr = builtin(d['file'], ctx['ws'].root); k = 1.0
    if d.get('scale_keys'):
        ks = sorted(d['scale_keys'], key=lambda q: q[0]); k = ks[0][1] if t <= ks[0][0] else ks[-1][1]
        for a_, b_ in zip(ks[:-1], ks[1:]):
            if a_[0] <= t <= b_[0]: k = a_[1] + (b_[1] - a_[1]) * e_io(seg(t, a_[0], b_[0]))
    f = d.get('size', .1) * C.W * k / spr.shape[1] * clamp(p, 0, 1.2); x = c[0] + d.get('dx', 0) * C.W; y = c[1] + d.get('dy', 0) * C.H + math.sin(t * 2.6 + d['t0']) * d.get('bob', .004) * C.H
    blit(img, spr, x, y, f, f, d.get('rot', 0) + math.sin(t * 1.9 + d['t0']) * .04 + d.get('spin', 0) * (t - d['t0']), out)

# ------------------------------------------------------------------ screen flag sticker + dark backing panel
def S_flag(img, d, t, ctx):
    """{type:sflag, design:'br', pos:[x,y], size: frac of W (flag width, default .14), t0, t1, rot}"""
    p, out = _life(d, t, .3)
    if p <= .01 or out <= .01: return
    src = flag_canvas(d['design']); fw = max(8, int(d.get('size', .14) * C.W)); fh = int(fw * src.shape[0] / src.shape[1]); cl = cv2.resize(src, (fw, fh), interpolation=cv2.INTER_AREA)
    b = max(2, int(fw * .045)); cl = cv2.copyMakeBorder(cl, b, b, b, b, cv2.BORDER_CONSTANT, value=(250, 248, 244)); spr = np.concatenate([cl, np.ones(cl.shape[:2] + (1,), np.float32)], 2)
    x, y = d['pos'][0] * C.W, d['pos'][1] * C.H; sc = clamp(p, 0, 1.2)
    shadow(img, x + 4, y + fh * .55, fw * .5, fh * .12, .35 * out, max(2, fw * .06)); blit(img, spr, x, y, sc, sc, d.get('rot', 0) + math.sin(t * 2.1 + x) * .03, out)
def S_panel(img, d, t, ctx):
    """{type:panel, box:[x0,y0,x1,y1] (frame fractions), color:[r,g,b], alpha:.55, radius:.03 (frac W), t0, t1}  dark rounded backing for stickers/tickers"""
    a = sm(d['t0'], d['t0'] + .25, t) * (1 - sm(d.get('t1', 1e9) - .25, d.get('t1', 1e9), t))
    if a <= .01: return
    x0, y0, x1, y1 = [int(v * (C.W if i % 2 == 0 else C.H)) for i, v in enumerate(d['box'])]; r = int(d.get('radius', .03) * C.W)
    m = np.zeros(img.shape[:2], np.uint8); cv2.rectangle(m, (x0 + r, y0), (x1 - r, y1), 255, -1); cv2.rectangle(m, (x0, y0 + r), (x1, y1 - r), 255, -1)
    for cx_, cy_ in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)): cv2.circle(m, (cx_, cy_), r, 255, -1, cv2.LINE_AA)
    mm = cv2.GaussianBlur(m.astype(np.float32) / 255., (0, 0), 1.5)[..., None] * d.get('alpha', .55) * a
    img[:] = img * (1 - mm) + np.array(d.get('color', [12, 18, 30]), np.float32) * mm

# ------------------------------------------------------------------ registration
def register(scene):
    scene.MAP_LAYERS.update({'face': L_face, 'tag': L_tag, 'target': L_target, 'fflag': L_fflag, 'fly': L_fly, 'msprite': L_msprite})
    scene.SCREEN_LAYERS.update({'bigtext': S_bigtext, 'ticker': S_ticker, 'sface': S_face, 'sprite': S_sprite, 'sflag': S_flag, 'panel': S_panel})
