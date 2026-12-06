#!/usr/bin/env python3
"""Studio-wide share preview (anh 2026-12-06: the home link showed the Synq music app; it should show the studio and its
four products). Writes public/img/studio-og.jpg, 1200x630, in the site's colours (ground #f5f5f3, ink #0e0e10, orange
#FF6B35) and font (Be Vietnam Pro). Usage: python3 tools/make_studio_og.py"""
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..')); P = ROOT + '/public/'
FONTS = os.path.expanduser('~/Documents/Reverse Engineer/Shadow blade/shadow-blade-godot/assets/fonts/')
def F(w, s):   # the game repo has only SemiBold/ExtraBold TTFs; Regular comes from the site's latin woff2 (ASCII text only)
    if w == 'Regular': return ImageFont.truetype(P + 'fonts/bvp-400-latin.woff2', s)
    return ImageFont.truetype(FONTS + 'BeVietnamPro-' + ('ExtraBold' if w == 'Bold' else 'SemiBold') + '.ttf', s)
W, H = 1200, 630; GROUND, INK, MUTE, ORANGE = (245, 245, 243), (14, 14, 16), (85, 85, 91), (255, 107, 53)
im = Image.new('RGB', (W, H), GROUND); d = ImageDraw.Draw(im)
d.text((64, 52), 'SYNQ', font=F('Bold', 34), fill=INK); d.text((64 + d.textlength('SYNQ ', font=F('Bold', 34)), 52), 'Studio', font=F('Regular', 34), fill=INK)
d.text((64, 112), 'Đồ bọn mình làm', font=F('SemiBold', 64), fill=INK)
d.text((64, 196), 'Game và app nhỏ, làm cho vui mỗi ngày.', font=F('SemiBold', 26), fill=MUTE)
d.ellipse((W - 64 - 22, 64, W - 64, 86), fill=ORANGE)
tmp = tempfile.mkdtemp(); synq = tmp + '/synq.png'
subprocess.run(['rsvg-convert', '-w', '256', '-h', '256', P + 'logo-mark.svg', '-o', synq], check=True)
cards = [('Game', 'Kagezan', P + 'img/kagezan-icon.png'), ('Nghe nhạc', 'Synq', synq),
         ('Công cụ', 'SynqTag', P + 'store/synqtag_icon.png'), ('Công cụ', 'Music Check', P + 'store/musiccheck_icon.png')]
gap = 20; cw = (W - 128 - 3 * gap) // 4; ch = 300; y0 = H - 64 - ch
for i, (tag, name, icon) in enumerate(cards):
    x0 = 64 + i * (cw + gap)
    d.rounded_rectangle((x0, y0, x0 + cw, y0 + ch), radius=28, fill=(255, 255, 255))
    ic = Image.open(icon).convert('RGBA').resize((120, 120), Image.LANCZOS)
    m = Image.new('L', (120, 120), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 119, 119), radius=28, fill=255)
    a = Image.new('L', (120, 120), 0); a.paste(ic.getchannel('A'), (0, 0), m)
    im.paste(ic, (x0 + (cw - 120) // 2, y0 + 40), a)
    for txt, f, col, y in ((tag, F('SemiBold', 20), MUTE, y0 + 186), (name, F('SemiBold', 34), INK, y0 + 216)):
        d.text((x0 + (cw - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col)
im.save(P + 'img/studio-og.jpg', quality=90, optimize=True); print('ok', os.path.getsize(P + 'img/studio-og.jpg'))
