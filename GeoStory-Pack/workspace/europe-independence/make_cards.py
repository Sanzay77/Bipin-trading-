#!/usr/bin/env python3
"""bg/grid.png (one AI image, 3x2 panels) -> assets/card_<name>.png: polaroid-style photo cards (white frame, label strip,
rounded corners, baked soft shadow) + assets/photo_<name>.png (plain crop) for full-frame photo shots."""
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
FONT = '../../engine/geostory/fonts/Inter-ExtraBold.otf'
COLS = [(4, 674), (688, 1358), (1373, 2043)]; ROWS = [(2, 672), (686, 1356)]
NAMES = [['coldwar', 'factory', 'greenland'], ['satellite', 'carrier', 'tanks']]
LABEL = {'coldwar': 'COLD WAR', 'factory': 'MADE IN EUROPE', 'greenland': 'GREENLAND', 'satellite': 'SPY SATELLITES', 'carrier': 'U.S. FORCES', 'tanks': 'REARMING'}
src = Image.open('bg/grid.png').convert('RGB'); ins = 6
for r, (y0, y1) in enumerate(ROWS):
    for c, (x0, x1) in enumerate(COLS):
        nm = NAMES[r][c]; ph = src.crop((x0 + ins, y0 + ins, x1 - ins + 1, y1 - ins + 1))
        ph = ImageEnhance.Brightness(ph).enhance(1.06); ph = ImageEnhance.Color(ph).enhance(1.12); ph = ImageEnhance.Contrast(ph).enhance(1.04)
        ph.save(f'assets/photo_{nm}.png')
        S = ph.size[0]; b = 24; strip = 104; R = 18; pad = 48
        Wc, Hc = S + 2 * b, S + b + strip; card = Image.new('RGBA', (Wc + 2 * pad, Hc + 2 * pad), (0, 0, 0, 0))
        sh = Image.new('L', card.size, 0); ImageDraw.Draw(sh).rounded_rectangle((pad + 6, pad + 16, pad + Wc + 6, pad + Hc + 16), R, fill=120)
        sh = sh.filter(ImageFilter.GaussianBlur(16)); card.paste((0, 0, 0, 255), (0, 0), sh)
        frame = Image.new('RGBA', (Wc, Hc), (0, 0, 0, 0)); m = Image.new('L', (Wc, Hc), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, Wc - 1, Hc - 1), R, fill=255)
        frame.paste((250, 248, 243, 255), (0, 0), m); frame.paste(ph, (b, b))
        d = ImageDraw.Draw(frame); f = ImageFont.truetype(FONT, 58); txt = LABEL[nm]; bb = f.getbbox(txt)
        while bb[2] - bb[0] > Wc - 60: f = ImageFont.truetype(FONT, f.size - 2); bb = f.getbbox(txt)
        d.text(((Wc - (bb[2] - bb[0])) / 2 - bb[0], S + b + (strip - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=f, fill=(24, 30, 44, 255))
        card.alpha_composite(frame, (pad, pad)); card.save(f'assets/card_{nm}.png')
        plain = card.copy(); ImageDraw.Draw(plain).rectangle((pad + 4, pad + S + b + 2, pad + Wc - 5, pad + Hc - R), fill=(250, 248, 243, 255))
        print(nm, card.size)
