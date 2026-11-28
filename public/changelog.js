/* ============================================================
   SYNQ — Changelog (EN / VI)
   ------------------------------------------------------------
   THÊM BẢN MỚI: chèn 1 object vào ĐẦU mảng RELEASES bên dưới,
   đặt latest:true cho nó và bỏ latest ở bản cũ. Cập nhật version
   trong apk.js. Xong — trang tự render (không cần build).
   notes.en / notes.vi là mảng. Mỗi phần tử là một chuỗi, hoặc
   { k: 'new' | 'improved' | 'fixed', t: '...' } nếu muốn nhóm theo
   Mới / Cải thiện / Sửa lỗi (nhóm chỉ hiện khi có phần tử kiểu này).
   ============================================================ */
(function () {
  'use strict';

  /* ---- Dữ liệu phát hành (mới nhất lên đầu) ---- */
  var RELEASES = [
    {
      version: '1.4.0',
      date: { en: 'August 3, 2026', vi: '3 tháng 8, 2026' },
      platforms: ['Android', 'iOS'],
      latest: true,
      notes: {
        en: [
          'Silent or crackling USB DAC? The app now auto-recovers to your device output — no more dead silence mid-song.',
          'Native DSD playback (DoP + raw DSD up to DSD128), with hardware USB volume even when the screen is off.',
          'Stream your NAS over WebDAV, plus fast A–Z scrolling for large cloud libraries.',
          'Community: listening leaderboards, badges synced to your account, and a nickname (or stay anonymous).',
          'New $0.99/month plan unlocks everything for a full month.',
          'Multi-select to favourite or add to playlists across your whole library and cloud; separate Auto/Manual lyrics tabs; your mini-player and queue survive an app restart.',
          '17 bug fixes: Purist Mode no longer switches itself off, FLAC no longer stutters, ALAC (.m4a) plays, Google/Apple sign-in crash fixed, smoother shuffle, and more.'
        ],
        vi: [
          'DAC USB bị câm hoặc rè? App tự khôi phục về ngõ ra máy — không còn im bặt giữa bài.',
          'Phát DSD gốc (DoP + raw DSD tới DSD128), chỉnh âm lượng phần cứng USB kể cả khi tắt màn hình.',
          'Stream nhạc từ NAS qua WebDAV, thanh cuộn A–Z nhanh cho thư viện cloud lớn.',
          'Cộng đồng: bảng xếp hạng nghe, huy hiệu đồng bộ theo tài khoản, đặt biệt danh (hoặc ẩn danh).',
          'Gói $0.99/tháng mở khoá toàn bộ trong một tháng.',
          'Chọn nhiều bài để thả tim hoặc thêm vào playlist trên toàn thư viện + cloud; tách tab lời Auto/Tự chọn; giữ mini-player và hàng đợi sau khi khởi động lại app.',
          '17 sửa lỗi: Purist hết tự tắt, FLAC hết giật, phát được ALAC (.m4a), hết crash đăng nhập Google/Apple, shuffle mượt hơn, v.v.'
        ]
      }
    },
    {
      version: '1.3.0',
      date: { en: 'July 14, 2026', vi: '14 tháng 7, 2026' },
      platforms: ['iOS', 'Android'],
      notes: {
        en: [
          'USB bit-perfect playback for external DACs — native sample rate, up to 32-bit.',
          'New Bit-Perfect subscription ($0.99/mo) for pure lossless USB output.',
          'Cloud cover art now loads reliably on OneDrive, Dropbox & Google Drive.',
          'Home now blends your cloud and local tracks into one smart queue.',
          'Live EQ — hear tuning changes instantly, no "apply" step.',
          'Albums sort correctly by disc & track number.',
          'Honest lossless badges and assorted fixes.'
        ],
        vi: [
          'Phát bit-perfect qua DAC USB rời — đúng sample rate gốc, tới 32-bit.',
          'Gói Bit-Perfect mới ($0.99/tháng) cho ngõ ra USB lossless thuần.',
          'Ảnh bìa nhạc cloud tải ổn định trên OneDrive, Dropbox & Google Drive.',
          'Trang chủ trộn nhạc cloud và nhạc máy vào chung một hàng đợi thông minh.',
          'EQ trực tiếp — nghe thay đổi ngay, không cần bấm "áp dụng".',
          'Album sắp xếp đúng theo số đĩa & số track.',
          'Nhãn lossless trung thực và nhiều sửa lỗi khác.'
        ]
      }
    },
    {
      version: '1.2.0',
      date: { en: 'July 5, 2026', vi: '5 tháng 7, 2026' },
      platforms: ['iOS', 'Android'],
      notes: {
        en: [
          'Purist Mode — a focused, distraction-free listening experience.',
          'Fixed lock-screen playback controls on iOS.',
          'Performance, stability and battery improvements.'
        ],
        vi: [
          'Chế độ Purist — trải nghiệm nghe tập trung, không xao nhãng.',
          'Sửa điều khiển phát nhạc trên màn hình khoá iOS.',
          'Cải thiện hiệu năng, độ ổn định và pin.'
        ]
      }
    },
    {
      version: '1.0.0',
      date: { en: 'June 21, 2026', vi: '21 tháng 6, 2026' },
      platforms: ['iOS', 'Android'],
      notes: {
        en: [
          'First public release on iOS & Android.',
          'True lossless playback — FLAC, ALAC, WAV, MP3, AAC.',
          'AutoEQ for 6,000+ headphones & IEMs.',
          'WiFi transfer, Android Auto & CarPlay.',
          'Synced, line-by-line lyrics.'
        ],
        vi: [
          'Bản phát hành công khai đầu tiên trên iOS & Android.',
          'Phát lossless đúng chuẩn — FLAC, ALAC, WAV, MP3, AAC.',
          'AutoEQ cho hơn 6.000 mẫu tai nghe & IEM.',
          'Truyền qua WiFi, Android Auto & CarPlay.',
          'Lời bài hát đồng bộ từng dòng.'
        ]
      }
    }
  ];

  var GROUPS = {
    new: { en: 'New', vi: 'Mới' }, improved: { en: 'Improved', vi: 'Cải thiện' }, fixed: { en: 'Fixed', vi: 'Sửa lỗi' }
  };
  var ORDER = ['new', 'improved', 'fixed'];
  var APPSTORE_URL = 'https://apps.apple.com/vn/app/synq-hires-offline-music/id6782488036';
  var PLAYSTORE_URL = 'https://play.google.com/store/apps/details?id=com.synqmusic.app';

  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function both(vi, en) { return '<span data-lang-block="vi">' + vi + '</span><span data-lang-block="en">' + en + '</span>'; }

  function notesHtml(rel, lang) {
    var list = rel.notes[lang] || rel.notes.en;
    var grouped = list.some(function (n) { return typeof n === 'object'; });
    if (!grouped) return '<ul class="cl-notes" data-lang-block="' + lang + '">' + list.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>';
    var out = '<div data-lang-block="' + lang + '">';
    ORDER.forEach(function (k) {
      var items = list.filter(function (n) { return typeof n === 'object' && n.k === k; });
      if (!items.length) return;
      out += '<h3 class="cl-group">' + GROUPS[k][lang] + '</h3><ul class="cl-notes">' + items.map(function (n) { return '<li>' + esc(n.t) + '</li>'; }).join('') + '</ul>';
    });
    return out + '</div>';
  }

  function render() {
    var latest = RELEASES[0];
    var apk = window.SYNQ_APK || { version: latest.version };
    var host = document.getElementById('latest-download');
    if (host) host.innerHTML =
      '<div><h2 class="cl-latest-h">Synq <span>v' + esc(apk.version) + '</span></h2>' +
      '<p class="cl-latest-p">iOS &amp; Android</p></div>' +
      '<div class="stores"><a class="btn" href="' + APPSTORE_URL + '" target="_blank" rel="noopener">App Store</a>' +
      '<a class="btn ghost" href="' + PLAYSTORE_URL + '" target="_blank" rel="noopener">Google Play</a></div>';
    var list = document.getElementById('changelog-list');
    if (!list) return;
    list.innerHTML = RELEASES.map(function (rel) {
      return '<li class="cl-rel' + (rel.latest ? ' is-latest' : '') + '"><div class="cl-meta"><span class="cl-ver">v' + esc(rel.version) + '</span>' +
        (rel.latest ? '<span class="pill">' + both('Mới nhất', 'Latest') + '</span>' : '') +
        '<span class="cl-date">' + both(esc(rel.date.vi), esc(rel.date.en)) + '</span>' +
        '<span class="cl-plat">' + (rel.platforms || []).map(esc).join(' · ') + '</span></div>' +
        '<div class="cl-body">' + notesHtml(rel, 'vi') + notesHtml(rel, 'en') + '</div></li>';
    }).join('');
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', render); else render();
})();
