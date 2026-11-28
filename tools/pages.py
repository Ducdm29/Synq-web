"""Small standalone pages built on the shared chrome: /get and /changelog."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chrome import header, footer
from build_pages import head, t, ARROW, TAIL, APPSTORE, PLAY
from templates import store_buttons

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
