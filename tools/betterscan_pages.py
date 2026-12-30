"""Generate Better Scan's Vietnamese and English pages from content/betterscan/."""
import json
from html import escape
from pathlib import Path

import i18n
import seo
from build_pages import TAIL, head, t
from chrome import footer, header
from templates import BRANDS, faq_page, legal_page, store_buttons

CONTENT = Path(__file__).resolve().parents[1] / 'content' / 'betterscan'
BRAND = BRANDS['betterscan']
NAME, PATH = BRAND['name'], BRAND['href']
PACKAGE_ID = 'cloud.synqstudio.betterscan'
EFFECTIVE_DATE = ('22 tháng 12 năm 2026', '22 December 2026')
PUBLISHER_ADDRESS = ('Synq Studio, Việt Nam', 'Synq Studio, Vietnam')
# Add the approved URLs here to enable official badges and schema links.
APP_STORE = 'https://apps.apple.com/app/better-scan-pdf-to-word-ocr/id6850554715'
PLAY = 'https://play.google.com/store/apps/details?id=cloud.synqstudio.betterscan.app'

SUPPORT = (PATH + '-support', 'Hỗ trợ', 'Support')
PRIVACY = (PATH + '-privacy', 'Chính sách quyền riêng tư', 'Privacy Policy')
TERMS = (PATH + '-terms', 'Điều khoản sử dụng', 'Terms of Use')


def load(page):
    return json.loads((CONTENT / f'{page}.json').read_text(encoding='utf-8'))


def fill(pair):
    return tuple(
        text.replace('{{CONTACT_EMAIL}}', seo.EMAIL)
        .replace('{{PUBLISHER_ADDRESS}}', address)
        .replace('{{PACKAGE_ID}}', PACKAGE_ID)
        for text, address in zip(pair, PUBLISHER_ADDRESS)
    )


def product(content, lang):
    def screenshot(key, hero=False):
        alt = escape(i18n.pick(content['screenshots'][key], lang), quote=True)
        loading = 'fetchpriority="high"' if hero else 'loading="lazy"'
        return (f'<img src="/img/betterscan-{lang}-{key}.webp" width="600" height="1304"'
                f' alt="{alt}" decoding="async" {loading} />')

    gallery = ''.join(screenshot(key) for key in ('word', 'translate', 'ask'))
    features = ''.join(
        f'<li>{t(*feature["title"], tag="h3")}{t(*feature["text"], tag="p")}</li>'
        for feature in content['features']
    )
    links = ''.join(f'<li><a href="{path}">{t(vi, en)}</a></li>'
                    for path, vi, en in (SUPPORT, PRIVACY, TERMS))
    badges = store_buttons(APP_STORE, PLAY, name=NAME)
    status = seo.store_status(APP_STORE, PLAY, lang)
    app = seo.software_app(PATH, NAME, i18n.pick(content['description'], lang), 'UtilitiesApplication',
                           [url for url in (APP_STORE, PLAY) if url], BRAND['icon'], lang)
    app['identifier'] = PACKAGE_ID
    app['screenshot'] = [seo.url(f'/img/betterscan-{lang}-{key}.webp') for key in content['screenshots']]
    page = head(
        content['title'], content['description'], PATH, 'studio betterscan', og=BRAND['og'],
        icon=BRAND['icon'], scripts=(), ld=[app], lang=lang,
        og_alt=('Biểu tượng Better Scan với điện thoại đang quét trang tài liệu', 'Better Scan icon with a phone scanning a document'),
        extra_head='  <link rel="stylesheet" href="/betterscan.css" />\n'
                   '  <meta property="og:image:width" content="1200" />\n'
                   '  <meta property="og:image:height" content="630" />\n',
    )
    return page + header('light') + f'''
<main id="main-content">
  <section class="wrap bs-hero">
    <div class="bs-copy">
      <p class="bs-brand"><img src="/img/betterscan-icon.webp" width="48" height="48" alt="" />{NAME}</p>
      {t(*content['headline'], tag='h1', cls='display')}
      {t(*content['intro'], tag='p', cls='lede')}
      <p class="bs-status">{status}</p>
      {f'<div class="hero-cta">{badges}</div>' if badges else ''}
      <ul class="bs-links">{links}</ul>
    </div>
    <div class="bs-preview">{screenshot('scan', hero=True)}</div>
  </section>
  <section class="wrap bs-section">
    {t(*content['galleryTitle'], tag='h2', cls='display')}
    <div class="bs-gallery">{gallery}</div>
  </section>
  <section class="wrap bs-section">
    {t(*content['featuresTitle'], tag='h2', cls='display')}
    <ul class="bs-features">{features}</ul>
  </section>
  <div class="wrap bs-details">
    <section>{t(*content['localTitle'], tag='h2', cls='display')}{t(*content['localText'], tag='p')}</section>
    <section>{t(*content['proTitle'], tag='h2', cls='display')}{t(*content['proText'], tag='p')}</section>
  </div>
</main>
''' + footer('light') + TAIL


def policy(kind, content, lang):
    title = content['title']
    # The shared legal template consumes the same bilingual section markup as Kagezan.
    body = f'''<section class="page-hero">
      <span class="eyebrow">{NAME}</span>
      {t(*title, tag='h1')}
      {t(*fill(content['intro']), tag='p', cls='subtitle')}
    </section>
    <div class="last-updated" role="note">
      {t(f'Ngày hiệu lực {EFFECTIVE_DATE[0]}', f'Effective {EFFECTIVE_DATE[1]}')}
    </div>
'''
    for section in content['sections']:
        paragraphs = '\n'.join(t(*fill(p), tag='p') for p in section['paragraphs'])
        body += f'''<section class="policy-section reveal">
      <h2>{t(*section['title'])}</h2>
      {paragraphs}
    </section>
'''
    return legal_page(
        f'betterscan-{kind}', tuple(f'{name} - {NAME}' for name in title),
        content['description'], body, brand='betterscan', lang=lang,
    )


def support(content, lang):
    return faq_page(
        'betterscan-support', content['title'], content['description'], 'betterscan',
        f'<a href="{PATH}">{NAME}</a>', content['title'], fill(content['intro']),
        [('faq', 'Câu hỏi thường gặp', 'Frequently asked questions', content['questions'])],
        {'email': seo.EMAIL, 'heading': ('Gửi email cho Synq Studio', 'Email Synq Studio'), 'hint': content['hint']},
        [PRIVACY, TERMS], (PATH, 'Về trang Better Scan', 'Back to Better Scan'), 'Better%20Scan%20support',
        lang=lang,
    )


def build(public):
    pages = {name: load(name) for name in ('product', 'privacy', 'terms', 'support')}
    for lang in i18n.LANGS:
        i18n.write(public, 'betterscan.html', lang, product(pages['product'], lang))
        for kind in ('privacy', 'terms'):
            i18n.write(public, f'betterscan-{kind}.html', lang, policy(kind, pages[kind], lang))
        i18n.write(public, 'betterscan-support.html', lang, support(pages['support'], lang))
    print('built 8 Better Scan pages')
