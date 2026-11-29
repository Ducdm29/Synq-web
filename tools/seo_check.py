#!/usr/bin/env python3
"""SEO gate for the static site.  python3 tools/seo_check.py   (exit 1 on any ERROR; WARN never fails)
   Checks: JSON-LD blocks parse and follow schema.org shapes, FAQPage only marks visible Q&A, head meta/canonical/OG/Twitter,
   sitemap (URLs resolve locally, live news only, real lastmod), robots.txt, llms.txt / llms-full.txt, banned words."""
import glob, html, json, os, re, sys, datetime, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'kagezan'))
from preview import resolve, PUB
import seo, seo_build

SITE = seo.SITE
errors, warns = [], []
def err(m): errors.append(m)
def warn(m): warns.append(m)

# Words that must never appear in markup, meta, sitemap or llms files (rules: kagezan-marketing/references/rules.md).
BANNED = ['shadow blade', 'shadowblade', 'sekiro', 'elden ring', 'dark souls', 'ghost of tsushima', 'nioh', 'ronin: last samurai', 'hollow knight',
          'red ribbon means', 'part 3', 'chapter 16', 'release date:', 'releases on', 'launching on']
KNOWN = {'Organization', 'WebSite', 'WebPage', 'BreadcrumbList', 'ListItem', 'ImageObject', 'ContactPoint', 'VideoGame', 'MobileApplication', 'SoftwareApplication',
         'VideoObject', 'Offer', 'BlogPosting', 'Blog', 'FAQPage', 'Question', 'Answer'}
REQUIRED = {'Organization': ['name', 'url'], 'WebSite': ['name', 'url'], 'BreadcrumbList': ['itemListElement'], 'ListItem': ['position', 'name', 'item'],
            'VideoGame': ['name', 'gamePlatform', 'applicationCategory', 'offers', 'publisher'], 'MobileApplication': ['name', 'operatingSystem', 'applicationCategory'],
            'SoftwareApplication': ['name', 'operatingSystem', 'applicationCategory'], 'VideoObject': ['name', 'description', 'thumbnailUrl'],
            'BlogPosting': ['headline', 'datePublished', 'author', 'publisher', 'image'], 'Blog': ['name'], 'FAQPage': ['mainEntity'],
            'Question': ['name', 'acceptedAnswer'], 'Answer': ['text'], 'Offer': ['price', 'priceCurrency'], 'WebPage': ['url']}
ISO = re.compile(r'^\d{4}-\d{2}-\d{2}([T ]\d{2}:\d{2}(:\d{2})?([+-]\d{2}:\d{2}|Z)?)?$')
STATIC_ROUTES = {'/robots.txt', '/sitemap.xml', '/llms.txt', '/llms-full.txt'}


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
        if isinstance(v, str) and v.startswith('http'): ctx['urls'].add(v)
        if k == '@id' and isinstance(v, str): ctx['ids'].add(v)
        walk(v, where, ctx)
    if 'BreadcrumbList' in types:
        pos = [i.get('position') for i in node['itemListElement']]
        if pos != list(range(1, len(pos) + 1)): err('%s: breadcrumb positions %s' % (where, pos))
    if 'BlogPosting' in types and 'dateModified' in node and 'datePublished' in node and node['dateModified'][:10] < node['datePublished'][:10]:
        err('%s: dateModified before datePublished' % where)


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
    if rel == 'kagezan.html':
        g = [n for n in data['@graph'] if 'VideoGame' in (n['@type'] if isinstance(n['@type'], list) else [n['@type']])]
        if not g: err('kagezan.html: no VideoGame'); return
        g = g[0]; import common
        if g['name'] != 'Kagezan' or g['alternateName'] != 'Kagezan: Samurai Parry': err('kagezan.html: names')
        if g['offers']['price'] != '0': err('kagezan.html: price')
        if 'MobileApplication' not in g['@type'] or g['gamePlatform'] != ['iOS', 'Android'] or g['applicationCategory'] != 'GameApplication': err('kagezan.html: platform/category')
        if seo.TRAILER_ID not in g['trailer']['url']: err('kagezan.html: trailer')
        for st in (common.APP_STORE, common.PLAY):
            if st and st not in g.get('sameAs', []): err('kagezan.html: store URL %s not in sameAs' % st)
        if not (common.APP_STORE or common.PLAY) and 'sameAs' in g: err('kagezan.html: sameAs present while store URLs are empty')
        if 'kz-glance' not in s: err('kagezan.html: no at-a-glance block')
    if rel.startswith('kagezan/news/'):
        if 'BlogPosting' not in types: err(where + ': no BlogPosting')
        if re.search(r'data-yt="([^"]+)"', s) and 'VideoObject' not in types: err(where + ': video without VideoObject')
    low = (blocks[0] + ' ' + ' '.join(re.findall(r'<meta [^>]*content="([^"]*)"', s)) + ' ' + (title.group(1) if title else '')).lower()
    for w in BANNED:
        if w in low: err('%s: banned phrase "%s" in markup/meta' % (where, w))


def check_sitemap(pages):
    p = os.path.join(PUB, 'sitemap.xml')
    if not os.path.isfile(p): err('sitemap.xml missing'); return
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    root = ET.parse(p).getroot(); locs = []
    for u in root.findall('s:url', ns):
        loc = u.find('s:loc', ns).text; lm = u.find('s:lastmod', ns)
        locs.append(loc)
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
        u = '%s/kagezan/news/%s' % (SITE, p['slug'])
        if p['slug'] in live and u not in locs: err('sitemap: live post missing ' + u)
        if p['slug'] not in live:
            if u in locs: err('sitemap: GATED post listed ' + u)
            if os.path.isfile(os.path.join(PUB, 'kagezan', 'news', p['slug'] + '.html')): err('GATED post has a built page: ' + p['slug'])
    for must in ('/', '/kagezan', '/kagezan/news', '/synq', '/synqtag', '/music-check'):
        if SITE + must not in locs and not (must == '/' and SITE + '/' in locs): err('sitemap: missing ' + must)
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
        low = s.lower()
        for w in BANNED:
            if w in low: err('%s: banned phrase "%s"' % (name, w))
        if re.search(r'\b(20\d\d-\d\d-\d\d|\d{1,2}/\d{1,2}/20\d\d)\b.{0,40}(release|launch|ra mắt)', s, re.I): err(name + ': looks like a release date')
        for u in set(re.findall(r'\]\((https://[^)\s]+)\)', s)): local_ok(u, name)
        if name == 'llms.txt':
            for need_s in ('Kagezan', 'iOS and Android', 'free to play', '15 chapters', 'katana, odachi, twin blades', 'youtube.com/@tastreamer2766'):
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
    print('pages checked: %d | sitemap urls: %s' % (len(files), n))
    for w in warns: print('WARN ', w)
    for e in errors: print('ERROR', e)
    print('seo_check: %d error(s), %d warning(s)' % (len(errors), len(warns)))
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
