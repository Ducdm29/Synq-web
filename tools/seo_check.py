#!/usr/bin/env python3
"""SEO gate for the static site.  python3 tools/seo_check.py   (exit 1 on any ERROR; WARN never fails)
   Checks: JSON-LD blocks parse and follow schema.org shapes, FAQPage only marks visible Q&A, head meta/canonical/OG/Twitter,
   sitemap (URLs resolve locally, live news only, real lastmod), robots.txt, llms.txt / llms-full.txt, banned words.
   Languages (tools/i18n.py): <html lang> per page, canonical = the page's own URL, hreflang vi/en/x-default reciprocal and
   self-referencing, sitemap xhtml:link = the HTML's hreflang, one language per split page, EN pages link EN pages,
   the VI/EN switch links = the hreflang pair, legacy store-linked pages stay bilingual on one URL."""
import glob, html, json, os, re, sys, datetime, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'kagezan'))
from preview import resolve, PUB
import seo, seo_build, i18n

SITE = seo.SITE
errors, warns = [], []
def err(m): errors.append(m)
def warn(m): warns.append(m)

# Words that must never appear in markup, meta, sitemap or llms files (rules: kagezan-marketing/references/rules.md).
BANNED = ['shadow blade', 'shadowblade', 'sekiro', 'elden ring', 'dark souls', 'ghost of tsushima', 'nioh', 'ronin: last samurai', 'hollow knight',
          'red ribbon means', 'release date:', 'releases on', 'launching on']
# 'part 3' / 'chapter 16' were banned until Part 3 shipped; 1.0.1 (chapters 16-20) went live 2026-12-04, so boss/mechanics
# copy may name them. Part 3 STORY stays out of all pages (review by hand, a word list cannot catch it).
KNOWN = {'Organization', 'WebSite', 'WebPage', 'BreadcrumbList', 'ListItem', 'ImageObject', 'ContactPoint', 'VideoGame', 'MobileApplication', 'SoftwareApplication',
         'VideoObject', 'Offer', 'BlogPosting', 'Blog', 'FAQPage', 'Question', 'Answer'}
REQUIRED = {'Organization': ['name', 'url'], 'WebSite': ['name', 'url'], 'BreadcrumbList': ['itemListElement'], 'ListItem': ['position', 'name', 'item'],
            'VideoGame': ['name', 'gamePlatform', 'applicationCategory', 'offers', 'publisher'], 'MobileApplication': ['name', 'operatingSystem', 'applicationCategory'],
            'SoftwareApplication': ['name', 'operatingSystem', 'applicationCategory'], 'VideoObject': ['name', 'description', 'thumbnailUrl'],
            'BlogPosting': ['headline', 'datePublished', 'author', 'publisher', 'image'], 'Blog': ['name'], 'FAQPage': ['mainEntity'],
            'Question': ['name', 'acceptedAnswer'], 'Answer': ['text'], 'Offer': ['price', 'priceCurrency'], 'WebPage': ['url']}
ISO = re.compile(r'^\d{4}-\d{2}-\d{2}([T ]\d{2}:\d{2}(:\d{2})?([+-]\d{2}:\d{2}|Z)?)?$')
STATIC_ROUTES = {'/robots.txt', '/sitemap.xml', '/llms.txt', '/llms-full.txt'}


def unstore(s):
    """The Play package id (com.dots111.shadowblade) is fixed by Google Play and cannot change: the exact store URLs are exempt
    from the banned-word scan. Any other occurrence still fails."""
    import common
    for u in (common.PLAY, common.APP_STORE):
        if u: s = s.replace(u, '').replace(u.replace('&', '&amp;'), '')
    return s


def text_of(s):
    s = re.sub(r'<!--.*?-->', ' ', s, flags=re.S); s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def local_ok(u, where):
    """an absolute URL on our own domain must resolve (file/redirect) locally"""
    if not u.startswith(SITE): return
    path = u[len(SITE):].split('#')[0].split('?')[0] or '/'
    if path in STATIC_ROUTES and os.path.isfile(os.path.join(PUB, path.lstrip('/'))): return
    if path == '/' or resolve(path)[0] != '404': return
    err('%s: %s does not resolve locally' % (where, u))


def walk(node, where, ctx):
    if isinstance(node, list):
        for x in node: walk(x, where, ctx)
        return
    if not isinstance(node, dict): return
    types = node.get('@type'); types = [types] if isinstance(types, str) else (types or [])
    ctx['types'].update(types)
    for t in types:
        if t not in KNOWN: err('%s: unknown @type %s' % (where, t))
        for k in REQUIRED.get(t, []):
            if k not in node: err('%s: %s missing "%s"' % (where, t, k))
    if 'VideoObject' in types and 'uploadDate' not in node: warn('%s: VideoObject "%s" has no uploadDate (needed for Google video rich results)' % (where, node.get('name')))
    for k, v in node.items():
        if k in ('datePublished', 'dateModified', 'uploadDate') and not ISO.match(str(v)): err('%s: %s "%s" is not ISO 8601' % (where, k, v))
        if k == 'uploadDate' and not re.search(r'T\d\d:\d\d(:\d\d)?([+-]\d\d:\d\d|Z)$', str(v)): err('%s: uploadDate "%s" needs a time and timezone' % (where, v))
        if isinstance(v, str) and v.startswith('http'): ctx['urls'].add(v)
        if k == '@id' and isinstance(v, str): ctx['ids'].add(v)
        walk(v, where, ctx)
    if 'BreadcrumbList' in types:
        pos = [i.get('position') for i in node['itemListElement']]
        if pos != list(range(1, len(pos) + 1)): err('%s: breadcrumb positions %s' % (where, pos))
    if 'BlogPosting' in types and 'dateModified' in node and 'datePublished' in node and node['dateModified'][:10] < node['datePublished'][:10]:
        err('%s: dateModified before datePublished' % where)


# Legacy store-linked and utility pages: one URL, both languages, JS toggle.
BILINGUAL = ['kagezan-privacy.html', 'kagezan-support.html', 'kagezan-terms.html', 'kagezan-delete-account.html', 'privacy.html', 'support.html',
             'terms.html', 'delete-account.html', 'synqtag-privacy.html', 'music-check-privacy.html', 'help.html', 'get.html', 'changelog.html',
             'khactinh-privacy.html', 'khactinh-support.html', 'khactinh-delete-account.html']
HREFLANG = re.compile(r'<link rel="alternate" hreflang="([^"]+)" href="([^"]+)" />')


def hreflangs(s):
    return HREFLANG.findall(s)


def file_of(u):
    """absolute URL on our site -> public/ file (or None)"""
    if not u.startswith(SITE): return None
    r = resolve(u[len(SITE):] or '/')
    return r[1] if r[0] == 'file' else None


def check_lang(rel, s, where, canon):
    lang = re.search(r'<html lang="([^"]+)"', s)
    lang = lang.group(1) if lang else None
    split = i18n.is_split_page(s)
    alts = hreflangs(s)
    if rel in BILINGUAL:
        if split or alts: err('%s: store-linked page must stay bilingual on one URL (no content-language / hreflang)' % where)
        if lang != 'en' or 'data-lang-block="vi"' not in s or '<button type="button" class="lang-btn"' not in s: err(where + ': bilingual page lost its toggle or blocks')
        return
    if not split:
        err('%s: page is neither split (content-language) nor a known bilingual page' % where); return
    h1 = len(re.findall(r'<h1\b', s))
    if h1 != 1: err('%s: %d <h1> tags (a split page has exactly one)' % (where, h1))
    want_lang = 'en' if rel.startswith('en/') else 'vi'
    if lang != want_lang: err('%s: <html lang="%s">, expected %s' % (where, lang, want_lang))
    cl = re.search(r'<meta http-equiv="content-language" content="([^"]+)"', s)
    if not cl or cl.group(1) != want_lang: err(where + ': content-language does not match')
    loc = re.search(r'<meta property="og:locale" content="([^"]+)"', s)
    if not loc or loc.group(1) != i18n.OG_LOCALE[want_lang]: err(where + ': og:locale does not match the language')
    other = 'vi' if want_lang == 'en' else 'en'
    if 'data-lang-block="%s"' % other in s: err('%s: still carries %s blocks' % (where, other))
    if "localStorage.getItem('synq-lang')" in s: err(where + ': split page still runs the JS language toggle')
    if re.search(r'"(?:Phát video / Play video|Mục lục / Contents)"', s): err(where + ': bilingual attribute left')
    sw = dict(re.findall(r'<a class="lang-btn" data-lang="(vi|en)" href="([^"]+)"', s))
    if set(sw) != {'vi', 'en'}: err(where + ': VI/EN switch links missing'); sw = {}
    for code, path in sw.items():
        if resolve(path)[0] != 'file': err('%s: language switch %s -> %s does not resolve' % (where, code, path))
    vi_url = SITE + i18n.vi_path(seo_build.url_of(rel))
    if vi_url in (SITE + '/en/',): vi_url = SITE + '/'
    if not alts:                                     # a page that exists in one language only
        if want_lang != 'vi' or i18n.vi_path(seo_build.url_of(rel)) not in i18n.VI_ONLY: err(where + ': no hreflang on a split page')
        if sw.get('vi') and SITE + sw['vi'] != canon: err(where + ': VI switch is not the page itself')
        return
    codes = [c for c, _ in alts]
    if sorted(codes) != ['en', 'vi', 'x-default']: err('%s: hreflang set %s (want vi, en, x-default once each)' % (where, codes)); return
    A = dict(alts)
    if A[want_lang] != canon: err('%s: hreflang %s (%s) is not the canonical %s (no self reference)' % (where, want_lang, A[want_lang], canon))
    if A['x-default'] != A['vi']: err(where + ': x-default must be the Vietnamese URL')
    if A['en'] != SITE + i18n.en_path(i18n.vi_path(A['vi'][len(SITE):])): err(where + ': en/vi pair is not /en + vi path')
    for code, u in A.items():
        if not u.startswith(SITE + '/'): err('%s: hreflang %s not absolute on %s' % (where, code, SITE))
    for code in ('vi', 'en'):
        if sw and SITE + sw[code] != A[code]: err('%s: switch %s -> %s differs from hreflang %s' % (where, code, sw[code], A[code]))
        tf = file_of(A[code])
        if not tf: err('%s: hreflang %s target %s does not resolve' % (where, code, A[code])); continue
        t = open(tf, encoding='utf-8').read()
        tc = re.search(r'<link rel="canonical" href="(.*?)" />', t)
        if not tc or tc.group(1) != A[code]: err('%s: hreflang %s target canonical is %s' % (where, code, tc.group(1) if tc else None))
        tl = re.search(r'<html lang="([^"]+)"', t)
        if not tl or tl.group(1) != code: err('%s: hreflang %s target has lang %s' % (where, code, tl.group(1) if tl else None))
        if sorted(hreflangs(t)) != sorted(alts): err('%s: hreflang not reciprocal with %s' % (where, A[code]))
    # internal links stay in the page language (the switch and the hint are the only way across)
    body = re.sub(r'<a class="lang-btn"[^>]*>', '', s)
    for h in re.findall(r'\shref="(/[^"#?]*)', body):
        if want_lang == 'en' and not h.startswith('/en') and i18n.is_split(h): err('%s: English page links the Vietnamese page %s' % (where, h))
        if want_lang == 'vi' and (h == '/en' or h.startswith('/en/')): err('%s: Vietnamese page links the English page %s' % (where, h))


def check_page(f):
    rel = os.path.relpath(f, PUB); s = open(f, encoding='utf-8').read(); where = rel
    title = re.search(r'<title>(.*?)</title>', s, re.S); desc = re.search(r'<meta name="description" content="(.*?)" />', s, re.S)
    if not title or not title.group(1).strip(): err(where + ': no <title>')
    if not desc or not desc.group(1).strip(): err(where + ': no meta description')
    if rel == '404.html':
        if 'noindex' not in s: err('404.html must be noindex')
        return
    canon = re.search(r'<link rel="canonical" href="(.*?)" />', s)
    if not canon: err(where + ': no canonical'); return
    url = seo_build.url_of(rel)
    want = SITE + url
    if canon.group(1) != want: err('%s: canonical %s, expected %s' % (where, canon.group(1), want))
    check_lang(rel, s, where, want)
    for prop in ('og:title', 'og:description', 'og:image', 'og:url', 'og:type', 'twitter:title', 'twitter:description', 'twitter:image', 'twitter:card'):
        if not re.search(r'<meta (?:property|name)="%s" content="[^"]+"' % re.escape(prop), s): err('%s: missing %s' % (where, prop))
    m = re.search(r'property="og:image" content="(.*?)"', s)
    if m and m.group(1).startswith(SITE):
        if not os.path.isfile(os.path.join(PUB, m.group(1)[len(SITE):].lstrip('/'))): err('%s: og:image file missing %s' % (where, m.group(1)))
    if title and desc:
        if len(html.unescape(desc.group(1))) > 320: warn('%s: description %d chars' % (where, len(html.unescape(desc.group(1)))))
    blocks = re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', s, re.S)
    if len(blocks) != 1: err('%s: %d JSON-LD blocks (expected 1)' % (where, len(blocks))); return
    try: data = json.loads(blocks[0])
    except Exception as e: err('%s: JSON-LD does not parse: %s' % (where, e)); return
    if data.get('@context') != 'https://schema.org': err(where + ': @context')
    ctx = {'urls': set(), 'ids': set(), 'types': set()}
    walk(data.get('@graph', []), where, ctx)
    types = ctx['types']
    for need in ('Organization', 'WebSite'):
        if need not in types: err('%s: no %s' % (where, need))
    for u in ctx['urls']: local_ok(u, where)
    for n in data['@graph']:
        if n.get('@type') == 'BreadcrumbList' and n['itemListElement'][-1]['item'] != want: err('%s: breadcrumb ends at %s' % (where, n['itemListElement'][-1]['item']))
        if n.get('@type') == 'FAQPage':
            vis = text_of(s)
            for q in n['mainEntity']:
                if q['name'] not in vis or q['acceptedAnswer']['text'][:80] not in vis: err('%s: FAQ "%s" not visible on the page' % (where, q['name'][:50]))
    page_lang = 'en' if rel.startswith('en/') else 'vi'
    if i18n.is_split_page(s):
        for n in data['@graph']:
            ty = n['@type'] if isinstance(n['@type'], list) else [n['@type']]
            if set(ty) & {'WebPage', 'BlogPosting', 'Blog', 'FAQPage'} and n.get('inLanguage') != page_lang:
                err('%s: %s inLanguage %s, expected %s' % (where, ty[0], n.get('inLanguage'), page_lang))
    if rel in ('kagezan.html', 'en/kagezan.html'):
        g = [n for n in data['@graph'] if 'VideoGame' in (n['@type'] if isinstance(n['@type'], list) else [n['@type']])]
        if not g: err(where + ': no VideoGame'); return
        g = g[0]; import common
        if g['@id'] != SITE + '/kagezan#game': err(where + ': VideoGame @id must be the same on both languages')
        if g['name'] != 'Kagezan' or g['alternateName'] != 'Kagezan: Samurai Parry': err('kagezan.html: names')
        if g['offers']['price'] != '0': err('kagezan.html: price')
        if 'MobileApplication' not in g['@type'] or g['gamePlatform'] != ['iOS', 'Android'] or g['applicationCategory'] != 'GameApplication': err('kagezan.html: platform/category')
        if seo.TRAILER_ID not in g['trailer']['url']: err('kagezan.html: trailer')
        for st in (common.APP_STORE, common.PLAY):
            if st and st not in g.get('sameAs', []): err('kagezan.html: store URL %s not in sameAs' % st)
        if not (common.APP_STORE or common.PLAY) and 'sameAs' in g: err('kagezan.html: sameAs present while store URLs are empty')
        if 'kz-glance' not in s: err('kagezan.html: no at-a-glance block')
    if rel.startswith(('kagezan/news/', 'en/kagezan/news/')):
        if 'BlogPosting' not in types: err(where + ': no BlogPosting')
        if re.search(r'data-yt="([^"]+)"', s) and 'VideoObject' not in types: err(where + ': video without VideoObject')
    low = unstore(blocks[0] + ' ' + ' '.join(re.findall(r'<meta [^>]*content="([^"]*)"', s)) + ' ' + (title.group(1) if title else '')).lower()
    if i18n.is_split_page(s) and ('shadowblade' in unstore(text_of(s)).lower() or 'shadow blade' in text_of(s).lower()): err(where + ': banned name in visible text')
    for w in BANNED:
        if w in low: err('%s: banned phrase "%s" in markup/meta' % (where, w))


def check_sitemap(pages):
    p = os.path.join(PUB, 'sitemap.xml')
    if not os.path.isfile(p): err('sitemap.xml missing'); return
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9', 'x': 'http://www.w3.org/1999/xhtml'}
    root = ET.parse(p).getroot(); locs = []
    for u in root.findall('s:url', ns):
        loc = u.find('s:loc', ns).text; lm = u.find('s:lastmod', ns)
        locs.append(loc)
        xl = sorted((x.get('hreflang'), x.get('href')) for x in u.findall('x:link', ns))
        tf = file_of(loc)
        if tf and xl != sorted(hreflangs(open(tf, encoding='utf-8').read())): err('sitemap: xhtml:link alternates of %s differ from its HTML hreflang' % loc)
        if not loc.startswith(SITE + '/') and loc != SITE: err('sitemap: foreign URL ' + loc); continue
        path = loc[len(SITE):] or '/'
        if path != '/' and resolve(path)[0] != 'file': err('sitemap: %s does not resolve to a file (%s)' % (loc, resolve(path)[0]))
        if lm is None or not re.match(r'^\d{4}-\d{2}-\d{2}$', lm.text or ''): err('sitemap: bad lastmod for ' + loc)
        elif datetime.date.fromisoformat(lm.text) > datetime.date.today(): err('sitemap: future lastmod for ' + loc)
        for w in BANNED:
            if w in loc.lower(): err('sitemap: banned word in ' + loc)
    if len(locs) != len(set(locs)): err('sitemap: duplicate URLs')
    want = {SITE + (u if u != '/' else '/') for u, _, _ in pages}
    if set(locs) != want: err('sitemap out of date: missing %s, extra %s (run tools/seo_build.py)' % (sorted(want - set(locs))[:3], sorted(set(locs) - want)[:3]))
    import news
    live = {p['slug'] for p in news.live()}
    for p in news.load():
        for pre, d in (('', ''), ('/en', 'en')):
            u = '%s%s/kagezan/news/%s' % (SITE, pre, p['slug'])
            if p['slug'] in live and u not in locs: err('sitemap: live post missing ' + u)
            if p['slug'] not in live:
                if u in locs: err('sitemap: GATED post listed ' + u)
                if os.path.isfile(os.path.join(PUB, d, 'kagezan', 'news', p['slug'] + '.html')): err('GATED post has a built page: %s%s' % (pre, p['slug']))
    for must in ('/', '/kagezan', '/kagezan/news', '/synq', '/synqtag', '/music-check', '/en/', '/en/kagezan', '/en/kagezan/news', '/en/synq', '/en/synqtag', '/en/music-check'):
        if SITE + must not in locs and not (must == '/' and SITE + '/' in locs): err('sitemap: missing ' + must)
    for path in i18n.BETTERSCAN_PATHS:
        for lang in i18n.LANGS:
            route = i18n.path_for(path, lang)
            if SITE + route not in locs: err('sitemap: missing ' + route)
    for bad in ('/404', '/s', '/admin/share', '/s.html'):
        if SITE + bad in locs: err('sitemap lists non-public page ' + bad)
    return len(locs)


def check_robots():
    p = os.path.join(PUB, 'robots.txt')
    if not os.path.isfile(p): err('robots.txt missing'); return
    s = open(p).read()
    groups, cur = [], None
    for line in s.splitlines():
        line = line.split('#')[0].strip()
        if not line: cur = None; continue
        k, _, v = line.partition(':'); k = k.strip().lower(); v = v.strip()
        if k == 'user-agent':
            if cur is None or cur['rules']: cur = {'agents': [], 'rules': []}; groups.append(cur)
            cur['agents'].append(v)
        elif cur is not None and k in ('allow', 'disallow'): cur['rules'].append((k, v))
    by = {a.lower(): g for g in groups for a in g['agents']}
    for a in ['*'] + seo_build.AI_BOTS:
        g = by.get(a.lower())
        if not g: err('robots: no group for ' + a); continue
        if ('allow', '/') not in g['rules']: err('robots: %s lacks Allow: /' % a)
        if ('disallow', '/admin') not in g['rules']: err('robots: %s lacks Disallow: /admin' % a)
        if ('disallow', '/') in g['rules']: err('robots: %s blocked' % a)
    if 'sitemap: %s/sitemap.xml' % SITE.lower() not in s.lower(): err('robots: Sitemap line missing')


def check_llms():
    for name, need in (('llms.txt', 600), ('llms-full.txt', 3000)):
        p = os.path.join(PUB, name)
        if not os.path.isfile(p): err(name + ' missing'); continue
        s = open(p, encoding='utf-8').read()
        if not s.startswith('# '): err(name + ': must start with an H1')
        if len(s) < need: err(name + ' suspiciously short')
        if '\n> ' not in s: err(name + ': no blockquote summary')
        low = unstore(s).lower()
        for w in BANNED:
            if w in low: err('%s: banned phrase "%s"' % (name, w))
        if re.search(r'\b(20\d\d-\d\d-\d\d|\d{1,2}/\d{1,2}/20\d\d)\b.{0,40}(release|launch|ra mắt)', s, re.I): err(name + ': looks like a release date')
        for u in set(re.findall(r'\]\((https://[^)\s]+)\)', s)): local_ok(u, name)
        if name == 'llms.txt':
            for need_s in ('Kagezan', 'iOS and Android', 'free to play', '20 chapters', 'katana, odachi, twin blades', 'youtube.com/@tastreamer2766'):
                if need_s not in s: err('llms.txt: missing "%s"' % need_s)
            import news
            for p_ in news.load():
                if p_['slug'] not in {x['slug'] for x in news.live()} and p_['slug'] in s: err('llms.txt: gated post %s listed' % p_['slug'])
        else:
            import news
            for p_ in news.load():
                if p_['slug'] not in {x['slug'] for x in news.live()} and (p_['meta']['title_en'] in s): err('llms-full.txt: gated post text %s' % p_['slug'])


def main():
    pages = seo_build.pages()
    files = [f for f in sorted(glob.glob(PUB + '/**/*.html', recursive=True)) if os.path.relpath(f, PUB) not in ('s.html',) and not os.path.relpath(f, PUB).startswith('admin/')]
    for f in files: check_page(f)
    n = check_sitemap(pages); check_robots(); check_llms()
    for sf in ('robots.txt', 'sitemap.xml', 'llms.txt', 'llms-full.txt'):
        if resolve('/' + sf)[0] != 'file': err('/%s is not served at the root' % sf)
    keys = [f for f in os.listdir(PUB) if re.fullmatch(r'[0-9a-f]{32}\.txt', f)]
    if len(keys) != 1 or open(os.path.join(PUB, keys[0])).read().strip() != keys[0][:-4]: err('IndexNow: need exactly one public/<key>.txt holding its own key')
    print('pages checked: %d | sitemap urls: %s' % (len(files), n))
    for w in warns: print('WARN ', w)
    for e in errors: print('ERROR', e)
    print('seo_check: %d error(s), %d warning(s)' % (len(errors), len(warns)))
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
