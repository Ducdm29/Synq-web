#!/usr/bin/env python3
"""News posters for 1.0.1 / Part 3 (2026-12-06). Part 3 story slides are off limits (no Part 3 story), so:
   update-101          <- marketing/out/u101/play_promo_1920x1080.jpg (the five bosses, store promo art)
   boss-16..20-<name>  <- the boss's making-of Short cover (a gameplay frame), already public on YouTube
   <slug>.webp 1200x800 (og; vertical covers sit on a blurred copy of themselves), <slug>-v.webp 540x960.
   Usage: python3 tools/kagezan/make_posters_p3.py"""
import os, subprocess
from PIL import Image, ImageFilter, ImageEnhance
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); OUT = ROOT + '/public/img/news/'
MK = os.path.expanduser('~/Documents/Reverse Engineer/Shadow blade/marketing/')
SRC = {'update-101': MK + 'out/u101/play_promo_1920x1080.jpg'}
for n, b in (('16', 'uminari'), ('17', 'io'), ('18', 'kaede'), ('19', 'hayate'), ('20', 'akane')):
    SRC[f'boss-{n}-{b}'] = MK + f'clips/making_of/{b}/cover.jpg'
def webp(im, path, q):
    tmp = path + '.png'; im.save(tmp); subprocess.run(['cwebp', '-quiet', '-q', str(q), tmp, '-o', path], check=True); os.remove(tmp)
for slug, src in SRC.items():
    im = Image.open(src).convert('RGB'); w, h = im.size
    if w > h:   # landscape art: centre crop to 3:2 and 9:16
        cw = round(h * 1.5); hz = im.crop(((w - cw) // 2, 0, (w + cw) // 2, h)).resize((1200, 800), Image.LANCZOS)
        vw = round(h * 9 / 16); v = im.crop(((w - vw) // 2, 0, (w + vw) // 2, h)).resize((540, 960), Image.LANCZOS)
    else:       # vertical cover: sharp copy over a dimmed, blurred fill
        bg = ImageEnhance.Brightness(im.resize((1200, round(1200 * h / w))).crop((0, 0, 1200, 800)).filter(ImageFilter.GaussianBlur(30))).enhance(0.55)
        fg = im.resize((round(800 * w / h), 800), Image.LANCZOS); bg.paste(fg, ((1200 - fg.width) // 2, 0)); hz = bg
        v = im.resize((540, 960), Image.LANCZOS)
    webp(hz, OUT + slug + '.webp', 66); webp(v, OUT + slug + '-v.webp', 70)
    print(slug, os.path.getsize(OUT + slug + '.webp') // 1024, 'KB')
