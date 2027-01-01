"""Khac Tinh (Incursion: Two Earths) pages: /khactinh (vi + /en) and three store-linked pages, one bilingual URL each:
/khactinh-privacy, /khactinh-support, /khactinh-delete-account. Copy lives here.
What the game really stores is decided in the game repo (~/Documents/KhacTinh, server/hub.ts): when that changes, or when real
ads / purchases are switched on, update PRIVACY below and UPDATED before the store build goes out."""
from html import escape
from pathlib import Path

import i18n
import seo
from build_pages import TAIL, head, t
from chrome import footer, header
from templates import BRANDS, faq_page, legal_page, store_buttons

BRAND = BRANDS['khactinh']
PATH = BRAND['href']
TITLE = ('Khắc Tinh: Xâm Lấn', 'Incursion: Two Earths')
SHORT = ('Khắc Tinh', 'Incursion')
UPDATED = ('1/1/2027', '1 January 2027')
MAIL = f'<a href="mailto:{seo.EMAIL}">{seo.EMAIL}</a>'
# The game on the web. The deletion tool signs in with Google/Apple, so it has to stay on the address registered with them.
GAME = 'https://khactinh.manhduc-duong0912.workers.dev'
TOOL = GAME + '/delete-account'
# Paste the approved URLs here to switch the store badges on.
APP_STORE = ''
PLAY = ''

SUPPORT = (PATH + '-support', 'Hỗ trợ', 'Support')
PRIVACY = (PATH + '-privacy', 'Quyền riêng tư', 'Privacy')
DELETE = (PATH + '-delete-account', 'Xoá tài khoản', 'Delete account')
EYEBROW = f'<a href="{PATH}">{t(*SHORT)}</a>'


def para(vi, en):
    return t(vi, en, tag='p')


def items(vi, en):
    # One span per item: list items are flex rows, a bare <b> would become its own column.
    return ''.join(f'<ul data-lang-block="{lang}">' + ''.join(f'<li><span>{x}</span></li>' for x in xs) + '</ul>\n'
                   for lang, xs in (('vi', vi), ('en', en)))


def legal(slug, title, desc, h1, intro, sections, **kw):
    body = (f'<section class="page-hero"><span class="eyebrow">{EYEBROW}</span>\n{t(*h1, tag="h1")}\n{t(*intro, tag="p", cls="subtitle")}</section>\n'
            f'<div class="last-updated" role="note">{t("Cập nhật: " + UPDATED[0], "Last updated: " + UPDATED[1])}</div>\n')
    for n, (vi, en, inner) in enumerate(sections, 1):
        body += f'<section class="policy-section reveal"><h2><span class="num" aria-hidden="true">{n}</span>{t(vi, en)}</h2>\n{inner}</section>\n'
    return legal_page(slug, title, desc, body, brand='khactinh', **kw)


def privacy():
    return legal(
        'khactinh-privacy', 'Privacy Policy - Incursion: Two Earths (Khắc Tinh)',
        'What Incursion: Two Earths stores on its server and on your device, what other players see, and how to delete your account.',
        ('Quyền riêng tư của Khắc Tinh', 'Incursion: Two Earths privacy policy'),
        ('Áp dụng cho game Khắc Tinh: Xâm Lấn (tên tiếng Anh: Incursion: Two Earths) của Synq Studio, nhà phát triển 111dots trên Google Play, ở bản iOS, Android và web.',
         'This policy covers the game Incursion: Two Earths (Vietnamese name: Khắc Tinh: Xâm Lấn) by Synq Studio, developer 111dots on Google Play, on iOS, Android and the web.'),
        [
            ('Dữ liệu lưu trên máy chủ', 'What we store on our server', items(
                ['<strong>Tài khoản khách:</strong> một mã và khoá tài khoản ngẫu nhiên, tên và ảnh bạn chọn, số cúp, hạng và kết quả mùa, số trận đã đánh, đã thắng và bỏ ngang, lần dùng tài khoản gần nhất.',
                 '<strong>Nếu bạn liên kết Google hoặc Apple:</strong> chỉ mã người dùng mà Google hoặc Apple cấp riêng cho game, để tìm lại tài khoản trên máy khác, cùng bản chép tiến trình như thẻ, xu và cài đặt. Với Apple, chúng tôi giữ thêm một mã chỉ dùng để huỷ đăng nhập khi bạn xoá tài khoản. Chúng tôi không xin và không lưu email, tên thật, ảnh hay mật khẩu.',
                 '<strong>Báo cáo tên:</strong> nếu bạn báo cáo tên của người khác, hoặc người khác báo cáo tên bạn, chúng tôi giữ tên đó và mã tài khoản của hai bên tối đa 90 ngày để xem lại. Tên nào bị gỡ thì được nhớ tới khi tài khoản bị xoá, để tài khoản đó không đặt lại được.'],
                ['<strong>Your guest account:</strong> a random account code and key, the name and picture you choose, your trophies, rank and season results, battles played, won and left early, and when the account was last used.',
                 '<strong>If you link Google or Apple:</strong> only the user code that Google or Apple gives us for this game, so we can find your account on another device, plus a copy of your progress such as cards, coins and settings. For Apple we also keep a code used only to disconnect the sign-in when you delete your account. We do not ask for or store your email address, real name, photo or password.',
                 '<strong>Name reports:</strong> if you report a player\'s name, or others report yours, we keep the name and the account codes of both players for up to 90 days so we can review it. If a name is removed, we remember it until the account is deleted so it cannot be used again there.'])),
            ('Dữ liệu nằm trên máy của bạn', 'What stays on your device', para(
                'Tiến trình, cài đặt và khoá của tài khoản khách nằm trong bộ nhớ của app hoặc trình duyệt. Game không đặt cookie quảng cáo hay theo dõi.',
                'Your progress, settings and guest account key are kept in the storage of your app or browser. The game does not set advertising or tracking cookies.')),
            ('Người chơi khác thấy gì', 'What other players see', para(
                'Người khác thấy tên, ảnh, số cúp và nước đi của bạn trong trận và trên bảng xếp hạng. Nếu không muốn lộ tên thật thì bạn đừng đặt tên thật.',
                'Other players see your name, picture, trophies and moves in battle and on the leaderboard. Please do not use your real name if you do not want others to see it.')),
            ('Dịch vụ chúng tôi dùng', 'Services we rely on', items(
                ['<strong>Cloudflare</strong> chạy máy chủ và bản web của game. Cloudflare xử lý địa chỉ IP để đưa game tới bạn và chặn phá hoại. Chúng tôi không lưu địa chỉ IP kèm tài khoản.',
                 '<strong>Đăng nhập Google hoặc Apple</strong> chỉ dùng khi bạn chọn.'],
                ['<strong>Cloudflare</strong> hosts our server and the web version of the game. It processes your IP address to deliver the game and block abuse. We do not save your IP address with your account.',
                 '<strong>Google or Apple sign-in</strong> is used only if you choose it.'])
             + para('Chúng tôi không bán dữ liệu cá nhân của bạn.', 'We do not sell your personal data.')),
            ('Lưu bao lâu và cách xoá', 'How long we keep it, and how to delete it', para(
                f'Tài khoản được giữ tới khi bạn xoá. Muốn xoá, mở Hồ sơ trong game rồi chọn <strong>Xoá tài khoản</strong>, hoặc dùng <a href="{DELETE[0]}">trang xoá tài khoản</a>. Tài khoản, tên, cúp, tiến trình và liên kết Google, Apple được xoá khỏi kho dữ liệu của game ngay, và khỏi bản sao lưu tự động của Cloudflare trong vòng 30 ngày.',
                f'We keep your account until you delete it. To delete it, open your profile in the game and choose <strong>Delete account</strong>, or use the <a href="{DELETE[0]}">account deletion page</a>. The account, name, trophies, saved progress and Google or Apple links are removed from our game database right away, and from Cloudflare\'s automatic backups within 30 days.')
             + para(f'Nếu không mở được game hoặc muốn xin bản sao dữ liệu, hãy gửi email tới {MAIL} kèm tên trong game. Chúng tôi có thể hỏi thêm một chi tiết để biết đúng là tài khoản của bạn.',
                    f'If you cannot open the game, or want a copy of your data, email {MAIL} with your in-game name. We may ask for a detail that shows the account is yours.')),
            ('Trẻ em', 'Children', para(
                'Chúng tôi không cố ý thu thập thông tin riêng của trẻ em như tên thật hay cách liên lạc. Nếu bạn nghĩ một trẻ em đã gửi thông tin như vậy, hãy email để chúng tôi xoá.',
                'We do not knowingly collect personal details from children, such as real names or contact information. If you think a child has given us such details, email us and we will delete them.')),
            ('Thay đổi và liên hệ', 'Changes and contact', para(
                f'Khi chính sách thay đổi, chúng tôi cập nhật trang này và ngày ở đầu trang. Câu hỏi xin gửi tới {MAIL}.',
                f'If this policy changes, we will update this page and its date. Questions: {MAIL}.')),
        ])


def delete():
    return legal(
        'khactinh-delete-account', 'Delete Your Account - Incursion: Two Earths (Khắc Tinh)',
        'How to delete your Incursion: Two Earths account, with or without the game installed, and what is removed.',
        ('Xoá tài khoản Khắc Tinh', 'Delete your Incursion account'),
        ('Trang này dành cho game Khắc Tinh: Xâm Lấn (tên tiếng Anh: Incursion: Two Earths) của Synq Studio, nhà phát triển 111dots trên Google Play.',
         'This page is for the game Incursion: Two Earths (Vietnamese name: Khắc Tinh: Xâm Lấn) by Synq Studio, developer 111dots on Google Play.'),
        [
            ('Đã liên kết Google hoặc Apple', 'If you linked Google or Apple', para(
                'Không cần cài game. Bấm nút dưới đây và đăng nhập bằng đúng tài khoản đó. Trang sẽ cho bạn xem tài khoản trước, bạn đồng ý thì mới xoá.',
                'You do not need the game installed. Use the button below and sign in with the same login. We show you the account first, then you confirm.')
             + f'<p class="lg-cta"><a class="btn accent" href="{TOOL}">{t("Đăng nhập để xoá", "Sign in to delete")}</a></p>'),
            ('Xoá ngay trong game', 'Delete from inside the game', items(
                ['Mở game trên máy bạn vẫn chơi.', 'Bấm vào tên ở góc trên bên trái để mở Hồ sơ.', 'Bấm <strong>Xoá tài khoản</strong>, rồi <strong>Xoá hẳn</strong>.'],
                ['Open the game on the device you play on.', 'Tap your name at the top left to open your profile.', 'Tap <strong>Delete account</strong>, then <strong>Delete</strong>.'])
             + para('Cách này dùng được cho cả tài khoản khách. Máy cần có mạng.', 'This also works for guest accounts. You need to be online.')),
            ('Không mở được game', 'If you cannot open the game', para(
                f'Gửi email tới {MAIL} kèm tên trong game. Tài khoản khách không có email hay tên thật, nên chúng tôi có thể hỏi thêm một chi tiết để biết đúng là của bạn.',
                f'Email {MAIL} with your in-game name. A guest account holds no email or real name, so we may ask for a detail that shows it is yours.')),
            ('Những gì bị xoá', 'What is deleted', para(
                'Tài khoản, tên, ảnh, cúp, hạng, số trận, tiến trình đã lưu (thẻ, xu, tinh thể), liên kết Google hoặc Apple, và các báo cáo tên do bạn gửi hoặc về bạn. Xoá ngay và không lấy lại được.',
                'Your account, name, picture, trophies, rank, battle counts, saved progress (cards, coins, crystals), Google or Apple link, and any name reports about you or sent by you. This happens right away and cannot be undone.')),
            ('Những gì còn lại một thời gian', 'What stays for a while', para(
                'Cloudflare, nơi đặt máy chủ, có bản sao lưu tự động của kho dữ liệu. Dữ liệu cũ ở đó tự mất trong vòng 30 ngày. Phần dữ liệu game nằm trên máy của bạn vẫn còn tới khi bạn gỡ app hoặc xoá dữ liệu trình duyệt.',
                'Our host Cloudflare keeps automatic backups of the database, where old data disappears within 30 days. The copy of the game data on your own device stays until you uninstall the app or clear the browser data.')),
        ], steps=True, steps_section=1)


QUESTIONS = [
    ('new-phone', 'Đổi máy thì có mất tài khoản không?', 'Will I lose my account on a new phone?',
     'Không mất nếu bạn đã liên kết Google hoặc Apple. Trên máy cũ, bấm vào tên ở góc trên bên trái để mở Hồ sơ rồi chọn cách đăng nhập. Trên máy mới, đăng nhập lại đúng tài khoản đó là có đủ thẻ, xu và cúp.',
     'Not if you linked Google or Apple. On the old phone, tap your name at the top left to open your profile and choose a sign-in. On the new phone, sign in the same way to get your cards, coins and trophies back.'),
    ('guest', 'Chơi không đăng nhập có được không?', 'Can I play without signing in?',
     'Được. Nhưng tài khoản khách chỉ nằm trên máy đó. Gỡ app, mất máy hoặc xoá dữ liệu trình duyệt là không lấy lại được.',
     'Yes, but a guest account lives on that device only. If you uninstall the app, lose the phone or clear the browser data, it cannot be recovered.'),
    ('rename', 'Đổi tên ở đâu?', 'How do I change my name?',
     'Bấm vào tên ở góc trên bên trái để mở Hồ sơ, rồi chọn Đổi tên.',
     'Tap your name at the top left to open your profile, then choose Rename.'),
    ('report', 'Gặp tên xúc phạm thì làm sao?', 'How do I report an offensive name?',
     'Bấm vào người chơi đó trên bảng xếp hạng, hoặc bấm Báo cáo tên đối thủ ở màn kết quả. Tên đó sẽ bị ẩn trên máy của bạn. Nhiều người cùng báo cáo thì tên bị gỡ.',
     'Tap the player on the leaderboard, or use the report button on the result screen. The name is then hidden on your device. If several players report it, the name is removed.'),
    ('removed', 'Vì sao tên của tôi bị gỡ?', 'Why was my name removed?',
     f'Vì nhiều người chơi đã báo cáo tên đó. Cúp, thẻ và xu không bị ảnh hưởng, bạn chỉ cần đặt tên khác. Nếu bạn thấy tên mình không có gì sai, gửi email tới {MAIL}.',
     f'Several players reported it. Your trophies, cards and coins are not affected, just pick another name. If you think the name was fine, email {MAIL}.'),
    ('offline', 'Mất mạng giữa trận thì sao?', 'What if I lose connection during a battle?',
     'Game tự nối lại. Có mạng lại sớm thì bạn đánh tiếp trận đó, trận đã xong thì game báo kết quả và tính cúp.',
     'The game reconnects by itself. If you are back in time you continue the battle. If it has ended, the game shows the result and counts the trophies.'),
    ('delete', 'Xoá tài khoản thế nào?', 'How do I delete my account?',
     f'Mở Hồ sơ trong game rồi chọn Xoá tài khoản, hoặc dùng <a href="{DELETE[0]}">trang xoá tài khoản</a>.',
     f'Open your profile in the game and choose Delete account, or use the <a href="{DELETE[0]}">account deletion page</a>.'),
]


def support():
    return faq_page(
        'khactinh-support', 'Support - Incursion: Two Earths (Khắc Tinh)',
        'Help for Incursion: Two Earths: moving your account to a new phone, names, reports, lost connections and account deletion.', 'khactinh',
        EYEBROW, ('Hỗ trợ Khắc Tinh', 'Incursion: Two Earths support'),
        ('Câu trả lời nhanh cho game Khắc Tinh: Xâm Lấn. Không thấy câu bạn cần thì gửi email cho chúng tôi.',
         'Quick answers for Incursion: Two Earths (Khắc Tinh: Xâm Lấn). If yours is missing, send us an email.'),
        [('faq', 'Câu hỏi thường gặp', 'Frequently asked questions', QUESTIONS)],
        {'email': seo.EMAIL, 'heading': ('Gửi email cho Synq Studio', 'Email Synq Studio'),
         'hint': ('Nhớ ghi tên trong game, loại máy và chuyện gì đã xảy ra.', 'Please include your in-game name, your phone model and what happened.')},
        [PRIVACY, DELETE], (PATH, 'Về trang Khắc Tinh', 'Back to Incursion'), 'Incursion%20support')


ALT = {
    'battle': ('Một trận đấu trong game', 'A battle in the game'), 'home': ('Trang đầu của game', 'The home screen'),
    'boss': ('Đánh boss nhện', 'Fighting the spider boss'), 'deck': ('Bộ bài tám thẻ', 'A deck of eight cards'),
}
FEATURES = [
    (('Một chạm là vào trận', 'One tap to battle'), ('Bấm Chơi là được ghép với người có số cúp gần bằng bạn.', 'Press Play to be matched with someone close to your trophy count.')),
    (('26 thẻ robot', '26 robot cards'), ('Xếp bộ tám thẻ, nâng cấp từng thẻ và chọn một tuyệt chiêu.', 'Build a deck of eight, upgrade each card and pick one special move.')),
    (('Chơi một mình cũng có', 'Solo modes too'), ('25 màn chiến dịch và 5 con boss.', '25 campaign stages and 5 bosses.')),
]


def landing(lang):
    desc = ('Hai Trái Đất sắp đâm vào nhau. Xếp bộ bài robot, thả quân, giữ nhà và bắn nổ hành tinh bên kia. Mỗi trận chỉ vài phút.',
            'Two Earths are about to collide. Build a deck of robots, hold your side and blow up the other planet. Battles last a few minutes.')

    def shot(key, hero=False):
        return (f'<img src="/img/khactinh-{lang}-{key}.webp" width="600" height="1298" alt="{escape(i18n.pick(ALT[key], lang), quote=True)}"'
                f' decoding="async" {"fetchpriority" if hero else "loading"}="{"high" if hero else "lazy"}" />')

    name, badges = i18n.pick(TITLE, lang), store_buttons(APP_STORE, PLAY, name=i18n.pick(TITLE, lang))
    links = ''.join(f'<li><a href="{p}">{t(vi, en)}</a></li>' for p, vi, en in (SUPPORT, PRIVACY, DELETE))
    features = ''.join(f'<li>{t(*a, tag="h3")}{t(*b, tag="p")}</li>' for a, b in FEATURES)
    app = seo.software_app(PATH, name, i18n.pick(desc, lang), 'GameApplication', [u for u in (APP_STORE, PLAY) if u], BRAND['icon'], lang)
    app['alternateName'] = TITLE[0] if lang == 'en' else TITLE[1]
    page = head(tuple(f'{n} - Synq Studio' for n in TITLE), desc, PATH, 'studio betterscan', og=BRAND['og'], icon=BRAND['icon'], scripts=(), ld=[app], lang=lang,
                og_alt=ALT['battle'], crumb_title=TITLE,
                extra_head='  <link rel="stylesheet" href="/betterscan.css" />\n  <meta property="og:image:width" content="1200" />\n  <meta property="og:image:height" content="630" />\n')
    return page + header('light') + f'''
<main id="main-content">
  <section class="wrap bs-hero">
    <div class="bs-copy">
      <p class="bs-brand"><img src="/img/khactinh-icon.png" width="48" height="48" alt="" />{t(*TITLE)}</p>
      {t('Bắn nổ Trái Đất bên kia trước khi nó đâm vào mình', 'Blow up the other Earth before it hits yours', tag='h1', cls='display')}
      {t(*desc, tag='p', cls='lede')}
      <p class="bs-status">{seo.store_status(APP_STORE, PLAY, lang)}</p>
      <div class="hero-cta">{badges}<a class="btn accent" href="{GAME}/">{t('Chơi thử trên web', 'Play on the web')}</a></div>
      <ul class="bs-links">{links}</ul>
    </div>
    <div class="bs-preview">{shot('battle', hero=True)}</div>
  </section>
  <section class="wrap bs-section">
    <ul class="bs-features">{features}</ul>
  </section>
  <section class="wrap bs-section">
    {t('Trong game', 'In the game', tag='h2', cls='display')}
    <div class="bs-gallery">{''.join(shot(k) for k in ('home', 'boss', 'deck'))}</div>
  </section>
</main>
''' + footer('light') + TAIL


def build(public):
    for lang in i18n.LANGS:
        i18n.write(public, 'khactinh.html', lang, landing(lang))
    for name, page in (('privacy', privacy()), ('support', support()), ('delete-account', delete())):
        (Path(public) / f'khactinh-{name}.html').write_text(page, encoding='utf-8')
    print('built 5 Khac Tinh pages')
