#!/usr/bin/env python3
"""Noto Color Emoji (SIL Open Font License) -> assets/icon_<name>.png (plain) and assets/badge_<name>.png (white disc + soft shadow)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
ICONS = {'shield': '\U0001F6E1️', 'satellite': '\U0001F6F0️', 'hourglass': '⏳', 'plane': '✈️', 'ship': '\U0001F6A2',
         'factory': '\U0001F3ED', 'euro': '\U0001F4B6', 'nuclear': '☢️', 'check': '✅', 'question': '❓', 'scroll': '\U0001F4DC',
         'helmet': '\U0001FA96', 'handshake': '\U0001F91D', 'scissors': '✂️', 'down': '\U0001F4C9', 'up': '\U0001F4C8', 'bank': '\U0001F3DB️',
         'money': '\U0001F4B0', 'antenna': '\U0001F4E1', 'muscle': '\U0001F4AA', 'warning': '⚠️', 'ice': '\U0001F9CA', 'globe': '\U0001F30D', 'tank': '\U0001FA96'}
for nm, ch in ICONS.items():
    im = Image.new('RGBA', (180, 180), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((90, 90), ch, font=F, embedded_color=True, anchor='mm')
    bb = im.getbbox()
    if not bb: print('missing glyph', nm); continue
    ic = im.crop(bb); ic.save(f'assets/icon_{nm}.png')
    S = int(max(ic.size) * 1.55); pad = 26; b = Image.new('RGBA', (S + 2 * pad, S + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('L', b.size, 0); ImageDraw.Draw(sh).ellipse((pad + 4, pad + 10, pad + S + 4, pad + S + 10), fill=110); b.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(10)))
    disc = Image.new('L', b.size, 0); ImageDraw.Draw(disc).ellipse((pad, pad, pad + S, pad + S), fill=255); b.paste((252, 250, 246, 255), (0, 0), disc)
    ImageDraw.Draw(b).ellipse((pad, pad, pad + S, pad + S), outline=(24, 30, 44, 255), width=5)
    b.alpha_composite(ic, ((b.size[0] - ic.size[0]) // 2, (b.size[1] - ic.size[1]) // 2)); b.save(f'assets/badge_{nm}.png')
print(len(ICONS), 'icons')
