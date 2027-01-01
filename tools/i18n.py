"""Separate language URLs for localized pages.

Vietnamese stays on the existing URLs (lang="vi"), English lives under /en/... (lang="en"). Every split page carries a self canonical,
hreflang vi + en + x-default (x-default = the Vietnamese URL), og:locale and og:locale:alternate.

The generators keep writing their usual bilingual markup (data-lang-block="vi"/"en" pairs, the `t()` helper). localize() turns that
into one language: it drops the other language's blocks, picks one side of the few bilingual attributes ("Phát video / Play video")
and, on English pages, points internal links at the English URLs.

NOT split (store-linked or utility pages keep their URL, their bilingual toggle and their text):
  /kagezan-privacy /kagezan-support /kagezan-terms /kagezan-delete-account /privacy /support /terms /delete-account
  /khactinh-privacy /khactinh-support /khactinh-delete-account /synqtag-privacy /music-check-privacy /help /get /changelog /s /admin /404
"""
import os, re

LANGS = ('vi', 'en')
OG_LOCALE = {'vi': 'vi_VN', 'en': 'en_US'}

# Vietnamese paths that have an English twin under /en.
BETTERSCAN_PATHS = ('/betterscan', '/betterscan-privacy', '/betterscan-terms', '/betterscan-support')
BETTERSTORAGE_PATHS = ('/betterstorage', '/betterstorage-privacy', '/betterstorage-terms', '/betterstorage-support')
SPLIT = {'/', '/kagezan', '/kagezan/news', '/synq', '/synq/guides', '/synqtag', '/music-check', '/khactinh', *BETTERSCAN_PATHS, *BETTERSTORAGE_PATHS}
SPLIT_PREFIX = ('/kagezan/news/', '/synq/guides/')
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def _vi_only():
    """Pages that exist in Vietnamese only: a Synq guide whose source has no English block (same rule as guides.parse)."""
    d = os.path.join(ROOT, 'content', 'synq', 'guides')
    out = set()
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if f.endswith('.html') and '<div data-lang-block="vi">' not in open(os.path.join(d, f), encoding='utf-8').read():
            out.add('/synq/guides/' + f[:-5])
    return out


VI_ONLY = _vi_only()


def en_path(vi):
    return '/en/' if vi == '/' else '/en' + vi


def vi_path(path):
    """any URL path -> the Vietnamese path of its page (identity for VI paths)."""
    if path in ('/en', '/en/'): return '/'
    return path[3:] if path.startswith('/en/') else path


def is_split(vi):
    if vi in VI_ONLY: return False
    return vi in SPLIT or (vi.startswith(SPLIT_PREFIX) and len(vi) > max(len(p) for p in SPLIT_PREFIX if vi.startswith(p)))


def path_for(vi, lang):
    return en_path(vi) if lang == 'en' else vi


def out_rel(rel_vi, lang):
    """public/ file of a page: the English copy mirrors the Vietnamese file under en/ (index.html -> en/index.html)."""
    return rel_vi if lang == 'vi' else 'en/' + rel_vi


def pick(v, lang):
    """(vi, en) pair -> one side; a plain string is used for both."""
    if isinstance(v, (tuple, list)):
        return v[0] if lang == 'vi' else v[1]
    return v


# ---------------------------------------------------------------- one language out of the bilingual markup
VOID = {'img', 'source', 'br', 'input', 'meta', 'link', 'hr', 'wbr', 'track', 'col', 'area', 'embed'}
OPEN = re.compile(r'<([a-zA-Z][a-zA-Z0-9]*)\b[^>]*?\sdata-lang-block="(vi|en)"[^>]*>')


def strip(s, lang):
    """Remove every element marked data-lang-block="<other language>" (with its content). Kept blocks keep their attribute:
    the page's <html lang> matches them, so chrome.css shows them."""
    other = 'en' if lang == 'vi' else 'vi'
    out, pos = [], 0
    while True:
        m = OPEN.search(s, pos)
        if not m: out.append(s[pos:]); break
        if m.group(2) != other:
            out.append(s[pos:m.end()]); pos = m.end(); continue
        out.append(s[pos:m.start()])
        tag = m.group(1).lower()
        if tag in VOID or m.group(0).endswith('/>'):
            pos = m.end(); continue
        tok = re.compile(r'<(/?)%s\b[^>]*?(/?)>' % tag, re.I)
        depth, p = 1, m.end()
        while depth:
            t = tok.search(s, p)
            if not t: raise ValueError('unclosed <%s data-lang-block="%s"> near: %s' % (tag, other, s[m.start():m.start() + 120]))
            if t.group(1): depth -= 1
            elif not t.group(2): depth += 1
            p = t.end()
        pos = p
    return ''.join(out)


# Attributes that carry both languages in one string.
BI_ATTR = ['Phát video / Play video', 'Gạt đòn / Parrying', 'Đòn hiểm / Perilous attacks', 'Vũ khí / Weapons',
           'Mục lục / Contents', 'Liên kết tới mục này / Link to this section', 'Liên kết tới câu hỏi này / Link to this question',
           'Liên kết / Links']


def attrs(s, lang):
    for pair in BI_ATTR:
        vi, en = pair.split(' / ', 1)
        s = s.replace('"%s"' % pair, '"%s"' % (vi if lang == 'vi' else en))
    return s


LINK = re.compile(r'(\shref=")(/[^"#?]*)([#?][^"]*)?(")')
DATA_POST = re.compile(r'("post": ")(/[^"]+)(")')


def en_links(s):
    """English page: internal links to split pages go to their English twin. Store-linked pages keep their single URL."""
    def sub(m):
        p = m.group(2)
        if p.startswith('/en/') or p == '/en' or not is_split(p): return m.group(0)
        return m.group(1) + en_path(p) + (m.group(3) or '') + m.group(4)
    s = LINK.sub(sub, s)
    return DATA_POST.sub(lambda m: m.group(1) + (en_path(m.group(2)) if is_split(m.group(2)) else m.group(2)) + m.group(3), s)


def localize(page, lang):
    """A full bilingual page (or a header/footer fragment) -> one language. The language switch links are written
    already resolved by chrome.header(), with data-keep, so en_links() leaves them alone."""
    s = attrs(strip(page, lang), lang)
    if lang == 'en':
        keep = {}
        def hold(m):
            keep[str(len(keep))] = m.group(0); return '\x00%d\x00' % (len(keep) - 1)
        s = re.sub(r'<a class="lang-btn"[^>]*>', hold, s)
        s = en_links(s)
        s = re.sub(r'\x00(\d+)\x00', lambda m: keep[m.group(1)], s)
    return s


def write(pub, rel_vi, lang, page):
    rel = out_rel(rel_vi, lang)
    f = os.path.join(pub, rel)
    os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, 'w', encoding='utf-8').write(rechrome(page, rel))
    return rel


# ---------------------------------------------------------------- shared header / footer on split pages
def is_split_page(s):
    """split pages carry <meta http-equiv="content-language"> (build_pages.head with lang=...); the bilingual pages do not."""
    return '<meta http-equiv="content-language"' in s


def page_lang(s):
    return re.search(r'<html lang="(vi|en)"', s).group(1)


def switch_targets(s, rel):
    """(vi_path, en_path) for the language links: the page's own hreflang pair, or for a Vietnamese-only page its section's
    English index (e.g. /en/synq/guides)."""
    from seo import SITE
    vi = re.search(r'<link rel="alternate" hreflang="vi" href="%s([^"]*)"' % re.escape(SITE), s)
    en = re.search(r'<link rel="alternate" hreflang="en" href="%s([^"]*)"' % re.escape(SITE), s)
    if vi and en: return vi.group(1), en.group(1)
    me = re.search(r'<link rel="canonical" href="%s([^"]*)"' % re.escape(SITE), s).group(1)
    up = me
    while up != '/' and not is_split(up): up = up.rsplit('/', 1)[0] or '/'
    return me, en_path(up)


def rechrome(s, rel):
    """(Re)write the header/footer of a split page in its language, then localize the page (idempotent)."""
    from chrome import header, footer, active_for
    lang = page_lang(s)
    vi, en = switch_targets(s, rel)
    m = re.search(r'class="sq-header" data-theme="(\w+)"', s)
    theme = m.group(1) if m else 'light'
    rel_vi = rel[3:] if rel.startswith('en/') else rel
    h, f = header(theme, active_for(rel_vi), lang, vi, en), footer(theme)
    s = re.sub(r'<!--sq:header-->.*?<!--/sq:header-->', lambda _: h, s, flags=re.S)
    s = re.sub(r'<!--sq:footer-->.*?<!--/sq:footer-->', lambda _: f, s, flags=re.S)
    return localize(s, lang)
