"""Shared page templates for synqstudio.cloud. Every page of the site is built from these, with studio.css only.

  legal_page   long text (privacy, terms, delete-account): header, sticky contents, anchors, numbered sections, contact block
  faq_page     support / FAQ: search, groups, accordion, deep links
  article_page article / news post / guide: crumb, date, title, optional media or contents, prose, related, back link
  product_page product landing: hero (phones), feature rows, optional extra sections, call to action
  store_buttons, pill: buttons, status pills, store badges
Markup lives here, copy lives with the page that uses it. Language is always data-lang-block spans (chrome.js switches them).
"""
import os, re, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chrome import header, footer
import seo
from build_pages import head, t, ARROW, TAIL

BRANDS = {
    'kagezan': dict(name='Kagezan', href='/kagezan', og=seo.OG_DEFAULT, icon=seo.KZ_ICON),
    'synq': dict(name='Synq', href='/synq', og='/store/Synq_play_feature_1024x500.png', icon='/logo-mark.svg'),
    'synqtag': dict(name='SynqTag', href='/synqtag', og='/store/Synq_play_feature_1024x500.png', icon='/store/synqtag_icon.png'),
    'music-check': dict(name='Music Check', href='/music-check', og='/store/Synq_play_feature_1024x500.png', icon='/img/icon-musiccheck.webp'),
}
ANCHOR_SECTION = 'Liên kết tới mục này / Link to this section'
ANCHOR_QUESTION = 'Liên kết tới câu hỏi này / Link to this question'


def slugify(s):
    s = re.sub(r'[^a-z0-9]+', '-', html.unescape(re.sub(r'<[^>]+>', '', s)).lower()).strip('-')
    return s or 'section'


# ---------------------------------------------------------------- buttons, pills, store badges
APPLE_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.8-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M13 3.5c.73-.83 1.94-1.46 2.94-1.5.13 1.17-.34 2.35-1.04 3.19-.69.85-1.83 1.51-2.95 1.42-.15-1.15.41-2.35 1.05-3.11z"/></svg>'
PLAY_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M3.18 23.76c.3.17.64.24.99.2l12.79-7.38-2.84-2.84-10.94 10zM.32 1.4A1.5 1.5 0 0 0 0 2.34v19.32c0 .34.11.65.32.94l.06.06 10.82-10.82v-.26L.38 1.34zM20.08 10.3l-2.67-1.54-3.18 3.18 3.18 3.18 2.69-1.55c.77-.44.77-1.83-.02-2.27zM4.17.24l12.79 7.38-2.84 2.84L3.18.47A1.19 1.19 0 0 1 4.17.24z"/></svg>'


def store_buttons(ios=None, play=None, ids=('', ''), icons=True):
    """App Store (black) and Google Play (soft) pills. Missing links are simply left out."""
    out = ''
    if ios:
        out += '<a class="btn" href="%s" target="_blank" rel="noopener"%s>%sApp Store</a>' % (ios, ' id="%s"' % ids[0] if ids[0] else '', APPLE_ICON if icons else '')
    if play:
        out += '<a class="btn ghost" href="%s" target="_blank" rel="noopener"%s>%sGoogle Play</a>' % (play, ' id="%s"' % ids[1] if ids[1] else '', PLAY_ICON if icons else '')
    return out


def pill(vi, en):
    return '<span class="pill">%s</span>' % t(vi, en)


# ---------------------------------------------------------------- legal (long text)
def _pre(h1, brand):
    """Put "Brand — " on its own small line so the title wraps cleanly. Text content stays identical."""
    return h1.replace('>%s — ' % brand, '><span class="lg-pre">%s — </span>' % brand, 1)


def _h2_parts(h2):
    num = re.search(r'<span class="num" aria-hidden="true">(.*?)</span>', h2, re.S)
    rest = re.sub(r'<span class="num" aria-hidden="true">.*?</span>', '', h2, count=1, flags=re.S).strip()
    vi = re.search(r'data-lang-block="vi">(.*?)</span>', rest, re.S); en = re.search(r'data-lang-block="en">(.*?)</span>', rest, re.S)
    if vi and en:
        return (num.group(1) if num else ''), vi.group(1), en.group(1)
    return (num.group(1) if num else ''), rest, rest          # single-language heading


def legal_page(slug, title_en, desc_en, body, brand='kagezan', steps=False, cta=None, steps_section=0):
    """body: normalised legacy markup (page-hero, last-updated, policy-section*, optional contact-card)."""
    B = BRANDS[brand]
    hero_m = re.search(r'<section class="page-hero">\s*<span class="eyebrow">(.*?)</span>\s*(<h1.*?</h1>)\s*(<h1.*?</h1>)\s*(<p class="subtitle".*?</p>)\s*(<p class="subtitle".*?</p>)\s*</section>', body, re.S)
    upd_m = re.search(r'<div class="last-updated" role="note">.*?(<span data-lang-block="vi">.*?</span><span data-lang-block="en">.*?</span>)\s*</div>', body, re.S)
    sections = re.findall(r'<section class="policy-section reveal">\s*<h2>(.*?)</h2>(.*?)</section>', body, re.S)
    contact = re.search(r'<div class="contact-card reveal">(.*?)</div>\s*(?=</div>\s*$)', body, re.S)
    assert hero_m and upd_m and sections, slug
    eyebrow, h1v, h1e, sv, se = hero_m.groups()
    toc, secs, seen = "", "", set()
    for i, (h2, inner) in enumerate(sections):
        num, vi, en = _h2_parts(h2)
        sid = slugify(en); k = 2
        while sid in seen: sid = '%s-%d' % (slugify(en), k); k += 1
        seen.add(sid)
        toc += '<li><a href="#%s" data-toc="%s"><span class="lg-n">%s</span><span data-lang-block="vi">%s</span><span data-lang-block="en">%s</span></a></li>' % (sid, sid, num, vi, en)
        inner = inner.strip(); extra = ""
        if steps and i == steps_section:
            inner = re.sub(r'<ul( data-lang-block="(?:vi|en)")', r'<ol class="lg-steps"\1', inner).replace('</ul>', '</ol>')
        if cta and i == len(sections) - 1:
            extra = '<p class="lg-cta"><a class="btn accent" href="%s">%s</a></p>' % (cta[0], t(cta[1], cta[2]))
        numhtml = '<span class="num" aria-hidden="true">%s</span>' % num if num != '' else ''
        title = '%s<span data-lang-block="vi">%s</span><span data-lang-block="en">%s</span>' % (numhtml, vi, en)
        secs += ('<section class="lg-sec" id="%s" aria-labelledby="%s-h"><h2 id="%s-h">%s<a class="lg-anchor" href="#%s" aria-label="%s">#</a></h2>\n%s\n%s</section>\n'
                 % (sid, sid, sid, title, sid, ANCHOR_SECTION, inner, extra))
    contact_html = ''
    if contact:
        contact_html = '<div class="lg-contact">%s</div>' % contact.group(1).replace('class="btn-primary"', 'class="btn"')
    eb = eyebrow.replace(B['name'], '<a href="%s">%s</a>' % (B['href'], B['name']))
    main = """<main id="main-content">
  <div class="lg wrap">
    <header class="lg-head">
      <p class="lg-eyebrow">%(eyebrow)s</p>
      %(h1v)s
      %(h1e)s
      %(sv)s
      %(se)s
      <p class="lg-updated">%(upd)s</p>
    </header>
    <div class="lg-grid">
      <aside class="lg-toc">
        <details class="lg-toc-d" open>
          <summary>%(toclabel)s</summary>
          <nav aria-label="Mục lục / Contents"><ol>%(toc)s</ol></nav>
        </details>
      </aside>
      <script>if(window.matchMedia&&matchMedia('(max-width:1023px)').matches)document.querySelector('.lg-toc-d').open=false;</script>
      <article class="lg-body">
%(secs)s%(contact)s
        <p class="lg-top"><a href="#main-content">%(top)s</a></p>
      </article>
    </div>
  </div>
</main>""" % dict(eyebrow=eb, h1v=_pre(h1v.replace('<h1', '<h1 class="display"'), B['name']), h1e=_pre(h1e.replace('<h1', '<h1 class="display"'), B['name']),
                  sv=sv.replace('class="subtitle"', 'class="lg-sub"'), se=se.replace('class="subtitle"', 'class="lg-sub"'), upd=upd_m.group(1),
                  toclabel=t("Mục lục", "Contents"), toc=toc, secs=secs, contact=contact_html, top=t("Lên đầu trang", "Back to top"))
    page = head(title_en, desc_en, '/' + slug, 'studio legal', og=B['og'], icon=B['icon'], scripts=('legal.js',))
    return page + header('light') + '\n' + main + '\n' + footer('light') + TAIL


# ---------------------------------------------------------------- FAQ / support
def _ans(lang, content):
    if re.search(r'<(p|ul|ol|div)\b', content):
        return '<div data-lang-block="%s">%s</div>' % (lang, content)
    return '<p data-lang-block="%s">%s</p>' % (lang, content)


def faq_page(slug, title_en, desc_en, brand, eyebrow, h1, intro, groups, contact, links, back, mail_subject):
    """h1, intro: (vi, en).  groups: [(id, vi, en, [(qid, qv, qe, av, ae), ...])].
    contact: dict(email, heading=(vi,en), hint=(vi,en)).  links: [(href, vi, en)].  back: (href, vi, en)."""
    B = BRANDS[brand]
    email = contact['email']
    toc, body = "", ""
    for gid, gv, ge, qs in groups:
        toc += '<li><a href="#%s" data-toc="%s"><span data-lang-block="vi">%s</span><span data-lang-block="en">%s</span></a></li>' % (gid, gid, gv, ge)
        items = ""
        for qid, qv, qe, av, ae in qs:
            items += ('<details class="fq-item" id="%s"><summary><span class="fq-q"><span data-lang-block="vi">%s</span><span data-lang-block="en">%s</span></span>'
                      '<a class="lg-anchor" href="#%s" aria-label="%s">#</a><i class="fq-chev" aria-hidden="true"></i></summary>'
                      '<div class="fq-a"><div class="fq-a-in">%s%s</div></div></details>\n') % (qid, qv, qe, qid, ANCHOR_QUESTION, _ans('vi', av), _ans('en', ae))
        body += '<section class="lg-sec fq-group" id="%s" aria-labelledby="%s-h"><h2 id="%s-h">%s</h2>\n%s</section>\n' % (gid, gid, gid, t(gv, ge), items)
    mailto = 'mailto:%s?subject=%s' % (email, mail_subject)
    main = """<main id="main-content">
  <div class="lg wrap">
    <header class="lg-head">
      <p class="lg-eyebrow">%(eyebrow)s</p>
      <h1 class="display" data-lang-block="vi">%(h1v)s</h1>
      <h1 class="display" data-lang-block="en">%(h1e)s</h1>
      <p class="lg-sub" data-lang-block="vi">%(iv)s</p>
      <p class="lg-sub" data-lang-block="en">%(ie)s</p>
      <div class="fq-search">
        <label class="fq-label" for="fq-q">%(faq)s</label>
        <input id="fq-q" class="fq-input" type="search" autocomplete="off" data-ph-vi="Tìm câu hỏi…" data-ph-en="Search questions…" placeholder="Search questions…" />
      </div>
    </header>
    <div class="lg-grid">
      <aside class="lg-toc">
        <details class="lg-toc-d" open>
          <summary>%(toclabel)s</summary>
          <nav aria-label="Mục lục / Contents"><ol>%(toc)s</ol></nav>
        </details>
      </aside>
      <script>if(window.matchMedia&&matchMedia('(max-width:1023px)').matches)document.querySelector('.lg-toc-d').open=false;</script>
      <article class="lg-body">
        <div class="fq-empty" role="status" hidden>%(empty)s</div>
%(body)s
        <div class="lg-contact">
          <p class="contact-label">%(need)s</p>
          <h2>%(reply)s</h2>
          <a href="%(mailto)s" class="btn">%(email)s</a>
          <p class="fq-hint">%(hint)s</p>
          <ul class="fq-links">%(links)s</ul>
        </div>
        <p class="lg-top"><a href="%(bh)s">%(bt)s</a> &nbsp;·&nbsp; <a href="#main-content">%(top)s</a></p>
      </article>
    </div>
  </div>
</main>""" % dict(eyebrow=eyebrow, h1v=h1[0], h1e=h1[1], iv=intro[0], ie=intro[1], faq=t("Câu hỏi thường gặp", "Frequently asked questions"),
                  toclabel=t("Mục lục", "Contents"), toc=toc, body=body, email=email, mailto=mailto,
                  empty=t('Chưa có câu hỏi nào khớp. Gửi email cho chúng tôi: <a href="%s">%s</a>' % (mailto, email), 'No question matches yet. Email us: <a href="%s">%s</a>' % (mailto, email), 'p'),
                  need=t(*contact.get('label', ("Cần giúp?", "Need help?"))), reply=t(*contact['heading']), hint=t(*contact['hint']),
                  links=''.join('<li><a href="%s">%s</a></li>' % (h, t(v, e)) for h, v, e in links),
                  bh=back[0], bt=t(back[1], back[2]), top=t("Lên đầu trang", "Back to top"))
    page = head(title_en, desc_en, '/' + slug, 'studio legal', og=B['og'], icon=B['icon'], scripts=('legal.js', 'faq.js'), ld=[seo.faq_nodes(main)])
    return page + header('light') + '\n' + main + '\n' + footer('light') + TAIL


# ---------------------------------------------------------------- article (news post, guide)
def article_page(slug, title_en, desc_en, brand, crumbs, date, h1, body, summary=None, media=None, toc=None, related=None, back=None, og=None, icon=None, scripts=('site.js', 'legal.js'), mono=False, ld=None, og_type='website', extra_head='', og_alt=None, desc_seo=None, lang=None, cta=''):
    """crumbs: [(href, vi, en)] shown before the title.  date: (vi, en) or None.  h1/body/summary: (vi_html, en_html).
    media: html placed in a sticky left column (video facade) or None.  toc: [(vi_id, vi, en_id, en)] or None.
    related: [(href, tag(vi,en), title(vi,en))] .  back: [(href, vi, en)] buttons at the end."""
    B = BRANDS[brand]
    cr = ' / '.join('<a href="%s">%s</a>' % (h, v if v == e else t(v, e)) for h, v, e in crumbs)
    tochtml = ''
    if toc:
        lis = lambda k: ''.join('<li><a href="#%s" data-toc="%s">%s</a></li>' % (x[0 if k == 'vi' else 2], x[0 if k == 'vi' else 2], x[1 if k == 'vi' else 3]) for x in toc)
        tochtml = ('<aside class="lg-toc"><details class="lg-toc-d" open><summary>%s</summary><nav aria-label="Mục lục / Contents">'
                   '%s</nav></details></aside>'
                   '<script>if(window.matchMedia&&matchMedia("(max-width:1023px)").matches)document.querySelector(".lg-toc-d").open=false;</script>' % (t("Mục lục", "Contents"), '<ol>%s</ol>' % lis('vi') if mono else '<ol data-lang-block="vi">%s</ol><ol data-lang-block="en">%s</ol>' % (lis('vi'), lis('en'))))
    rel = ''
    if related:
        cards = ''.join('<li><a href="%s"><span class="news-date">%s</span><h3>%s</h3></a></li>' % (h, t(*tg), t(*ti)) for h, tg, ti in related)
        rel = '<section class="art-related" aria-labelledby="rel-h"><h2 id="rel-h">%s</h2><ol class="news-list">%s</ol></section>' % (t("Đọc tiếp", "Keep reading"), cards)
    btns = ''.join('<a class="btn%s" href="%s">%s%s</a>' % (' ghost' if i == 0 and len(back) > 1 else '', h, t(v, e), ARROW if i else '') for i, (h, v, e) in enumerate(back or []))
    lede = ''
    if summary:
        lede = '<p class="art-lede">%s</p>' % summary[0] if mono else '<p class="art-lede" data-lang-block="vi">%s</p><p class="art-lede" data-lang-block="en">%s</p>' % summary
    datehtml = ('<p class="news-date">%s</p>' % date[0] if mono else '<p class="news-date">%s</p>' % t(*date)) if date else ''
    if mono:
        h1html = '<h1 class="display">%s</h1>' % h1[0]
        bodyhtml = '<div class="news-body">%s</div>' % body[0]
    else:
        h1html = '<h1 class="display" data-lang-block="vi">%s</h1>\n        <h1 class="display" data-lang-block="en">%s</h1>' % h1
        bodyhtml = '<div class="news-body" data-lang-block="vi">%s</div>\n        <div class="news-body" data-lang-block="en">%s</div>' % body
    text = """<div class="news-text%(wide)s">
        %(date)s
        %(h1)s
        %(lede)s
        %(body)s
        %(cta)s<p class="news-all">%(btns)s</p>
      </div>""" % dict(wide=' art-wide' if toc else '', date=datehtml, h1=h1html, lede=lede, body=bodyhtml, btns=btns, cta=cta)
    if media:
        inner = '<div class="news-grid">%s%s</div>' % (media, text)
    elif toc:
        inner = '<div class="lg-grid">%s%s</div>' % (tochtml, text)
    else:
        inner = text
    main = """<main id="main-content">
  <article class="news-post wrap">
    <p class="news-back">%s</p>
    %s
    %s
  </article>
</main>""" % (cr, inner, rel)
    # title_en / desc_en may be (vi, en) pairs on split pages; a mono (Vietnamese-only) article has no /en twin
    full = tuple('%s - %s' % (x, B['name']) for x in title_en) if isinstance(title_en, tuple) else '%s - %s' % (title_en, B['name'])
    page = head(full, desc_seo or desc_en, '/' + slug, 'studio news', og=og or B['og'], icon=icon or B['icon'], scripts=scripts, ld=ld, og_type=og_type, extra_head=extra_head, og_alt=og_alt, crumb_title=title_en, lang=lang, alternates=not mono)
    return page + header('light') + '\n' + main + '\n' + footer('light') + TAIL


# ---------------------------------------------------------------- product landing
def plans_block(h, tiers):
    """h: (vi, en).  tiers: [dict(name=(vi,en), items=[(vi,en)], pro=bool)]"""
    cols = ''
    for tr in tiers:
        li = ''.join('<li>%s</li>' % t(v, e) for v, e in tr['items'])
        cols += '<div class="plan%s"><h3>%s</h3><ul>%s</ul></div>' % (' pro' if tr.get('pro') else '', t(*tr['name']), li)
    return '<section class="wrap pf-sec" aria-label="%s"><h2 class="display h2" data-lang-block="vi">%s</h2><h2 class="display h2" data-lang-block="en">%s</h2><div class="plans">%s</div></section>' % (h[1], h[0], h[1], cols)


def faq_block(h, items):
    """Accordion list inside a product page. items: [(id, q(vi,en), a(vi_html,en_html))]"""
    rows = ''.join(('<details class="fq-item" id="%s"><summary><span class="fq-q"><span data-lang-block="vi">%s</span><span data-lang-block="en">%s</span></span>'
                    '<a class="lg-anchor" href="#%s" aria-label="%s">#</a><i class="fq-chev" aria-hidden="true"></i></summary>'
                    '<div class="fq-a"><div class="fq-a-in">%s%s</div></div></details>') % (i, q[0], q[1], i, ANCHOR_QUESTION, _ans('vi', a[0]), _ans('en', a[1])) for i, q, a in items)
    return '<section class="wrap pf-sec" aria-label="%s"><h2 class="display h2" data-lang-block="vi">%s</h2><h2 class="display h2" data-lang-block="en">%s</h2><div class="lg-body pf-faq">%s</div></section>' % (h[1], h[0], h[1], rows)


def product_page(slug, title_en, desc_en, brand, crumb, h1, lede, buttons, hero_media, rows=(), features=None, sections='', cta=None, og=None, scripts=('site.js', 'dots.js'), hero_note='', shape=None, ld=None, head_title=None, lang=None):
    """h1, lede: (vi, en).  buttons: html.  hero_media: html (phones or icon).  rows: [(flip, h2(vi,en), p(vi,en), bullets[(vi,en)], img, alt)].
    features: [(h(vi,en), p(vi,en))] shown as a three-column grid.  sections: raw html (plans, FAQ, guides, more).  cta: dict(h2, sub, buttons, links)."""
    B = BRANDS[brand]
    def row(flip, h, p, lis, img, alt):
        li = ''.join('<li>%s</li>' % t(v, e) for v, e in lis)
        return ('<section class="sh-row wrap%s"><div data-r><h2 class="display" data-lang-block="vi">%s</h2><h2 class="display" data-lang-block="en">%s</h2>'
                '<p data-lang-block="vi">%s</p><p data-lang-block="en">%s</p><ul>%s</ul></div>'
                '<div class="sh-media" data-r style="--d:.1s"><img src="/img/%s" width="520" height="1128" alt="%s" loading="lazy" decoding="async" /></div></section>') % (' flip' if flip else '', h[0], h[1], p[0], p[1], li, img, alt)
    rowshtml = ''.join(row(*r) for r in rows)
    feat = ''
    if features:
        cells = ''.join('<div class="pillar" data-r style="--d:%.2fs"><h2>%s</h2>%s</div>' % ((i % 3) * .08, t(*h), t(*p, tag='p')) for i, (h, p) in enumerate(features))
        feat = '<section class="wrap pf-sec"><div class="pillars">%s</div></section>' % cells
    ctahtml = ''
    if cta:
        ctahtml = ("""<section class="sh-cta"><div class="wrap"><h2 class="display" data-lang-block="vi">%s</h2><h2 class="display" data-lang-block="en">%s</h2>
      <div><div class="stores">%s</div><p class="sec-sub" data-lang-block="vi">%s</p><p class="sec-sub" data-lang-block="en">%s</p>%s</div></div></section>""" %
                   (cta['h2'][0], cta['h2'][1], cta['buttons'], cta['sub'][0], cta['sub'][1], cta.get('links', '')))
    main = """<main id="main-content">
  <section class="hero pf-hero" aria-label="%(name)s">
    %(fx)s
  <div class="sh-hero wrap hero-in">
    <div>
      <span class="crumb">%(crumb)s</span>
      <h1 class="display" data-lang-block="vi">%(h1v)s</h1>
      <h1 class="display" data-lang-block="en">%(h1e)s</h1>
      <p class="lede" data-lang-block="vi">%(lv)s</p><p class="lede" data-lang-block="en">%(le)s</p>
      <div class="hero-cta">%(buttons)s</div>
      %(note)s
    </div>
    <div class="sh-phones" aria-hidden="true">%(media)s</div>
  </div>
  </section>
  %(rows)s
  %(feat)s
  %(sections)s
  %(cta)s
</main>""" % dict(name=B['name'], crumb=crumb, h1v=h1[0], h1e=h1[1], lv=lede[0], le=lede[1], buttons=buttons, note=hero_note, media=hero_media, fx='<canvas class="hero-fx"%s aria-hidden="true"></canvas>' % (' data-shape="%s" data-shape-k="%s"%s' % (shape[0], shape[1], ' data-shape-x="%s"' % shape[2] if len(shape) > 2 else '') if shape else ''), rows=rowshtml, feat=feat, sections=sections, cta=ctahtml)
    page = head(head_title or title_en, desc_en, '/' + slug, 'studio product', og=og or B['og'], icon=B['icon'], scripts=scripts, ld=[seo.faq_nodes(sections, lang)] + list(ld or []), lang=lang)
    return page + header('light') + '\n' + main + '\n' + footer('light') + TAIL
