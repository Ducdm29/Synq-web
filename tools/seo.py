"""SEO helpers shared by every generator: site constants, JSON-LD builders, head meta.

JSON-LD rules of this site
  * One <script type="application/ld+json"> per page, a single @graph (Organization + WebSite on every page).
  * Only mark up what is visible on the page (FAQPage is parsed from the page's own accordion, see faq_nodes).
  * Split pages (tools/i18n.py) are one language each: lang="vi" pages get Vietnamese names/descriptions, lang="en" pages English,
    and every page-level node carries inLanguage. The old bilingual pages (store-linked, lang="en") keep English markup.
  * No other game's name, no release date, no spoilers (rules: kagezan-marketing/references/rules.md).
"""
import html, json, re

SITE = 'https://www.synqstudio.cloud'          # apex 308-redirects to www, so www is canonical
ORG_ID = SITE + '/#organization'
WEBSITE_ID = SITE + '/#website'
YOUTUBE = 'https://www.youtube.com/@tastreamer2766'
EMAIL = 'support.synq@gmail.com'
TRAILER_ID = 'zWY75PKj-zM'
TRAILER_UPLOAD_DATE = '2026-12-02T19:01:02+07:00'                      # YYYY-MM-DD of the trailer on YouTube; left out of the markup while empty

# Images. Copies under /img so the markup does not expose the game's old working folder name.
OG_DEFAULT = '/img/kagezan-og.jpg'              # 1024x500
KZ_ICON = '/img/kagezan-icon.png'               # 256x256
KZ_SHOTS = ['/img/kagezan-shot-1.jpg', '/img/kagezan-shot-2.jpg', '/img/kagezan-shot-3.jpg']   # 1280x720

# English one-liners (the SynqTag and Music Check pages carry Vietnamese meta descriptions; markup and llms.txt stay English).
PRODUCT_DESC = {
    '/synq': 'Synq is a music player with true lossless audio, AutoEQ for 6,000+ headphones, synced lyrics and a tidy library. iOS and Android.',
    '/synqtag': 'SynqTag edits song titles, artists, albums, covers and lyrics and writes them straight into your original music files. Batch editing, online cover and lyrics lookup, fully on-device. iOS and Android.',
    '/music-check': 'Music Check analyses your music files (codec, sample rate, spectrum, cutoff) and tells you whether they are genuine lossless or an MP3 disguised as FLAC. Includes a local music player. iOS and Android.',
}

# Vietnamese breadcrumb labels for the split pages (lang="vi").
CRUMBS_VI = {'Home': 'Trang chủ', 'News': 'Tin', 'Guides': 'Bài viết', 'Help': 'Hỗ trợ', 'Support': 'Hỗ trợ', 'Privacy': 'Quyền riêng tư',
             'Terms': 'Điều khoản', 'Delete account': 'Xoá tài khoản', "What's new": 'Có gì mới', 'Get Synq': 'Tải Synq'}

PRODUCT_DESC_VI = {
    '/synq': 'Synq là app nghe nhạc phát lossless đúng như file gốc, có AutoEQ cho hơn 6.000 tai nghe, lời bài hát đồng bộ và thư viện gọn gàng. iOS và Android.',
}

# path -> (breadcrumb label, parent path).  Home is the root of every trail.
CRUMBS = {
    '/kagezan': ('Kagezan', '/'), '/kagezan/news': ('News', '/kagezan'),
    '/kagezan-support': ('Support', '/kagezan'), '/kagezan-privacy': ('Privacy', '/kagezan'),
    '/kagezan-terms': ('Terms', '/kagezan'), '/kagezan-delete-account': ('Delete account', '/kagezan'),
    '/synq': ('Synq', '/'), '/synq/guides': ('Guides', '/synq'), '/changelog': ("What's new", '/synq'), '/get': ('Get Synq', '/synq'),
    '/support': ('Support', '/synq'), '/privacy': ('Privacy', '/synq'), '/terms': ('Terms', '/synq'), '/delete-account': ('Delete account', '/synq'),
    '/synqtag': ('SynqTag', '/'), '/synqtag-privacy': ('Privacy', '/synqtag'),
    '/music-check': ('Music Check', '/'), '/music-check-privacy': ('Privacy', '/music-check'),
    '/betterscan': ('Better Scan', '/'), '/betterscan-privacy': ('Privacy', '/betterscan'),
    '/betterscan-terms': ('Terms', '/betterscan'), '/betterscan-support': ('Support', '/betterscan'),
    '/betterstorage': ('Better Storage', '/'), '/betterstorage-privacy': ('Privacy', '/betterstorage'),
    '/betterstorage-terms': ('Terms', '/betterstorage'), '/betterstorage-support': ('Support', '/betterstorage'),
    '/khactinh': ('Khắc Tinh', '/'), '/khactinh-privacy': ('Privacy', '/khactinh'),
    '/khactinh-support': ('Support', '/khactinh'), '/khactinh-delete-account': ('Delete account', '/khactinh'),
    '/help': ('Help', '/'),
}


def plain(s):
    """HTML fragment -> one line of text."""
    s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def url(path):
    return SITE + path if path.startswith('/') else path


ORG_DESC = {'en': 'Synq Studio is a small studio making games and music apps: Kagezan, a mobile samurai parry action game, and Synq, a lossless music player.',
            'vi': 'Synq Studio là một studio nhỏ làm game và app nghe nhạc: Kagezan, game hành động samurai gạt đòn trên điện thoại, và Synq, app nghe nhạc lossless.'}


def lpath(path, lang):
    """the URL path of a page in this language (only split pages have an /en twin)"""
    import i18n
    return i18n.en_path(path) if lang == 'en' and i18n.is_split(path) else path


def organization(lang=None):
    return {
        '@type': 'Organization', '@id': ORG_ID, 'name': 'Synq Studio', 'alternateName': 'SYNQ Studio', 'url': SITE + '/',
        'logo': {'@type': 'ImageObject', 'url': SITE + '/logo-mark.svg', 'width': 120, 'height': 120},
        'description': ORG_DESC['vi' if lang == 'vi' else 'en'],
        'sameAs': [YOUTUBE],
        'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': EMAIL, 'availableLanguage': ['English', 'Vietnamese']},
    }


def website():
    return {'@type': 'WebSite', '@id': WEBSITE_ID, 'name': 'Synq Studio', 'url': SITE + '/', 'inLanguage': ['en', 'vi'], 'publisher': {'@id': ORG_ID}}


def breadcrumb(items, lang=None):
    """items: [(name, path)] without Home. Paths are Vietnamese paths; on an English page they become /en URLs."""
    trail = [('Home', '/')] + list(items)
    name = lambda n: CRUMBS_VI.get(n, n) if lang == 'vi' else n
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': name(n), 'item': url(lpath(p, lang))} for i, (n, p) in enumerate(trail)]}


def auto_breadcrumb(path, title=None, lang=None):
    if path in CRUMBS:
        chain, p = [], path
        while p in CRUMBS:
            chain.append((CRUMBS[p][0], p)); p = CRUMBS[p][1]
        return breadcrumb(list(reversed(chain)), lang)
    for prefix, parent in (('/synq/guides/', '/synq/guides'), ('/kagezan/news/', '/kagezan/news')):
        if path.startswith(prefix) and title:
            return breadcrumb(auto_chain(parent) + [(title, path)], lang)
    return None


def auto_chain(path):
    chain, p = [], path
    while p in CRUMBS:
        chain.append((CRUMBS[p][0], p)); p = CRUMBS[p][1]
    return list(reversed(chain))


def video_object(video_id, name, description, thumbs, upload_date=None, vertical=False):
    d = {'@type': 'VideoObject', 'name': name, 'description': description,
         'thumbnailUrl': [url(x) for x in thumbs],
         'embedUrl': 'https://www.youtube.com/embed/' + video_id,
         'url': 'https://www.youtube.com/watch?v=' + video_id,
         'publisher': {'@id': ORG_ID}, 'isFamilyFriendly': True}
    if upload_date:  # Google wants a full date-time with a timezone (Search Console 2026-12-01)
        d['uploadDate'] = upload_date if 'T' in upload_date else upload_date + 'T00:00:00+07:00'
    return d


def software_app(path, name, desc, category, store_urls=(), image=None, lang=None):
    """Same @id on both language pages (one app); url and description follow the page language. inLanguage = the app's languages."""
    d = {'@type': ['SoftwareApplication', 'MobileApplication'], '@id': url(path) + '#app', 'name': name, 'description': desc, 'url': url(lpath(path, lang)),
         'applicationCategory': category, 'operatingSystem': 'iOS, Android', 'publisher': {'@id': ORG_ID}, 'inLanguage': ['en', 'vi']}
    if image: d['image'] = url(image)
    if store_urls: d['sameAs'] = list(store_urls)
    return d


def store_status(app_store, play, lang='en', form='short'):
    """Availability wording for every store state. form: 'short' (pill / one line) or 'sentence' (descriptions, JSON-LD, facts)."""
    vi = lang == 'vi'
    if app_store and play:
        s = ('Có trên App Store và Google Play', 'Out now on the App Store and Google Play')
        l = ('Đã có trên App Store (iOS) và Google Play (Android).', 'Out now on the App Store (iOS) and Google Play (Android).')
    elif play:
        s = ('Đã có trên Google Play · iOS sắp có', 'Out now on Google Play · iOS coming soon')
        l = ('Đã có trên Google Play (Android), bản iOS sắp có.', 'Out now on Google Play for Android; the iOS version is coming soon.')
    elif app_store:
        s = ('Đã có trên App Store · Android sắp có', 'Out now on the App Store · Android coming soon')
        l = ('Đã có trên App Store (iOS), bản Android sắp có.', 'Out now on the App Store for iOS; the Android version is coming soon.')
    else:
        s = ('Sắp ra mắt trên iOS &amp; Android', 'Coming soon on iOS &amp; Android')
        l = ('Sắp ra mắt trên iOS và Android.', 'Coming soon on iOS and Android.')
    return (l if form == 'sentence' else s)[0 if vi else 1]


GAME_DESC = {
    'en': 'Kagezan: Samurai Parry is a free-to-play mobile samurai action game built around the parry. Read the enemy, deflect at the right instant, break their posture and finish them across 20 chapters, with a boss fight in every chapter.',
    'vi': 'Kagezan: Samurai Parry là game hành động samurai miễn phí trên điện thoại, xoay quanh đòn gạt. Đọc nhịp kiếm của địch, gạt đúng lúc, làm vỡ thế rồi kết liễu, qua 20 chương, chương nào cũng có một trận đánh trùm.'}
GAME_GENRE = {'en': ['Action', 'Samurai', 'Parry and deflect combat', 'Boss fights'],
              'vi': ['Hành động', 'Samurai', 'Đối kháng gạt đòn', 'Đánh trùm']}
TRAILER_DESC = {'en': 'Official trailer for Kagezan: Samurai Parry, a mobile samurai parry action game with a boss fight in every chapter.',
                'vi': 'Trailer chính thức của Kagezan: Samurai Parry, game hành động samurai gạt đòn trên điện thoại, chương nào cũng có một trận đánh trùm.'}


def kagezan_game(app_store='', play='', trailer_date=TRAILER_UPLOAD_DATE, lang=None):
    """The /kagezan VideoGame + MobileApplication. Store URLs join sameAs automatically once common.APP_STORE / PLAY are filled.
    The same @id on /kagezan and /en/kagezan (one game); name, description and genre follow the page language.
    inLanguage is the game's own languages (it ships in Vietnamese and English), not the page's."""
    L = 'vi' if lang == 'vi' else 'en'
    same = [u for u in (app_store, play) if u]
    d = {
        '@type': ['VideoGame', 'MobileApplication'], '@id': SITE + '/kagezan#game',
        'name': 'Kagezan', 'alternateName': 'Kagezan: Samurai Parry', 'url': SITE + lpath('/kagezan', lang),
        'description': GAME_DESC[L] + ' ' + store_status(app_store, play, L, 'sentence'),
        'genre': GAME_GENRE[L],
        'keywords': 'samurai game, parry game, boss fight game, mobile action game, iOS, Android',
        'gamePlatform': ['iOS', 'Android'], 'operatingSystem': 'iOS, Android', 'applicationCategory': 'GameApplication',
        'playMode': 'SinglePlayer', 'inLanguage': ['en', 'vi'],
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'url': SITE + lpath('/kagezan', lang)},
        'publisher': {'@id': ORG_ID}, 'creator': {'@id': ORG_ID},
        'image': [url(OG_DEFAULT), url(KZ_ICON)], 'screenshot': [url(x) for x in KZ_SHOTS],
        'trailer': video_object(TRAILER_ID, 'Kagezan: Samurai Parry official trailer', TRAILER_DESC[L], ['/img/kagezan-trailer.jpg'], trailer_date),
    }
    if same: d['sameAs'] = same
    return d


def faq_nodes(page_html, lang=None):
    """FAQPage from the page's own visible accordion (details.fq-item), the page language's side (English on the old bilingual pages).
    None if there is no accordion."""
    L = 'vi' if lang == 'vi' else 'en'
    items = []
    for m in re.finditer(r'<details class="fq-item"[^>]*>(.*?)</details>', page_html, re.S):
        blk = m.group(1)
        q = re.search(r'<span class="fq-q">.*?<span data-lang-block="%s">(.*?)</span>%s' % (L, '</span>' if L == 'en' else '<span data-lang-block="en">'), blk, re.S)
        a = re.search(r'<div class="fq-a-in">(.*)</div></div>\s*$', blk, re.S)
        if not (q and a): continue
        if L == 'vi':
            en = re.search(r'<(p|div) data-lang-block="vi">(.*?)</\1>\s*<(?:p|div) data-lang-block="en">', a.group(1), re.S)
        else:
            en = re.search(r'<(p|div) data-lang-block="en">(.*)$', a.group(1), re.S)
        if not en: continue
        ans = plain(re.sub(r'</(p|div)>\s*$', '', en.group(2)))
        if ans: items.append({'@type': 'Question', 'name': plain(q.group(1)), 'acceptedAnswer': {'@type': 'Answer', 'text': ans}})
    if not items: return None
    d = {'@type': 'FAQPage', 'mainEntity': items}
    if lang: d['inLanguage'] = lang
    return d


def script(nodes, lang=None):
    """One JSON-LD script tag: Organization + WebSite + the page's nodes, as a single @graph."""
    graph = [organization(lang), website()] + [n for n in nodes if n]
    data = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, indent=1).replace('</', '<\\/')
    return '  <script type="application/ld+json">\n%s\n  </script>\n' % data


# ---------------------------------------------------------------- dates
import datetime, os, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def file_date(path):
    """Real modification date of a tracked file: its last commit date, or today when it has uncommitted changes (or is new)."""
    rel = os.path.relpath(path, ROOT)
    try:
        dirty = subprocess.run(['git', '-C', ROOT, 'status', '--porcelain', '--', rel], capture_output=True, text=True, timeout=20).stdout.strip()
        if not dirty:
            d = subprocess.run(['git', '-C', ROOT, 'log', '-1', '--format=%cs', '--', rel], capture_output=True, text=True, timeout=20).stdout.strip()
            if d: return d
    except Exception:
        pass
    return datetime.date.today().isoformat()


def blog_posting(path, headline, description, published, modified, image, video=None, lang=None):
    """path: the Vietnamese path. On a split page the post is one language; it names its translation (workTranslation /
    translationOfWork) so the two read as one story in two languages."""
    vi_path, path = path, lpath(path, lang)
    d = {'@type': 'BlogPosting', '@id': url(path) + '#post', 'mainEntityOfPage': {'@type': 'WebPage', '@id': url(path), 'url': url(path)},
         'headline': headline, 'description': description, 'image': [url(image)],
         'datePublished': published, 'dateModified': modified,
         'author': {'@type': 'Organization', '@id': ORG_ID, 'name': 'Synq Studio', 'url': SITE + '/'},
         'publisher': {'@type': 'Organization', '@id': ORG_ID, 'name': 'Synq Studio', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/logo-mark.svg'}}, 'inLanguage': lang or ['en', 'vi'], 'about': {'@id': SITE + '/kagezan#game'}}
    if lang == 'en': d['translationOfWork'] = {'@id': url(vi_path) + '#post'}
    elif lang == 'vi': d['workTranslation'] = {'@id': url(lpath(vi_path, 'en')) + '#post'}
    if video: d['video'] = video
    return d
