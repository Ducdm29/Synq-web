"""Generate Better Storage's Vietnamese and English pages from content/betterstorage/.

The source of privacy.json, terms.json and public/betterstorage.json is docs/hosting/ in ~/Documents/Better Storage.
public/betterstorage.json is read by the app at start: keep min_build_* at 0 until a newer build is live on BOTH stores."""
import json
from html import escape
from pathlib import Path

import i18n
import seo
from build_pages import TAIL, head, t
from chrome import footer, header
from templates import BRANDS, faq_page, legal_page, store_buttons

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / 'content' / 'betterstorage'
BRAND = BRANDS['betterstorage']
NAME, PATH = BRAND['name'], BRAND['href']
EFFECTIVE_DATE = ('1 tháng 1 năm 2027', '1 January 2027')
# Paste the approved URLs here to switch the store badges on.
APP_STORE = ''
PLAY = ''

SUPPORT = (PATH + '-support', 'Hỗ trợ', 'Support')
PRIVACY = (PATH + '-privacy', 'Chính sách quyền riêng tư', 'Privacy Policy')
TERMS = (PATH + '-terms', 'Điều khoản sử dụng', 'Terms of Use')

TITLE = ('Better Storage: dọn ảnh trùng, video nặng, tệp cũ', 'Better Storage: clean up duplicate photos, videos and old files')
DESC = ('Tìm ảnh trùng, ảnh gần giống, ảnh mờ, video nặng và tài liệu lâu không dùng trên iPhone và Android. Ảnh được so ngay trên máy.',
        'Find duplicates, similar shots, blurry photos, heavy videos and files you have not used in a long time, on iPhone and Android. Photos are compared on your device.')
SHOTS = {'home': ('Trang chính với dung lượng có thể dọn', 'Home screen with the space you can free'),
         'similar': ('Ảnh gần giống xếp thành nhóm', 'Similar photos in groups'),
         'videos': ('Video xếp theo dung lượng', 'Videos sorted by size'),
         'documents': ('Tài liệu lâu không dùng', 'Files not used in a long time')}
FEATURES = [
    (('Giữ lại tấm đẹp nhất', 'Keeps the best shot'),
     ('Mỗi nhóm chừa một tấm. Ảnh yêu thích và ảnh bạn đã chỉnh sửa không bao giờ bị chọn sẵn.', 'One photo stays in every group. Favorites and photos you edited are never preselected.')),
    (('Ảnh ở nguyên trên máy', 'Photos stay on your phone'),
     ('So ảnh ngay trên máy, không tải lên, không cần tài khoản.', 'Photos are compared on the device. No upload, no account.')),
    (('Bạn là người bấm xoá', 'You press delete'),
     ('Điện thoại luôn hỏi lại trước khi xoá ảnh. Ảnh đã xoá lấy lại được trong khoảng 30 ngày.', 'Your phone always asks before photos are deleted. Deleted photos can be restored for about 30 days.')),
    (('Cả tài liệu cũ', 'Old files too'),
     ('Chọn một thư mục để tìm tệp giống hệt nhau, tệp nặng và tệp lâu không mở.', 'Pick a folder to find identical files, heavy files and ones you have not opened in a long time.')),
]


def load(page):
    return json.loads((CONTENT / f'{page}.json').read_text(encoding='utf-8'))


def fill(pair):
    return tuple(x.replace('{{CONTACT_EMAIL}}', seo.EMAIL).replace('{{PUBLISHER_ADDRESS}}', a)
                 for x, a in zip(pair, ('Synq Studio, Việt Nam', 'Synq Studio, Vietnam')))


def product(lang):
    def shot(key, hero=False):
        return (f'<img src="/img/betterstorage-{lang}-{key}.webp" width="600" height="1304" alt="{escape(i18n.pick(SHOTS[key], lang), quote=True)}"'
                f' decoding="async" {"fetchpriority" if hero else "loading"}="{"high" if hero else "lazy"}" />')

    features = ''.join(f'<li>{t(*a, tag="h3")}{t(*b, tag="p")}</li>' for a, b in FEATURES)
    links = ''.join(f'<li><a href="{p}">{t(vi, en)}</a></li>' for p, vi, en in (SUPPORT, PRIVACY, TERMS))
    badges = store_buttons(APP_STORE, PLAY, name=NAME)
    app = seo.software_app(PATH, NAME, i18n.pick(DESC, lang), 'UtilitiesApplication', [u for u in (APP_STORE, PLAY) if u], BRAND['icon'], lang)
    page = head(TITLE, DESC, PATH, 'studio betterscan', og=BRAND['og'], icon=BRAND['icon'], scripts=(), ld=[app], lang=lang,
                og_alt=(NAME, NAME), extra_head='  <link rel="stylesheet" href="/betterscan.css" />\n')
    return page + header('light') + f'''
<main id="main-content">
  <section class="wrap bs-hero">
    <div class="bs-copy">
      <p class="bs-brand"><img src="{BRAND['icon']}" width="48" height="48" alt="" />{NAME}</p>
      {t('Dọn ảnh trùng mà không mất tấm cần giữ', 'Clear duplicates without losing the one you want', tag='h1', cls='display')}
      {t(*DESC, tag='p', cls='lede')}
      <p class="bs-status">{seo.store_status(APP_STORE, PLAY, lang)}</p>
      {f'<div class="hero-cta">{badges}</div>' if badges else ''}
      <ul class="bs-links">{links}</ul>
    </div>
    <div class="bs-preview">{shot('home', hero=True)}</div>
  </section>
  <section class="wrap bs-section">
    <ul class="bs-features">{features}</ul>
  </section>
  <section class="wrap bs-section">
    {t('Trong ứng dụng', 'In the app', tag='h2', cls='display')}
    <div class="bs-gallery">{''.join(shot(k) for k in ('similar', 'videos', 'documents'))}</div>
  </section>
  <div class="wrap bs-details">
    <section>{t('Miễn phí và Pro', 'Free and Pro', tag='h2', cls='display')}{t('Mọi chức năng đều miễn phí, có quảng cáo. Ảnh và video xoá theo từng phần 50 mục, xem một quảng cáo để xoá phần tiếp theo. Pro bỏ hết quảng cáo và xoá hết trong một lần, trả theo tháng hoặc mua một lần.', 'Every feature is free, with ads. Photos and videos are deleted in parts of 50, and you can watch an ad to delete the next part. Pro removes all ads and deletes everything at once, monthly or as a one-time purchase.', tag='p')}</section>
  </div>
</main>
''' + footer('light') + TAIL


def policy(kind, content, lang):
    body = f'''<section class="page-hero">
      <span class="eyebrow">{NAME}</span>
      {t(*content['title'], tag='h1')}
      {t(*fill(content['intro']), tag='p', cls='subtitle')}
    </section>
    <div class="last-updated" role="note">{t(f'Ngày hiệu lực {EFFECTIVE_DATE[0]}', f'Effective {EFFECTIVE_DATE[1]}')}</div>
'''
    for s in content['sections']:
        paragraphs = '\n'.join(t(*fill(p), tag='p') for p in s['paragraphs'])
        body += f'<section class="policy-section reveal">\n<h2>{t(*s["title"])}</h2>\n{paragraphs}\n</section>\n'
    return legal_page(f'betterstorage-{kind}', tuple(f'{n} - {NAME}' for n in content['title']), content['description'], body, brand='betterstorage', lang=lang)


def support(content, lang):
    return faq_page(
        'betterstorage-support', content['title'], content['description'], 'betterstorage', f'<a href="{PATH}">{NAME}</a>',
        content['title'], fill(content['intro']), [('faq', 'Câu hỏi thường gặp', 'Frequently asked questions', content['questions'])],
        {'email': seo.EMAIL, 'heading': ('Gửi email cho Synq Studio', 'Email Synq Studio'), 'hint': content['hint']},
        [PRIVACY, TERMS], (PATH, 'Về trang Better Storage', 'Back to Better Storage'), 'Better%20Storage%20support', lang=lang)


def build(public):
    pages = {n: load(n) for n in ('privacy', 'terms', 'support')}
    for lang in i18n.LANGS:
        i18n.write(public, 'betterstorage.html', lang, product(lang))
        for kind in ('privacy', 'terms'):
            i18n.write(public, f'betterstorage-{kind}.html', lang, policy(kind, pages[kind], lang))
        i18n.write(public, 'betterstorage-support.html', lang, support(pages['support'], lang))
    print('built 8 Better Storage pages')
