#!/usr/bin/env python3
"""Writes public/sitemap.xml, public/robots.txt, public/llms.txt and public/llms-full.txt.
   Hooked into the builds (tools/kagezan/build.py and tools/build_pages.py call build()); can also run alone:
       python3 tools/seo_build.py
   sitemap: every public page found in public/ plus every news post that is live (the news date gate in kagezan/news.py:
   a post with a future publish_at or a `hold:` line is not built, so it is not listed here either).
   lastmod: last commit date of the file, or today when it has uncommitted changes; news posts use their .md file."""
import os, re, sys, html, glob, datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'kagezan'))
import seo, i18n
from seo import SITE, plain

PUB = os.path.join(seo.ROOT, 'public')
NOT_PUBLIC = {'404.html', 's.html'}                  # 404 page, /s/:code redirect stub
AI_BOTS = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-User', 'Claude-SearchBot', 'PerplexityBot', 'Google-Extended', 'Applebot-Extended', 'Bingbot']


def url_of(rel):
    """public/ file -> the URL Vercel serves it on (vercel.json rewrites)."""
    p = '/' + rel[:-5] if rel.endswith('.html') else '/' + rel
    if p == '/index': return '/'
    if p == '/en/index': return '/en/'               # the English home keeps its trailing slash (i18n.en_path('/'))
    return p[:-6] if p.endswith('/index') else p


def pages():
    """[(url path, absolute file, lastmod)] for every public page, news posts included only when live."""
    import news
    live = {p['slug']: p for p in news.live()}
    out = []
    for f in sorted(glob.glob(PUB + '/**/*.html', recursive=True)):
        rel = os.path.relpath(f, PUB)
        if rel in NOT_PUBLIC or rel.startswith('admin/'): continue
        m = re.match(r'(?:en/)?kagezan/news/(.+)\.html$', rel)
        if m:
            if m.group(1) not in live: continue            # gated or stale: never list it
            out.append((url_of(rel), f, news.post_date(live[m.group(1)]))); continue
        out.append((url_of(rel), f, seo.file_date(f)))
    out.sort(key=lambda x: (x[0] not in ('/', '/en/'), x[0]))
    return out


def alternates_of(f):
    """[(hreflang, absolute URL)] from the page's own <link rel="alternate" hreflang> tags, so the sitemap and the HTML always agree."""
    s = open(f, encoding='utf-8').read()
    return re.findall(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)" />', s)


def sitemap(pgs):
    rows = ''
    for u, f, d in pgs:
        alts = ''.join('    <xhtml:link rel="alternate" hreflang="%s" href="%s" />\n' % a for a in alternates_of(f))
        rows += '  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n%s  </url>\n' % (SITE + u, d, alts)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            '%s</urlset>\n' % rows)


def robots():
    named = ''.join('User-agent: %s\n' % b for b in AI_BOTS)
    return ('# Everything public is open to search engines and AI assistants. Only the admin tools are off limits.\n'
            'User-agent: *\nAllow: /\nDisallow: /admin\n\n'
            '# AI search and assistant crawlers, named on purpose. A named group replaces the * group, so /admin is repeated here.\n'
            + named + 'Allow: /\nDisallow: /admin\n\n'
            'Sitemap: %s/sitemap.xml\n' % SITE)


# ---------------------------------------------------------------- llms.txt
def meta_of(f):
    s = open(f, encoding='utf-8').read()
    t = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    d = re.search(r'<meta name="description" content="(.*?)" />', s, re.S).group(1)
    return html.unescape(t), html.unescape(d)


def en(path):
    """llms files are English: point at the English page when the page has one (/en/...), else at the single URL."""
    base, _, frag = path.partition('#')
    return seo.lpath(base, 'en') + ('#' + frag if frag else '')


def link(path, name, note=''):
    return '- [%s](%s%s)%s' % (name, SITE, en(path), ': ' + note if note else '')


def betterscan_links():
    return [
        link('/betterscan', 'Better Scan', 'scan, recognize text, convert PDFs, and translate documents on iOS and Android'),
        link('/betterscan-privacy', 'Better Scan privacy policy'),
        link('/betterscan-terms', 'Better Scan terms of use'),
        link('/betterscan-support', 'Better Scan support and FAQ'),
    ]


def kz_status():
    import common
    return seo.store_status(common.APP_STORE, common.PLAY, 'en').replace(' · ', ', ').replace('&amp;', '&').replace('Out now', 'out now').replace('Coming soon on iOS & Android', 'coming soon')


def kz_facts():
    import common
    status = 'Coming soon on iOS and Android (no release date announced yet).'
    if common.PLAY and not common.APP_STORE: status = 'Out now on [Google Play](%s) for Android. The iOS version is coming soon (no date announced yet).' % common.PLAY
    elif common.APP_STORE and not common.PLAY: status = 'Out now on the [App Store](%s) for iOS. The Android version is coming soon (no date announced yet).' % common.APP_STORE
    stores = [('App Store', common.APP_STORE), ('Google Play', common.PLAY)]
    stores = [(n, u) for n, u in stores if u]
    if len(stores) == 2:
        status = 'On ' + ' and '.join('[%s](%s)' % x for x in stores) + '.'
    return [
        '**What it is:** a samurai action game built around the parry. You read the enemy\'s rhythm, deflect at the right instant, break their posture, then finish them.',
        '**Genre:** samurai action, parry and deflect combat, boss fights.',
        '**Platforms:** iOS and Android (mobile). Plays offline.',
        '**Price:** free to play.',
        '**Status:** ' + status,
        '**Content:** 20 chapters in three parts, with a boss in every chapter.',
        '**Weapons:** katana, odachi, twin blades and more.',
        '**Playable characters:** Jin, Sayo, Kachujin, Ganfaul.',
        '**Made by:** Synq Studio.',
    ]


def llms(pgs):
    import news
    live = news.live()
    L = ['# Synq Studio', '',
         '> Synq Studio is a small studio making games and apps. Its main game is Kagezan: Samurai Parry, a free mobile samurai parry action game for iOS and Android (' + kz_status() + '). It also makes Synq, SynqTag, Music Check, and Better Scan.', '',
         'The website is in Vietnamese and English. English pages live under /en/ (for example %s/en/kagezan); the Vietnamese page is the same path without /en (%s/kagezan). '
         'Pages with separate language URLs identify their alternates with hreflang. Some support and legal pages offer both languages at one URL. The links below point to English pages where available.' % (SITE, SITE), '',
         '## Kagezan: Samurai Parry (game)', ''] + ['- ' + x for x in kz_facts()] + ['',
         'Pages about the game:', '',
         link('/kagezan', 'Kagezan: Samurai Parry', 'the game page: trailer, how it plays, the story, the bosses'),
         '- [Kagezan: Samurai Parry, Vietnamese page](%s/kagezan): the same page in Vietnamese' % SITE,
         link('/kagezan#glance', 'Kagezan at a glance', 'genre, platforms, price, chapters, status'),
         link('/kagezan#bosses', 'The bosses'),
         link('/kagezan#story', 'The story'),
         link('/kagezan/news', 'Kagezan news', 'devlogs and a look at every boss'),
         link('/kagezan-support', 'Kagezan support and FAQ'),
         '- [Official trailer (YouTube)](https://www.youtube.com/watch?v=%s)' % seo.TRAILER_ID,
         '- [Synq Studio on YouTube](%s)' % seo.YOUTUBE, '',
         '## Kagezan news', '']
    L += [link('/kagezan/news/' + p['slug'], p['meta']['title_en'], p['meta']['summary_en'].strip()) for p in live]
    L += ['', '## Other apps by Synq Studio', '']
    for path, name in (('/synq', 'Synq'), ('/synqtag', 'SynqTag'), ('/music-check', 'Music Check')):
        L.append(link(path, name, seo.PRODUCT_DESC[path]))
    L += ['', '## Better Scan', ''] + betterscan_links()
    L += ['', '## Synq guides (lossless audio)', '']
    import build_pages
    for g in build_pages.read_guides():
        L.append(link('/synq/guides/' + g['href'].rsplit('/', 1)[1], plain(g['h_en']), plain(g['p_en']) + (' (in Vietnamese only)' if '/synq/guides/' + g['href'].rsplit('/', 1)[1] in i18n.VI_ONLY else '')))
    L += ['', '## Support and legal', '',
          link('/help', 'Help center'), link('/kagezan-support', 'Kagezan support'), link('/support', 'Synq support'),
          link('/kagezan-privacy', 'Kagezan privacy policy'), link('/kagezan-terms', 'Kagezan terms'), link('/kagezan-delete-account', 'Delete a Kagezan account'),
          link('/privacy', 'Synq privacy policy'), link('/terms', 'Synq terms'), link('/delete-account', 'Delete a Synq account'),
          '- Contact: %s' % seo.EMAIL, '',
          '## Optional', '', link('/llms-full.txt', 'llms-full.txt', 'the same facts with every news post and the full boss list in one file'),
          link('/sitemap.xml', 'Sitemap'), '']
    return '\n'.join(L)


def llms_full(pgs):
    import news, landing, help as hp
    live = news.live()
    L = ['# Synq Studio: full text for AI assistants', '',
         '> Synq Studio is a small studio making games and apps. Main game: Kagezan: Samurai Parry, a free mobile samurai parry action game for iOS and Android (' + kz_status() + '). Other apps: Synq (lossless music player), SynqTag, Music Check, Better Scan. Site: %s/en/ in English, %s/ in Vietnamese (English pages under /en/, Vietnamese on the same path without it). Contact: %s.' % (SITE, SITE, seo.EMAIL), '',
         '## Kagezan: Samurai Parry', '']
    L += ['- ' + x for x in kz_facts()]
    L += ['', 'Official trailer: https://www.youtube.com/watch?v=%s' % seo.TRAILER_ID, 'YouTube channel: %s' % seo.YOUTUBE, 'Page: %s/en/kagezan (Vietnamese: %s/kagezan)' % (SITE, SITE), '',
          '### How it plays', '',
          '- **Perfect deflects.** Guard right as the blade lands and you take no hit while the enemy\'s posture fills. Break it and you finish them.',
          '- **Read the big attacks.** Jump the sweep, counter the thrust, dash out of the grab. Every boss has its own rhythm.',
          '- **Many weapons.** Katana, odachi, twin blades and more. Each one plays differently.', '',
          '### The story (spoiler-free)', '',
          'Feudal Japan. One moonless night the sky cracks open and violet light leaks down. The dead rise, and generals who carry a grudge trade their names for power. A masterless samurai who can\'t remember his own name follows the light, a faded red silk ribbon on his sword hilt that he never unties.', '',
          '- Part 1 (chapters 1 to 8): from a ruined mountain shrine to the burning capital.',
          '- Part 2 (chapters 9 to 15): the rift doesn\'t close. Kagezan steps through, into a world of things that never found rest. Part 2 ends open ("to be continued").', '',
          '### Chapters and bosses', '', '| Chapter | Place | Boss |', '|---|---|---|']
    places = {c: en for c, _, en in landing.PLACES}
    for ch, name, tv, te, lv, le in landing.BOSSES:
        boss = '%s, %s' % (name, te) if ch != 15 else '%s (final boss of part 2)' % landing.BOSS15_EN
        L.append('| %d | %s | %s |' % (ch, places[ch], boss))
    L += ['', '### Boss notes', '']
    L += ['- **%s (chapter %d, %s):** %s' % (name, ch, te, le) for ch, name, tv, te, lv, le in landing.BOSSES if ch != 15]
    L += ['', '### Questions players ask (from the Kagezan support page)', '']
    for q in hp.FAQ:
        L += ['**%s**' % plain(q[1]), plain(q[3]), '']
    L += ['## Kagezan news (full text)', '']
    for p in live:
        L += ['### %s' % p['meta']['title_en'], '', 'Published %s. %s/en/kagezan/news/%s' % (p['date'].isoformat(), SITE, p['slug']) + (' Video: https://youtu.be/%s' % p['meta']['youtube'] if p['meta'].get('youtube') else ''), '', p['en'].strip().replace('\n## ', '\n#### '), '']
    L += ['## Synq, SynqTag and Music Check', '']
    for path, name in (('/synq', 'Synq'), ('/synqtag', 'SynqTag'), ('/music-check', 'Music Check')):
        L += ['- **%s** (%s%s): %s' % (name, SITE, en(path), seo.PRODUCT_DESC[path])]
    L += ['', '## Better Scan', ''] + betterscan_links()
    L += ['', '## Synq guides', '']
    import build_pages
    for g in build_pages.read_guides():
        L.append('- [%s](%s%s): %s' % (plain(g['h_en']), SITE, en('/synq/guides/' + g['href'].rsplit('/', 1)[1]), plain(g['p_en'])))
    L.append('')
    return '\n'.join(L)


def build():
    pgs = pages()
    for name, body in (('sitemap.xml', sitemap(pgs)), ('robots.txt', robots()), ('llms.txt', llms(pgs)), ('llms-full.txt', llms_full(pgs))):
        open(os.path.join(PUB, name), 'w', encoding='utf-8').write(body)
    print('seo: sitemap %d urls, robots.txt, llms.txt, llms-full.txt' % len(pgs))
    return pgs


if __name__ == '__main__':
    build()
