"""Synq guides: content/synq/guides/<slug>.html (the original articles, text and figures untouched) -> public/synq/guides/<slug>.html
on the shared article template, with contents, three related guides and a way back. The index card data (tags, summaries) is tools/guides.src.html."""
import os, re, html, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from build_pages import t, read_guides
import i18n
from seo import plain

SRC = os.path.join(ROOT, 'content', 'synq', 'guides')
OUT = os.path.join(ROOT, 'public', 'synq', 'guides')


def inner_div(s, start_idx):
    """inner HTML of the <div> that opens at start_idx (depth counting)."""
    m = re.compile(r'<div\b|</div>')
    depth = 0; first_end = None
    for mm in m.finditer(s, start_idx):
        if mm.group(0) == '</div>':
            depth -= 1
            if depth == 0: return s[first_end:mm.start()]
        else:
            depth += 1
            if first_end is None: first_end = s.index('>', mm.start()) + 1
    raise ValueError('unclosed div')


def parse(slug):
    s = open(os.path.join(SRC, slug + '.html'), encoding='utf-8').read()
    meta = dict(title=re.search(r'<title>(.*?)</title>', s, re.S).group(1), desc=re.search(r'<meta name="description" content="(.*?)" />', s, re.S).group(1))
    out = {}
    mono = '<div data-lang-block="vi">' not in s
    for lang in (('vi',) if mono else ('vi', 'en')):
        if mono:
            block = s[s.index('<main'):s.index('</main>')]
        else:
            block = inner_div(s, s.index('<div data-lang-block="%s">' % lang))
        j = block.index('<div class="page-hero">'); hero = inner_div(block, j)
        k = block.index('<div class="prose">'); prose = inner_div(block, k)
        eyebrow = re.search(r'<span class="eyebrow">(.*?)</span>', hero, re.S).group(1)
        h1 = re.search(r'<h1>(.*?)</h1>', hero, re.S).group(1)
        sub = re.search(r'<p class="subtitle">(.*?)</p>', hero, re.S).group(1)
        spans = re.findall(r'<span>(.*?)</span>', re.search(r'<div class="article-meta">(.*?)</div>', hero, re.S).group(1), re.S)
        hs = re.search(r'<div class="store-btns hero-store">.*?</a>\s*</div>', hero, re.S)
        if hs: prose = hs.group(0) + '\n' + prose
        meta_line = ' · '.join([eyebrow] + [x for x in spans if x != '·'])
        out[lang] = dict(h1=h1, sub=sub, meta=meta_line, prose=prose, eyebrow=eyebrow)
    if mono: out['en'] = None
    meta.update(out)
    return meta


def with_ids(prose, lang):
    """Give every h2 an id (same slug in both languages; the English page copy gets a suffix) and return (prose, [(id, text)])."""
    items = []
    def sub(m):
        n = len(items) + 1
        sid = 's%d' % n if lang == 'vi' else 's%d-en' % n
        items.append((sid, m.group(1)))
        return '<h2 id="%s">%s</h2>' % (sid, m.group(1))
    prose = prose.replace('<h4', '<h3').replace('</h4>', '</h3>')       # no skipped heading level (h2 > h4)
    return re.sub(r'<h2>(.*?)</h2>', sub, prose, flags=re.S), items


def related_for(slug, cards, n=3):
    order = [c['href'].rsplit('/', 1)[1] for c in cards]
    me = cards[order.index(slug)]
    cat = lambda c: re.split(r'\s*·\s*', c['tag_en'])[-1].strip()
    same = [c for c in cards if c is not me and cat(c) == cat(me)]
    rest = [cards[(order.index(slug) + k) % len(cards)] for k in range(1, len(cards))]
    pick = []
    for c in same + rest:
        if c is not me and c not in pick: pick.append(c)
        if len(pick) == n: break
    return pick


def build():
    from templates import article_page, badge_store_btns
    cards = read_guides()
    os.makedirs(OUT, exist_ok=True)
    count = 0
    for f in sorted(os.listdir(SRC)):
        slug = f[:-5]
        g = parse(slug)
        mono = g['en'] is None
        pv, tv = with_ids(g['vi']['prose'], 'vi')
        if mono: pe, te = None, tv
        else: pe, te = with_ids(g['en']['prose'], 'en')
        assert len(tv) == len(te), (slug, len(tv), len(te))
        toc = [(tv[i][0], re.sub(r'<[^>]+>', '', tv[i][1]), (te[i][0] if not mono else tv[i][0]), re.sub(r'<[^>]+>', '', te[i][1])) for i in range(len(tv))] if len(tv) >= 6 else None
        rel = [('/synq/guides/' + c['href'].rsplit('/', 1)[1], (c['tag_vi'], c['tag_en']), (c['h_vi'], c['h_en'])) for c in related_for(slug, cards)]
        card = cards[[c['href'].rsplit('/', 1)[1] for c in cards].index(slug)]
        # Vietnamese title/description: the article's own; English: its English headline and the English index-card summary.
        title = g['title'] if mono else (g['title'], html.escape(plain(g['en']['h1']), quote=False))
        desc = g['desc'] if mono else (g['desc'], html.escape(plain(card['p_en']), quote=True))
        for lang in (('vi',) if mono else i18n.LANGS):
            page = article_page('synq/guides/' + slug, title, desc, 'synq',
                                [('/synq', 'Synq', 'Synq'), ('/synq/guides', 'Bài viết', 'Guides')], (g['vi']['meta'], g['en']['meta'] if not mono else g['vi']['meta']),
                                (g['vi']['h1'], g['en']['h1'] if not mono else None), (pv, pe), summary=(g['vi']['sub'], g['en']['sub'] if not mono else None), mono=mono, toc=toc, related=rel,
                                back=[('/synq/guides', '← Tất cả bài viết', '← All articles')], og='/store/Synq_play_feature_1024x500.png', lang=lang)
            i18n.write(os.path.join(ROOT, 'public'), 'synq/guides/%s.html' % slug, lang, badge_store_btns(page))
        count += 1
    return count
