"""Small standalone pages built on the shared chrome: /get and /changelog."""
import os, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chrome import header, footer
from build_pages import head, t, ARROW, TAIL, APPSTORE, PLAY
from templates import store_buttons
import seo

SHOW_APK = False   # APK sideload is hidden on purpose: the Play-signed APK collides with Play's in-app update. Flip to True to show the link on /get.


def get_page():
    apk = ('<p class="get-apk"><a href="#" data-apk-link download>%s <small data-apk-version></small></a></p>' % t('Tải APK (Android 8+)', 'Download APK (Android 8+)')) if SHOW_APK else ''
    main = """<main id="main-content" class="get">
  <div class="get-card">
    <img class="get-mark" src="/logo-mark.svg" width="96" height="96" alt="" />
    <h1 class="display" data-lang-block="vi">Tải Synq</h1><h1 class="display" data-lang-block="en">Get Synq</h1>
    <p class="lede" data-lang-block="vi">Nghe nhạc lossless, chỉnh theo tai nghe của bạn.</p><p class="lede" data-lang-block="en">Lossless music, tuned to your headphones.</p>
    <div class="get-wait" id="redirect-spinner" hidden><span class="get-spin" aria-hidden="true"></span><p id="redirect-msg" role="status"></p></div>
    <div class="stores" id="store-buttons">%(stores)s</div>
    %(apk)s
  </div>
</main>""" % dict(stores=store_buttons(APPSTORE, PLAY, ids=('btn-ios', 'btn-android')), apk=apk)
    script = """<script>
/* Real phones go straight to their store (the link may be in the app or in a QR code); everyone else sees both buttons. */
(function () {
  'use strict';
  var IOS_URL = '%(ios)s', ANDROID_URL = '%(play)s';
  var ua = navigator.userAgent || '';
  var isIOS = /iPhone|iPad|iPod/i.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  var isAndroid = /Android/i.test(ua);
  if (!isIOS && !isAndroid) return;
  var vi = document.documentElement.lang === 'vi';
  var spinner = document.getElementById('redirect-spinner'), msg = document.getElementById('redirect-msg'), buttons = document.getElementById('store-buttons');
  var url = isIOS ? IOS_URL : ANDROID_URL, btn = document.getElementById(isIOS ? 'btn-ios' : 'btn-android');
  msg.textContent = isIOS ? (vi ? 'Đang mở App Store…' : 'Opening App Store…') : (vi ? 'Đang mở Google Play…' : 'Opening Google Play…');
  spinner.hidden = false; buttons.hidden = true;
  setTimeout(function () { window.location.href = url; }, 800);
  setTimeout(function () { spinner.hidden = true; buttons.hidden = false; btn.classList.add('detected'); }, 3000);
})();
</script>%(apkjs)s""" % dict(ios=APPSTORE, play=PLAY, apkjs='\n<script src="/apk.js" defer></script>' if SHOW_APK else '')
    page = head('Download Synq - Hi-Res Music Player', 'Download Synq for iOS or Android. True lossless audio, AutoEQ for 6,000+ headphones, and synced lyrics.', '/get', 'studio get-page', og='/store/Synq_play_feature_1024x500.png', icon='/logo-mark.svg', scripts=())
    return page + header('light') + '\n' + main + '\n' + footer('light') + '\n' + script + TAIL


def changelog_page():
    main = """<main id="main-content">
  <section class="wrap cl">
    <header class="lg-head">
      <p class="lg-eyebrow"><a href="/synq">Synq</a> / %(eb)s</p>
      <h1 class="display" data-lang-block="vi">Có gì mới trong Synq</h1><h1 class="display" data-lang-block="en">What's new in Synq</h1>
      <p class="lg-sub" data-lang-block="vi">Mọi cải tiến, sửa lỗi và tính năng mới, cùng bản mới nhất để tải.</p>
      <p class="lg-sub" data-lang-block="en">Every improvement, fix and new feature, and the latest build to download.</p>
    </header>
    <div id="latest-download" class="cl-latest"></div>
    <ol id="changelog-list" class="cl-list" aria-label="%(hist)s"></ol>
    <noscript><p class="lg-sub">%(ns)s</p></noscript>
  </section>
</main>""" % dict(eb=t('Nhật ký cập nhật', 'Release notes'), hist='Lịch sử phiên bản / Version history', ns=t('Bật JavaScript để xem nhật ký cập nhật.', 'Turn on JavaScript to see the release notes.'))
    page = head("What's new in Synq", 'Release notes for Synq: every improvement, fix and new feature, and the latest build.', '/changelog', 'studio changelog', og='/store/Synq_play_feature_1024x500.png', icon='/logo-mark.svg', scripts=('apk.js', 'changelog.js'))
    return page + header('light') + '\n' + main + '\n' + footer('light') + TAIL


# ---------------------------------------------------------------- product landing pages
import json
from templates import product_page, plans_block, faq_block, BRANDS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST_IOS = 'https://apps.apple.com/vn/app/synqtag-edit-songs-metadata/id6816595732'
ST_PLAY = 'https://play.google.com/store/apps/details?id=com.synqmusic.tagsmith'
MC_IOS = 'https://apps.apple.com/vn/app/music-check/id6800414074'
MC_PLAY = 'https://play.google.com/store/apps/details?id=com.verifymusic.app'


def _load(name):
    return json.load(open(os.path.join(ROOT, 'content', 'synq', name + '.json'), encoding='utf-8'))


def _pair(d):
    return (d['vi'], d['en'])


def _features(d):
    return [(_pair(f['h']), _pair(f['p'])) for f in d['features']]


def synqtag_page(lang=None):
    d = _load('synqtag')
    sub = ('Không lưu riêng trong app, mà sửa thật file nhạc của bạn — để mọi trình nghe nhạc khác đều thấy. Có sửa hàng loạt và tra ảnh bìa, lời bài hát online. Chạy trên máy, không quét thư viện của bạn.',
           'Not saved separately inside the app, but written into your music files themselves — so every other player sees them too. With batch editing and online cover-art and lyrics lookup. Runs on-device and never scans your library.')
    tiers = [dict(name=_pair(x['name']), items=list(zip(x['items']['vi'], x['items']['en'])), pro=x['pro']) for x in d['tiers']]
    faqs = [('faq-%d' % (i + 1), _pair(f['q']), _pair(f['a'])) for i, f in enumerate(d['faqs'])]
    sections = plans_block(_pair(d['price_h']), tiers) + faq_block(_pair(d['support_h']), faqs)
    redirect = """<script>
/* Smart link: on mobile, jump straight to the right store. Add ?stay=1 to look at the page on a phone. */
(function () {
  try {
    if (/[?&](stay|nogo)=1/.test(location.search)) return;
    var ua = navigator.userAgent || navigator.vendor || '';
    var isIOS = /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && 'ontouchend' in document);
    var isAndroid = /Android/.test(ua);
    if (isIOS) location.replace('%s');
    else if (isAndroid) location.replace('%s');
  } catch (e) { /* no redirect: the page with both store buttons still works */ }
})();
</script>
""" % (ST_IOS, ST_PLAY)
    stores = store_buttons(ST_IOS, ST_PLAY)
    dl = '<p class="sec-sub" style="margin:0 0 14px">%s</p>' % t(*_pair(d['dl']))
    page = product_page('synqtag', (d['title'], 'SynqTag – Edit song details, written straight into the file'), (d['desc'], seo.PRODUCT_DESC['/synqtag']), 'synqtag', '<a href="/">SYNQ Studio</a> / <a href="/synq">Synq</a> / SynqTag',
                        _pair(d['h1']), sub, stores, '<img class="appicon" src="/store/synqtag_icon.png" width="300" height="300" alt="SynqTag" decoding="async" fetchpriority="high" />',
                        features=_features(d), sections=sections, shape=('tag', 1.45),
                        ld=[seo.software_app('/synqtag', 'SynqTag', html.unescape(d['desc']) if lang == 'vi' else seo.PRODUCT_DESC['/synqtag'], 'MultimediaApplication', [ST_IOS, ST_PLAY], '/store/synqtag_icon.png', lang)], lang=lang,
                        cta=dict(h2=('Sửa tag cho gọn.', 'Tidy up your tags.'), buttons=stores,
                                 sub=('Tải miễn phí, thử với một file trước.', 'Free to download. Try it on one file first.'),
                                 links='<p class="sec-sub"><a href="/synqtag-privacy">%s</a> · <a href="/support">%s</a></p>' % (t('Quyền riêng tư', 'Privacy'), t('Hỗ trợ', 'Support'))))
    return page.replace('<script src="/chrome.js" defer>', redirect + '<script src="/chrome.js" defer>', 1)


def music_check_page(lang=None):
    d = _load('music-check')
    sub = ('Music Check phân tích file nhạc trên máy bạn và nói thật: lossless xịn, hay chỉ là đồ up-scale từ MP3. Kèm một player nghe nhạc local đơn giản.',
           'Music Check analyses the files on your device and tells you the truth: genuine lossless, or just an upscale from MP3. Plus a simple local music player.')
    stores = store_buttons(MC_IOS, MC_PLAY, ids=('mc-appstore', 'mc-playstore'))
    note = '<p class="sec-sub" id="mc-redirect" aria-live="polite" style="min-height:1.2em;margin-top:16px"></p>'
    page = product_page('music-check', (d['title'], 'Music Check – Is your music really lossless?'), (d['desc'], seo.PRODUCT_DESC['/music-check']), 'music-check', '<a href="/">SYNQ Studio</a> / <a href="/synq">Synq</a> / Music Check',
                        _pair(d['h1']), sub, stores, '<img src="/img/musiccheck-phone.webp" width="520" height="1128" alt="" decoding="async" fetchpriority="high" />',
                        features=_features(d), hero_note=note, shape=('lens', 1.2),
                        ld=[seo.software_app('/music-check', 'Music Check', html.unescape(d['desc']) if lang == 'vi' else seo.PRODUCT_DESC['/music-check'], 'MultimediaApplication', [MC_IOS, MC_PLAY], '/store/musiccheck_icon.png', lang)], lang=lang,
                        cta=dict(h2=('Kiểm tra thử một bài.', 'Check one file.'), buttons=stores,
                                 sub=('Tải miễn phí, không cần tài khoản.', 'Free to download, no account needed.'),
                                 links='<p class="sec-sub"><a href="/music-check-privacy">%s</a> · <a href="/support">%s</a></p>' % (t('Quyền riêng tư', 'Privacy'), t('Hỗ trợ', 'Support'))))
    script = """<script>
// Smart "universal" download link: send mobile visitors straight to the right store, highlight it on desktop. Both buttons stay as a manual fallback.
(function () {
  var IOS = '%s', ANDROID = '%s';
  var ua = navigator.userAgent || '';
  var isIOS = /iPad|iPhone|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var isAndroid = /Android/.test(ua);
  var vi = (document.documentElement.lang === 'vi');
  var note = document.getElementById('mc-redirect');
  if (isIOS || isAndroid) {
    var target = isIOS ? IOS : ANDROID;
    var btn = document.getElementById(isIOS ? 'mc-appstore' : 'mc-playstore');
    if (btn) btn.classList.add('detected');
    if (note) note.textContent = vi ? 'Đang chuyển tới cửa hàng ứng dụng…' : 'Taking you to the app store…';
    setTimeout(function () { window.location.replace(target); }, 900);
  }
})();
</script>
""" % (MC_IOS, MC_PLAY)
    return page.replace('<script defer src="/_vercel', script + '<script defer src="/_vercel', 1)


def synq_hub(gs, lang=None):
    from build_pages import APPSTORE, PLAY
    rows = [
        (False, ('Chỉnh theo tai nghe của bạn', 'Tuned to your headphones'),
         ('AutoEQ có sẵn đường chỉnh cho hơn 6.000 mẫu tai nghe và IEM. Chọn đúng mẫu của bạn là xong.', 'AutoEQ ships with correction curves for 6,000+ headphones and IEMs. Pick yours and you are done.'),
         [('6.000+ profile tai nghe &amp; IEM', '6,000+ headphone &amp; IEM profiles'), ('EQ tham số, có preset tự lưu', 'Parametric EQ with your own presets'), ('Xem tần số theo thời gian thực', 'Live frequency view')], 'synq-phone-2.webp', 'Synq AutoEQ screen'),
        (True, ('Cả thư viện, lossless', 'Your whole library, lossless'),
         ('Duyệt theo bài, nghệ sĩ, album hay thể loại. Mọi thứ chạy offline.', 'Browse by song, artist, album or genre. It all works offline.'),
         [('FLAC, ALAC, WAV, MP3, AAC', 'FLAC, ALAC, WAV, MP3, AAC'), ('Offline 100%, không cần mạng', 'Fully offline, no internet needed')], 'synq-phone-3.webp', 'Synq library screen'),
        (False, ('Hợp với cách bạn nghe', 'Fits how you listen'),
         ('Mix mỗi ngày từ chính nhạc của bạn, kèm thống kê xem bạn hay nghe gì.', 'Daily mixes from your own music, plus stats on what you play most.'),
         [('Mix hằng ngày từ thư viện của bạn', 'Daily mixes from your own library'), ('Thời gian nghe, lượt phát, thống kê bài', 'Listening time, plays and track stats'), ('Xem theo ngày, tuần, tháng, năm', 'Day, week, month and year views')], 'synq-phone-4.webp', 'Synq stats screen'),
    ]
    grows = ''.join('<li data-r><a href="%s"><span class="news-date">%s</span><h3 class="news-h">%s</h3>%s%s</a></li>' % (
        x['href'], t(x['tag_vi'], x['tag_en']), t(x['h_vi'], x['h_en']), t(x['p_vi'], x['p_en'], 'p'), ARROW) for x in gs[:6])
    guides = ('<section class="sh-section" id="guides" aria-labelledby="g-h"><div class="wrap"><div class="sec-head"><div>'
              '<h2 id="g-h" class="display" data-r>%s</h2>%s</div><a class="btn ghost" href="/synq/guides">%s%s</a></div>'
              '<ol class="news-list guides-list">%s</ol></div></section>') % (
        t('Bài viết &amp; hướng dẫn', 'Articles &amp; guides'),
        t('Chuyện nghe nhạc lossless: định dạng, DAC, NAS, cách kiểm tra file. Có bài mới thì thêm vào.', 'Notes on listening to lossless: formats, DACs, NAS, how to check a file. New ones get added.', 'p', 'sec-sub'),
        t('Tất cả bài viết', 'All articles'), ARROW, grows)
    more = ('<section class="sh-section" aria-labelledby="m-h"><div class="wrap"><div class="sec-head"><h2 id="m-h" class="display" data-r>%s</h2></div><div class="mini">'
            '<a href="/changelog" data-r><img src="/logo-mark.svg" width="64" height="64" alt="" loading="lazy" /><div><b>%s</b>%s</div></a>'
            '<a href="/synqtag" data-r style="--d:.08s"><img src="/store/synqtag_icon.png" width="64" height="64" alt="" loading="lazy" /><div><b>SynqTag</b>%s</div></a>'
            '<a href="/music-check" data-r style="--d:.16s"><img src="/img/icon-musiccheck.webp" width="64" height="64" alt="" loading="lazy" /><div><b>Music Check</b>%s</div></a>'
            '</div></div></section>') % (
        t('Thêm từ Synq', 'More from Synq'), t('Có gì mới', 'What is new'), t('Nhật ký cập nhật của Synq.', 'Release notes for Synq.', 'span'),
        t('Sửa thẻ nhạc ngay trong file.', 'Edit song tags inside the file.', 'span'), t('Xem file có phải lossless thật.', 'Check if a file is real lossless.', 'span'))
    stores = store_buttons(APPSTORE, PLAY)
    return product_page('synq', ('Synq – App nghe nhạc lossless, chỉnh theo tai nghe của bạn', 'Synq - Lossless music player, tuned to your headphones'),
                        ('Synq là app nghe nhạc phát lossless đúng như file gốc, có AutoEQ cho hơn 6.000 tai nghe, lời bài hát đồng bộ và thư viện gọn gàng. iOS và Android. Kèm bài viết về nhạc lossless.',
                         'Synq is a music player with true lossless audio, AutoEQ for 6,000+ headphones, synced lyrics and a tidy library. iOS and Android. Plus articles and guides on lossless music.'),
                        'synq', '<a href="/">SYNQ Studio</a> / Synq',
                        ('Synq: nhạc lossless, chỉnh theo tai bạn.', 'Synq: lossless music, tuned to you.'),
                        ('Synq là app nghe nhạc phát lossless đúng như file gốc. Có AutoEQ cho hơn 6.000 tai nghe, lời đồng bộ theo bài và thư viện gọn gàng.',
                         'Synq is a music player that plays lossless exactly as the file is. It has AutoEQ for 6,000+ headphones, synced lyrics and a tidy library.'),
                        stores, '<img src="/img/synq-phone-1.webp" width="520" height="1128" alt="" decoding="async" fetchpriority="high" /><img src="/img/synq-phone-3.webp" width="520" height="1128" alt="" decoding="async" />',
                        rows=rows, sections=guides + more, shape=('note', 1.3, .58),
                        ld=[seo.software_app('/synq', 'Synq', seo.PRODUCT_DESC_VI['/synq'] if lang == 'vi' else seo.PRODUCT_DESC['/synq'], 'MultimediaApplication', [APPSTORE, PLAY], '/logo-mark.svg', lang)], lang=lang,
                        cta=dict(h2=('Thử nghe xem.', 'Give it a listen.'), buttons=stores,
                                 sub=('Tải miễn phí. Nghe nhạc có sẵn trong máy thì không cần tài khoản.', 'Free to download. Playing your own files needs no account.'),
                                 links='<p class="sec-sub"><a href="/support">%s</a> · <a href="/privacy">%s</a></p>' % (t('Hỗ trợ', 'Support'), t('Quyền riêng tư', 'Privacy'))))


def not_found_page():
    main = """<main id="main-content">
  <section class="hero nf" aria-label="404">
    <canvas class="hero-fx" aria-hidden="true"></canvas>
    <div class="wrap hero-in">
      <p class="nf-code">404</p>
      <h1 class="display" data-lang-block="vi">Trang này không có ở đây.</h1>
      <h1 class="display" data-lang-block="en">This page isn't here.</h1>
      %(p)s
      <nav class="hero-cta" aria-label="%(nav)s">
        <a class="btn accent" href="/">%(home)s</a>
        <a class="btn ghost" href="/kagezan">Kagezan</a>
        <a class="btn ghost" href="/synq">Synq</a>
        <a class="btn ghost" href="/support">%(sup)s</a>
      </nav>
    </div>
  </section>
</main>""" % dict(p=t('Có thể link đã đổi hoặc bị gõ sai một chữ. Đi tiếp từ đây nhé.', 'The link may have moved, or has a typo. Carry on from here.', 'p', 'lede'),
                  nav='Liên kết / Links', home=t('Trang chủ', 'Home'), sup=t('Hỗ trợ', 'Support'))
    page = head('Page not found - SYNQ Studio', "This page isn't here. Head back to SYNQ Studio, Kagezan, Synq or Support.", '/404', 'studio nf-page', noindex=True)
    return page + header('light') + '\n' + main + '\n' + footer('light') + TAIL
