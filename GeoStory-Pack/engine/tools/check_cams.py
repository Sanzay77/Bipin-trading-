#!/usr/bin/env python3
"""check_cams.py <project_dir> [--step 0.1] [--band 0.6]
For every map shot: samples the camera (with shakes + floating drift) and reports
  EDGE  - the frame shows the plate's dark edge band (or beyond the plate): move the camera or zoom in
  SOFT  - the plate is magnified more than 1.35x in the delivered frame (blurry map): zoom out or build a closer plate
No rendering, runs in seconds: use it before check_frames.py."""
import sys, os, json, math, argparse, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from geostory import core, scene
ap = argparse.ArgumentParser(); ap.add_argument('root'); ap.add_argument('--step', type=float, default=.1); ap.add_argument('--band', type=float, default=.6, help='share of the builder edge band (7%% of the short side) the frame may not enter'); a = ap.parse_args()
root = os.path.abspath(a.root); spec = json.load(open(os.path.join(root, 'scenes.json'))); core.set_format(spec['format'], spec.get('fps', 30)); scene.W, scene.H = core.W, core.H
ws = scene.Workspace(root); W, H = core.W, core.H; bad = 0
for i, sh in enumerate(spec['shots']):
    if sh['type'] != 'map': continue
    mp = scene.MapPlate.get(ws, sh['plate']); pw, ph = mp.plate.w, mp.plate.h; band = .07 * min(pw, ph) * a.band; acts = {x['id']: x for x in sh.get('actors', [])}
    worst_e, worst_s, msgs = 1e9, 0, []
    for t in np.arange(sh['t0'], sh['t1'] + sh.get('overlap', 0) + 1e-6, a.step):
        cam = scene.cam_at(mp, sh['camera'], t, acts)
        for sk in sh.get('shakes', []):
            if sk['t'] <= t <= sk['t'] + sk['dur']: u = 1 - (t - sk['t']) / sk['dur']; amp = sk.get('amp', 14) * u * u / max(cam.s, 1e-6); cam.cx += math.sin(t * 61) * amp; cam.cy += math.cos(t * 53) * amp * .8
        if sh.get('float'): fl = sh['float'] if isinstance(sh['float'], dict) else {'amp': sh['float']}; scene._float(cam, fl, t)
        Mi = np.linalg.inv(cam.M()); pts = []
        for x, y in [(0, 0), (W, 0), (W, H), (0, H), (W / 2, 0), (W / 2, H), (0, H / 2), (W, H / 2)]:
            v = Mi @ np.array([x, y, 1.0]); pts.append(v[:2] / v[2])
        pts = np.array(pts); d = min(pts[:, 0].min(), pw - pts[:, 0].max(), pts[:, 1].min(), ph - pts[:, 1].max())
        mag = max(cam.local_scale(*p) for p in pts[:4])   # delivered-frame px per plate px (ssaa renders bigger, then downsamples)
        if d < worst_e: worst_e, te = d, t
        if mag > worst_s: worst_s, ts = mag, t
    tag = []
    if worst_e < band: tag.append(f'EDGE {worst_e:.0f}px from the plate edge at t={te:.2f} (keep >= {band:.0f})'); bad += 1
    if worst_s > 1.35: tag.append(f'SOFT {worst_s:.2f}x magnified at t={ts:.2f}')
    print(f"shot {i:2d} {sh['plate']:9s} {sh['t0']:6.2f}-{sh['t1']:6.2f}  edge margin {worst_e:6.0f}px  max mag {worst_s:4.2f}x  " + ('  '.join(tag) if tag else 'ok'))
sys.exit(1 if bad else 0)
