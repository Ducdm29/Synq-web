#!/usr/bin/env python3
"""Generates the studio pages, Synq guides and Better Scan pages.
   Edit copy here, then:  python3 tools/build_pages.py && python3 tools/sync_chrome.py"""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from chrome import header, footer
import seo, i18n

PUB = os.path.join(os.path.dirname(__file__), '..', 'public')
SITE = seo.SITE   # https://www.synqstudio.cloud (the apex redirects to www)

def t(vi, en, tag='span', cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<{tag}{c} data-lang-block="vi">{vi}</{tag}><{tag}{c} data-lang-block="en">{en}</{tag}>'

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
APPSTORE = 'https://apps.apple.com/vn/app/synq-hires-offline-music/id6782488036'
PLAY = 'https://play.google.com/store/apps/details?id=com.synqmusic.app'

def head(title, desc, path, body_class, preload=True, og=seo.OG_DEFAULT, icon='/favicon.svg', scripts=('site.js', 'dots.js'),
         ld=None, og_type='website', og_alt=None, extra_head='', noindex=False, crumb_title=None, lang=None, alternates=True):
    """ld: extra JSON-LD nodes for this page (Organization + WebSite + an automatic BreadcrumbList are always added).
    extra_head: raw meta tags (article:published_time ...).  noindex: for the 404 page (no canonical, no JSON-LD).
    lang: None = the old bilingual page (lang="en", JS toggle); 'vi' / 'en' = one language of a split page (tools/i18n.py).
      path is always the Vietnamese path; the English URL is /en + path. title, desc, og_alt, crumb_title may be (vi, en) pairs.
    alternates: False for a page that exists in one language only (no hreflang)."""
    import html as _h
    L = lang or 'en'
    title, desc, og_alt, crumb_title = (i18n.pick(x, L) for x in (title, desc, og_alt, crumb_title))
    url_path = i18n.path_for(path, lang) if lang else path
    itype = 'image/svg+xml' if icon.endswith('.svg') else 'image/png'
    js = ''.join('\n  <script src="/%s" defer></script>' % s for s in scripts)
    if noindex:
        seo_head = '  <meta name="robots" content="noindex" />\n'
        jsonld = ''
    else:
        seo_head = (f'  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />\n'
                    f'  <link rel="canonical" href="{SITE}{url_path}" />\n')
        if lang and alternates:
            seo_head += ''.join(f'  <link rel="alternate" hreflang="{h}" href="{SITE}{p}" />\n'
                                for h, p in (('vi', path), ('en', i18n.en_path(path)), ('x-default', path)))
        seo_head += f'  <meta property="og:url" content="{SITE}{url_path}" />\n'
        jsonld = seo.script([seo.auto_breadcrumb(path, _h.unescape(crumb_title or title), lang)] + list(ld or []), lang)
    alt = f'  <meta property="og:image:alt" content="{og_alt}" />\n  <meta name="twitter:image:alt" content="{og_alt}" />\n' if og_alt else ''
    if lang:
        other = 'en' if lang == 'vi' else 'vi'
        locale = f'  <meta property="og:locale" content="{i18n.OG_LOCALE[lang]}" />\n'
        if alternates: locale += f'  <meta property="og:locale:alternate" content="{i18n.OG_LOCALE[other]}" />\n'
        locale += f'  <meta http-equiv="content-language" content="{lang}" />\n'
    else:
        locale = '  <meta property="og:locale" content="en_US" />\n  <meta property="og:locale:alternate" content="vi_VN" />\n'
    return f'''<!DOCTYPE html>
<html lang="{L}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
{seo_head}  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:image" content="{SITE}{og}" />
{alt}  <meta property="og:type" content="{og_type}" />
  <meta property="og:site_name" content="Synq Studio" />
{locale}  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{title}" />
  <meta name="twitter:description" content="{desc}" />
  <meta name="twitter:image" content="{SITE}{og}" />
{extra_head}  <meta name="theme-color" content="#f5f5f3" />
  <link rel="icon" type="{itype}" href="{icon}" />
  <link rel="preload" href="/fonts/bvp-600-latin.woff2" as="font" type="font/woff2" crossorigin />
  <link rel="stylesheet" href="/chrome.css" />
  <link rel="stylesheet" href="/studio.css" />
{jsonld}  <script>if(!window.matchMedia||!window.matchMedia('(prefers-reduced-motion: reduce)').matches){{document.documentElement.className+=' anim';}}</script>
  <script src="/chrome.js" defer></script>{js}
</head>
<body class="{body_class if body_class.startswith('studio') else 'studio ' + body_class}">
'''

TAIL = '''
<script defer src="/_vercel/insights/script.js"></script>
</body>
</html>
'''

# ------------------------------------------------------------ guides data
def read_guides():
    s = open(os.path.join(os.path.dirname(__file__), 'guides.src.html'), encoding='utf-8').read()
    out = []
    for m in re.finditer(r'<a class="guide-card" href="([^"]+)">(.*?)</a>', s, re.S):
        b = m.group(2)
        def g(tag, lang, cls=None):
            pat = rf'<{tag}[^>]*data-lang-block="{lang}"[^>]*>(.*?)</{tag}>'
            if cls: pat = rf'<{tag} class="{cls}"[^>]*data-lang-block="{lang}"[^>]*>(.*?)</{tag}>'
            mm = re.search(pat, b, re.S); return mm.group(1).strip() if mm else ''
        out.append(dict(href=m.group(1), tag_vi=g('span', 'vi', 'guide-tag'), tag_en=g('span', 'en', 'guide-tag'),
                        h_vi=g('h2', 'vi'), h_en=g('h2', 'en'), p_vi=g('p', 'vi'), p_en=g('p', 'en')))
    return out

# ------------------------------------------------------------ HOME
def home(lang=None):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kagezan'))
    import common                     # Kagezan store links: buttons + status wording follow them
    from templates import store_buttons
    kz_short = (seo.store_status(common.APP_STORE, common.PLAY, 'vi'), seo.store_status(common.APP_STORE, common.PLAY, 'en'))
    kz_stores = store_buttons(common.APP_STORE or None, common.PLAY or None, name='Kagezan')
    def cell(shape, tag, name, line, href, btn, extra=''):
        return f"""<a class="cell" href="{href}" data-shape="{shape}" data-r aria-label="{name}">
        <div class="cell-in">
          {t(*tag, 'span', 'cell-tag')}
          <h3>{name}</h3>
          {t(*line, 'p')}
          <span class="go" aria-hidden="true">{ARROW}</span>
        </div>
      </a>"""
    cells = ''.join([
        cell('pad', ('Game', 'Game'), 'Kagezan', ('Game samurai gạt đòn. ' + kz_short[0].split(' · ')[0] + '.', 'A samurai parry game. ' + kz_short[1].split(' · ')[0] + '.'), '/kagezan', ('Xem game', 'See the game')),
        cell('note', ('Nghe nhạc', 'Music player'), 'Synq', ('Nghe nhạc lossless, tự chỉnh theo tai nghe của bạn.', 'Lossless music, tuned to your headphones.'), '/synq', ('Xem Synq', 'See Synq')),
        cell('tag', ('Công cụ', 'Tool'), 'SynqTag', ('Sửa tên bài, ảnh bìa và lời ngay trong file nhạc.', 'Fix song titles, covers and lyrics right inside the file.'), '/synqtag', ('Xem SynqTag', 'See SynqTag')),
        cell('lens', ('Công cụ', 'Tool'), 'Music Check', ('Xem file nhạc là lossless thật hay MP3 đội lốt.', 'Check if a file is real lossless or a disguised MP3.'), '/music-check', ('Xem Music Check', 'See Music Check')),
        cell('scan', ('Tài liệu', 'Documents'), 'Better Scan', ('Quét giấy tờ, nhận dạng chữ và chỉnh sửa PDF.', 'Scan paper, recognize text, and edit PDFs.'), '/betterscan', ('Xem Better Scan', 'See Better Scan')),
    ])
    shots = ''.join(f"""<figure data-r style="--d:{i*.08}s">
        <img data-lang-block="vi" src="/store/shadowblade/vi_{f}.jpg" alt="{avi}" width="1280" height="720" loading="lazy" decoding="async" />
        <img data-lang-block="en" src="/store/shadowblade/en_{f}.jpg" alt="{aen}" width="1280" height="720" loading="lazy" decoding="async" />
      </figure>""" for i, (f, avi, aen) in enumerate([('01_kurohebi', 'Đỡ gạt mọi đòn', 'Deflect every blow'), ('03_renka', 'Phản đòn Nhất Thiểm', 'Issen counter'), ('07_gear', 'Rèn trang bị', 'Forge your gear')]))
    body = f"""{header('light')}
<main id="main-content">

  <section class="hero" aria-label="SYNQ Studio">
    <canvas class="hero-fx" aria-hidden="true"></canvas>
    <div class="wrap hero-in">
      <h1 class="display" data-lang-block="vi"><span class="ln" style="--i:0"><span>Thêm vui</span></span><span class="ln" style="--i:1"><span>mỗi ngày.</span></span></h1>
      <h1 class="display" data-lang-block="en"><span class="ln" style="--i:0"><span>Make Every Day</span></span><span class="ln" style="--i:1"><span>More Playful</span></span></h1>
      <div class="hero-row">
        {t('Bọn mình là SYNQ Studio, một studio nhỏ làm app và game.',
           'We are SYNQ Studio, a small studio making apps and games.', 'p', 'lede')}
        <div class="hero-cta">
          <a class="btn accent" href="#kagezan">{t('Xem Kagezan', 'See Kagezan')}{ARROW}</a>
          <a class="btn ghost" href="#products">{t('Tất cả sản phẩm', 'All products')}</a>
        </div>
      </div>
    </div>
  </section>

  <section class="feat" id="kagezan" aria-labelledby="kz-h">
    <div class="wrap">
      <div class="feat-head">
        <h2 id="kz-h" class="display" data-r>Kagezan<small>{t('Gạt kiếm. Phá thế. Kết liễu.', 'Deflect. Break. Finish.')}</small></h2>
        <div data-r style="--d:.1s">
          {t('Game samurai xoay quanh đòn gạt. Đọc nhịp kiếm của đối thủ, gạt đúng lúc, rồi kết liễu khi thế địch vỡ. Chơi offline trên iPhone, iPad và Android. 15+ chương, mỗi chương một trùm.',
             'A samurai game built around the parry. Read the other swordsman’s rhythm, deflect on time, finish them when their posture breaks. Plays offline on iPhone, iPad and Android. 15+ chapters, each with its own boss.', 'p')}
          <div class="btns"><a class="btn accent" href="/kagezan">{t('Trang Kagezan', 'Kagezan page')}{ARROW}</a>{kz_stores}</div>
          {t(*kz_short, 'p', 'feat-soon')}
        </div>
      </div>
    </div>
    <div class="stage" data-stage>
      <div class="stage-pin">
        <div class="stage-media">
          <button class="vid-toggle" type="button" aria-pressed="false" aria-label="Pause trailer"><svg class="i-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 5h3.5v14H7zM13.5 5H17v14h-3.5z"/></svg><svg class="i-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5v14l11-7z"/></svg></button>
          <video data-loop muted loop playsinline autoplay preload="none" poster="/img/kagezan-loop-poster.webp" width="1024" height="576" aria-label="Kagezan gameplay"><source src="/img/kagezan-loop.mp4" type="video/mp4" /></video>
        </div>
      </div>
    </div>
    <div class="wrap">
      <div class="pillars">
        <div class="pillar" data-r><h3>{t('Gạt đúng nhịp', 'Perfect deflects')}</h3>{t('Đỡ đúng lúc lưỡi kiếm chạm tới thì bạn không bị trúng đòn, thế của địch đầy dần. Vỡ thế là kết liễu.', 'Guard right as the blade lands and you take no hit while their posture fills. Break it and you finish them.', 'p')}</div>
        <div class="pillar" data-r style="--d:.08s"><h3>{t('Đòn hiểm phải đọc', 'Read the big attacks')}</h3>{t('Quét thì nhảy, đâm thì phản đòn, túm thì lướt ra. Trùm nào cũng có nhịp riêng.', 'Jump the sweep, counter the thrust, dash out of the grab. Every boss has its own rhythm.', 'p')}</div>
        <div class="pillar" data-r style="--d:.16s"><h3>{t('Đa dạng vũ khí', 'Many weapons')}</h3>{t('Katana, odachi, song đao và còn nhiều nữa. Mỗi loại đánh một kiểu.', 'Katana, odachi, twin blades and more. Each one plays differently.', 'p')}</div>
      </div>
      <div class="shots">{shots}</div>
      <div class="feat-foot" data-r>
        {t('Chơi miễn phí, không cần xem quảng cáo.', 'Free to play, no ads required.', 'p')}
        <a class="btn accent" href="/kagezan">{t('Khám phá Kagezan', 'Explore Kagezan')}{ARROW}</a>
      </div>
    </div>
  </section>

  <section class="products" id="products" aria-labelledby="pr-h">
    <canvas class="field-fx" aria-hidden="true"></canvas>
    <div class="wrap">
      <div class="products-head">
        <h2 id="pr-h" class="display h2" data-r>{t('Đồ bọn mình làm', 'What we make')}</h2>
      </div>
      <div class="cells">{cells}</div>
    </div>
  </section>

  <section class="about wrap" id="about" aria-labelledby="ab-h">
    <h2 id="ab-h" class="sr">{t('Về studio', 'About the studio')}</h2>
    <p class="about-statement" data-words data-lang-block="vi">Bọn mình là studio nhỏ, làm game, làm app, chưa ưng thì sửa, chủ yếu là vui.</p>
    <p class="about-statement" data-words data-lang-block="en">We are a small studio. We make games and apps, fix what we do not like yet, and mostly have fun.</p>
    <div class="about-cols">
      <div data-r><h3>{t('Liên hệ', 'Contact')}</h3><p><a href="mailto:support.synq@gmail.com">support.synq@gmail.com</a></p></div>
      <div data-r style="--d:.08s"><h3>{t('Hỗ trợ', 'Support')}</h3><p><a href="/support">{t('Hỗ trợ Synq', 'Synq support')}</a><br /><a href="/kagezan-support">{t('Hỗ trợ Kagezan', 'Kagezan support')}</a><br /><a href="/betterscan-support">{t('Hỗ trợ Better Scan', 'Better Scan support')}</a></p></div>
      <div data-r style="--d:.16s"><h3>{t('Đọc thêm', 'Read more')}</h3><p><a href="/synq/guides">{t('Bài viết về nhạc lossless', 'Articles on lossless music')}</a><br /><a href="/changelog">{t('Synq có gì mới', 'What is new in Synq')}</a></p></div>
    </div>
  </section>
  <div class="giant" aria-hidden="true">SYNQ</div>
</main>

{footer('light')}
"""
    return head(('SYNQ Studio – Thêm vui mỗi ngày', 'SYNQ Studio - Make Every Day More Playful'),
                ('SYNQ Studio làm game Kagezan, ứng dụng nghe nhạc lossless Synq và các công cụ SynqTag, Music Check, Better Scan.',
                 'SYNQ Studio makes the samurai game Kagezan, the lossless music player Synq, and the tools SynqTag, Music Check, and Better Scan.'),
                '/', 'studio', og='/img/studio-og.jpg', og_alt=('SYNQ Studio: Kagezan, Synq, SynqTag và Music Check', 'SYNQ Studio: Kagezan, Synq, SynqTag and Music Check'),
                lang=lang) + body + TAIL


# ------------------------------------------------------------ HELP
def help_page():
    def block(shape, name, line, links):
        li = ''.join(f'<li><a href="{h}">{t(vi, en)}{ARROW}</a></li>' for h, vi, en in links)
        return f"""<section class="help-block wrap" data-r>
      <canvas class="help-shape" data-shape="{shape}" aria-hidden="true"></canvas>
      <div><h2>{name}</h2>{t(*line, 'p')}</div>
      <ul class="help-links">{li}</ul>
    </section>"""
    blocks = ''.join([
        block('pad', 'Kagezan', ('Game samurai gạt đòn.', 'The samurai parry game.'), [
            ('/kagezan-support', 'Hỗ trợ và câu hỏi', 'Support and FAQ'), ('/kagezan-privacy', 'Quyền riêng tư', 'Privacy'),
            ('/kagezan-terms', 'Điều khoản', 'Terms'), ('/kagezan-delete-account', 'Xoá tài khoản', 'Delete account')]),
        block('note', 'Synq', ('App nghe nhạc lossless.', 'The lossless music player.'), [
            ('/support', 'Hỗ trợ và câu hỏi', 'Support and FAQ'), ('/synq/guides', 'Bài viết và hướng dẫn', 'Articles and guides'),
            ('/changelog', 'Có gì mới', 'What is new'), ('/privacy', 'Quyền riêng tư', 'Privacy'),
            ('/terms', 'Điều khoản', 'Terms'), ('/delete-account', 'Xoá tài khoản', 'Delete account')]),
        block('tag', 'SynqTag', ('Sửa thẻ nhạc ngay trong file.', 'Edit song tags inside the file.'), [
            ('/synqtag', 'Hỗ trợ và câu hỏi', 'Support and FAQ'), ('/synqtag-privacy', 'Quyền riêng tư', 'Privacy')]),
        block('lens', 'Music Check', ('Xem file nhạc có phải lossless thật.', 'Check if a file is real lossless.'), [
            ('/music-check', 'Hỗ trợ và thông tin', 'Support and info'), ('/music-check-privacy', 'Quyền riêng tư', 'Privacy')]),
        block('scan', 'Better Scan', ('Quét, chuyển đổi và chỉnh sửa tài liệu.', 'Scan, convert, and edit documents.'), [
            ('/betterscan-support', 'Hỗ trợ và câu hỏi', 'Support and FAQ'), ('/betterscan-privacy', 'Quyền riêng tư', 'Privacy'),
            ('/betterscan-terms', 'Điều khoản', 'Terms')]),
    ])
    body = f"""{header('light', 'support')}
<main id="main-content">
  <section class="help-head wrap">
    <h1 class="display" data-lang-block="vi">Cần giúp gì không?</h1>
    <h1 class="display" data-lang-block="en">Need a hand?</h1>
    {t('Mỗi app có một góc riêng ở dưới. Không thấy câu trả lời thì gửi mail, bọn mình sẽ trả lời.', 'Each app has its own corner below. If you cannot find an answer, send us an email and we will reply.', 'p', 'lede')}
  </section>
  {blocks}
  <section class="help-contact wrap" data-r>
    {t('Vẫn chưa ổn? Viết cho bọn mình:', 'Still stuck? Write to us:', 'p')}
    <a href="mailto:support.synq@gmail.com">support.synq@gmail.com</a>
  </section>
</main>

{footer('light')}
"""
    return head('Help - SYNQ Studio', 'Support and legal information for Kagezan, Synq, SynqTag, Music Check, and Better Scan, plus how to reach SYNQ Studio.', '/help', 'studio') + body + TAIL

# ------------------------------------------------------------ SYNQ HUB
def guides_index(gs, lang=None):
    rows = ''.join("""<li data-r><a href="%s"><span class="news-date">%s</span><h2>%s</h2>%s%s</a></li>""" % (
        x['href'], t(x['tag_vi'], x['tag_en']), t(x['h_vi'], x['h_en'], 'span'), t(x['p_vi'], x['p_en'], 'p'), ARROW) for x in gs)
    body = f"""{header('light')}
<main id="main-content">
  <section class="news-head wrap">
    <p class="news-back"><a href="/synq">Synq</a> / {t('Bài viết', 'Guides')}</p>
    <h1 class="display" data-lang-block="vi">Bài viết &amp; hướng dẫn Synq</h1>
    <h1 class="display" data-lang-block="en">Synq articles &amp; guides</h1>
    {t('Hướng dẫn từng bước và mẹo nghe nhạc lossless: nối NAS, chọn DAC, đọc phổ, hiểu các định dạng. Có bài mới thì thêm vào.', 'Step-by-step guides and tips for listening to lossless: connecting a NAS, choosing a DAC, reading a spectrum, understanding formats. New ones get added.', 'p', 'lede')}
  </section>
  <ol class="news-list guides-list wrap">{rows}</ol>
</main>

{footer('light')}
"""
    return head(('Bài viết &amp; hướng dẫn Synq – nhạc lossless, DAC, NAS', 'Synq articles & guides - lossless audio, DACs, NAS'),
                ('Bài viết và hướng dẫn từng bước để nghe nhạc lossless: định dạng file, chọn DAC, cài NAS, đọc phổ và nhiều nữa.',
                 'Articles and step-by-step guides for listening to lossless music: formats, DACs, NAS setup, reading a spectrum and more.'),
                '/synq/guides', 'studio news', og='/store/Synq_play_feature_1024x500.png', icon='/logo-mark.svg', scripts=('site.js',), lang=lang) + body + TAIL

if __name__ == '__main__':
    gs = read_guides()
    assert len(gs) >= 19, len(gs)
    import pages, guides
    for lang in i18n.LANGS:          # split pages: Vietnamese on the old URL, English under /en (tools/i18n.py)
        i18n.write(PUB, 'index.html', lang, home(lang))
        i18n.write(PUB, 'synq/index.html', lang, pages.synq_hub(gs, lang))
        i18n.write(PUB, 'synqtag.html', lang, pages.synqtag_page(lang))
        i18n.write(PUB, 'music-check.html', lang, pages.music_check_page(lang))
        i18n.write(PUB, 'synq/guides.html', lang, guides_index(gs, lang))
    open(os.path.join(PUB, 'help.html'), 'w', encoding='utf-8').write(help_page())
    open(os.path.join(PUB, 'get.html'), 'w', encoding='utf-8').write(pages.get_page())
    open(os.path.join(PUB, 'changelog.html'), 'w', encoding='utf-8').write(pages.changelog_page())
    open(os.path.join(PUB, '404.html'), 'w', encoding='utf-8').write(pages.not_found_page())
    import synq_pages
    synq_pages.build(PUB)
    import betterscan_pages
    betterscan_pages.build(PUB)
    import betterstorage_pages
    betterstorage_pages.build(PUB)
    import khactinh_pages
    khactinh_pages.build(PUB)
    print('guides', guides.build())
    print('built', len(gs), 'guides')
    import seo_build
    seo_build.build()
