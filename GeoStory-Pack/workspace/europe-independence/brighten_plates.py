#!/usr/bin/env python3
"""Bright, 'satisfying' map look for this Short: azure sea, lighter and more saturated land, thin cream country borders baked in.
Keeps the builder output as plates/<name>_raw.png (poland: already post-processed fields + Vistula in <name>.png -> saved as <name>_pp.png)."""
import sys, os, json, shutil, numpy as np, cv2
sys.path.insert(0, '../../engine/geo'); from proj import PlateMeta
BW = {'atlantic': 3, 'europe': 3, 'poland': 4}
for name in (sys.argv[1:] or list(BW)):
    bw = BW[name]
    src = f'plates/{name}_pp.png' if name == 'poland' else f'plates/{name}_raw.png'
    if name == 'poland' and not os.path.exists(src): shutil.copy(f'plates/{name}.png', src)
    if name != 'poland' and not os.path.exists(src): shutil.copy(f'plates/{name}.png', src)
    img = cv2.imread(src).astype(np.float32) / 255.0; land = cv2.GaussianBlur((cv2.imread(f'plates/{name}_land.png', 0) > 127).astype(np.float32), (0, 0), 1.2)[..., None]
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)                       # H 0..360, S/V 0..1
    w = hsv.copy(); w[..., 0] = w[..., 0] * .7 + 200 * .3; w[..., 1] = np.clip(w[..., 1] * 1.04, 0, 1); w[..., 2] = np.clip(w[..., 2] ** .62 * 1.06, 0, 1)   # azure, brighter sea
    l = hsv.copy(); l[..., 1] = np.clip(l[..., 1] * 1.18, 0, 1); l[..., 2] = np.clip(l[..., 2] ** .85 * 1.10, 0, 1)                                           # lighter, richer land
    out = cv2.cvtColor(w, cv2.COLOR_HSV2BGR) * (1 - land) + cv2.cvtColor(l, cv2.COLOR_HSV2BGR) * land
    m = PlateMeta(json.load(open(f'plates/{name}.json'))); lay = np.zeros(out.shape[:2], np.float32)
    if name == 'atlantic':   # Greenland is mostly ice sheet: white interior, ice-free coastal strip; light frost on the high Arctic islands
        gm = np.zeros(out.shape[:2], np.uint8)
        for r in json.load(open(f'plates/{name}_regions.json')):
            if r['name'] == 'Greenland':
                for poly in r['polygons']:
                    for k, ring in enumerate(poly): cv2.fillPoly(gm, [np.round(np.array([m.xy(a, b) for a, b in ring]) * 16).astype(np.int32)], 255 if k == 0 else 0, cv2.LINE_AA, shift=4)
        lm = (cv2.imread(f'plates/{name}_land.png', 0) > 127).astype(np.uint8); dist = cv2.distanceTransform(lm, cv2.DIST_L2, 5)
        nz = cv2.resize(np.random.default_rng(5).random((60, 60)).astype(np.float32), out.shape[1::-1], interpolation=cv2.INTER_CUBIC)
        ice = np.clip((dist - (10 + 18 * nz)) / 22, 0, 1) * (gm > 127); ice = cv2.GaussianBlur(ice.astype(np.float32), (0, 0), 3)[..., None]
        lum = out.mean(axis=2, keepdims=True); icec = np.array([250, 244, 236], np.float32) / 255.0 * (.86 + .22 * lum)
        out = out * (1 - ice * .92) + icec * ice * .92
        lat = np.array([m.lonlat(0, y)[1] for y in range(out.shape[0])], np.float32); fr = np.clip((lat - 74) / 6, 0, 1)[:, None, None] * land * .45 * (1 - ice)
        out = out * (1 - fr) + np.array([246, 240, 232], np.float32) / 255.0 * fr
    for line in json.load(open(f'plates/{name}_borders.json')):
        pts = np.array([m.xy(a, b) for a, b in line], np.float32)
        if len(pts) >= 2: cv2.polylines(lay, [np.round(pts * 16).astype(np.int32)], False, 1.0, bw, cv2.LINE_AA, shift=4)
    lay = cv2.GaussianBlur(lay, (0, 0), .7)[..., None] * .62; cream = np.array([226, 240, 250], np.float32) / 255.0   # BGR
    out = out * (1 - lay) + cream * lay
    cv2.imwrite(f'plates/{name}.png', np.clip(out * 255, 0, 255).astype(np.uint8))
    h, w_ = out.shape[:2]; s = 700 / max(h, w_); cv2.imwrite(f'/tmp/claude-0/s/941849490859/scratchpad/br_{name}.jpg', cv2.resize(np.clip(out * 255, 0, 255).astype(np.uint8), (int(w_ * s), int(h * s)), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(name, 'ok')
