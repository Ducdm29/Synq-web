"""SEO helpers shared by every generator: site constants, JSON-LD builders, head meta.

JSON-LD rules of this site
  * One <script type="application/ld+json"> per page, a single @graph (Organization + WebSite on every page).
  * Only mark up what is visible on the page (FAQPage is parsed from the page's own accordion, see faq_nodes).
  * The page is lang="en", so every string in the markup is English.
  * No other game's name, no release date, no spoilers (rules: kagezan-marketing/references/rules.md).
"""
import html, json, re

SITE = 'https://www.synqstudio.cloud'          # apex 308-redirects to www, so www is canonical
ORG_ID = SITE + '/#organization'
WEBSITE_ID = SITE + '/#website'
YOUTUBE = 'https://www.youtube.com/@tastreamer2766'
EMAIL = 'support.synq@gmail.com'
TRAILER_ID = '9bsbAjBWP_E'
TRAILER_UPLOAD_DATE = '2026-11-14'                        # YYYY-MM-DD of the trailer on YouTube; left out of the markup while empty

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

# path -> (breadcrumb label, parent path).  Home is the root of every trail.
CRUMBS = {
    '/kagezan': ('Kagezan', '/'), '/kagezan/news': ('News', '/kagezan'),
    '/kagezan-support': ('Support', '/kagezan'), '/kagezan-privacy': ('Privacy', '/kagezan'),
    '/kagezan-terms': ('Terms', '/kagezan'), '/kagezan-delete-account': ('Delete account', '/kagezan'),
    '/synq': ('Synq', '/'), '/synq/guides': ('Guides', '/synq'), '/changelog': ("What's new", '/synq'), '/get': ('Get Synq', '/synq'),
    '/support': ('Support', '/synq'), '/privacy': ('Privacy', '/synq'), '/terms': ('Terms', '/synq'), '/delete-account': ('Delete account', '/synq'),
    '/synqtag': ('SynqTag', '/'), '/synqtag-privacy': ('Privacy', '/synqtag'),
    '/music-check': ('Music Check', '/'), '/music-check-privacy': ('Privacy', '/music-check'),
    '/help': ('Help', '/'),
}


def plain(s):
    """HTML fragment -> one line of text."""
    s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def url(path):
    return SITE + path if path.startswith('/') else path


def organization():
    return {
        '@type': 'Organization', '@id': ORG_ID, 'name': 'Synq Studio', 'alternateName': 'SYNQ Studio', 'url': SITE + '/',
        'logo': {'@type': 'ImageObject', 'url': SITE + '/logo-mark.svg', 'width': 120, 'height': 120},
        'description': 'Synq Studio is a small studio making games and music apps: Kagezan, a mobile samurai parry action game, and Synq, a lossless music player.',
        'sameAs': [YOUTUBE],
        'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': EMAIL, 'availableLanguage': ['English', 'Vietnamese']},
    }


def website():
    return {'@type': 'WebSite', '@id': WEBSITE_ID, 'name': 'Synq Studio', 'url': SITE + '/', 'inLanguage': ['en', 'vi'], 'publisher': {'@id': ORG_ID}}


def breadcrumb(items):
    """items: [(name, path)] without Home."""
    trail = [('Home', '/')] + list(items)
    return {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': url(p)} for i, (n, p) in enumerate(trail)]}


def auto_breadcrumb(path, title=None):
    if path in CRUMBS:
        chain, p = [], path
        while p in CRUMBS:
            chain.append((CRUMBS[p][0], p)); p = CRUMBS[p][1]
        return breadcrumb(list(reversed(chain)))
    for prefix, parent in (('/synq/guides/', '/synq/guides'), ('/kagezan/news/', '/kagezan/news')):
        if path.startswith(prefix) and title:
            return breadcrumb(auto_chain(parent) + [(title, path)])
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
    if upload_date: d['uploadDate'] = upload_date
    return d


def software_app(path, name, desc, category, store_urls=(), image=None):
    d = {'@type': ['SoftwareApplication', 'MobileApplication'], '@id': url(path) + '#app', 'name': name, 'description': desc, 'url': url(path),
         'applicationCategory': category, 'operatingSystem': 'iOS, Android', 'publisher': {'@id': ORG_ID}, 'inLanguage': ['en', 'vi']}
    if image: d['image'] = url(image)
    if store_urls: d['sameAs'] = list(store_urls)
    return d


def kagezan_game(app_store='', play='', trailer_date=TRAILER_UPLOAD_DATE):
    """The /kagezan VideoGame + MobileApplication. Store URLs join sameAs automatically once common.APP_STORE / PLAY are filled."""
    same = [u for u in (app_store, play) if u]
    d = {
        '@type': ['VideoGame', 'MobileApplication'], '@id': SITE + '/kagezan#game',
        'name': 'Kagezan', 'alternateName': 'Kagezan: Samurai Parry', 'url': SITE + '/kagezan',
        'description': 'Kagezan: Samurai Parry is a free-to-play mobile samurai action game built around the parry. Read the enemy, deflect at the right instant, break their posture and finish them across 15 chapters, with a boss fight in every chapter. Coming soon on iOS and Android.',
        'genre': ['Action', 'Samurai', 'Parry and deflect combat', 'Boss fights'],
        'keywords': 'samurai game, parry game, boss fight game, mobile action game, iOS, Android',
        'gamePlatform': ['iOS', 'Android'], 'operatingSystem': 'iOS, Android', 'applicationCategory': 'GameApplication',
        'playMode': 'SinglePlayer', 'inLanguage': ['en', 'vi'],
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'url': SITE + '/kagezan'},
        'publisher': {'@id': ORG_ID}, 'creator': {'@id': ORG_ID},
        'image': [url(OG_DEFAULT), url(KZ_ICON)], 'screenshot': [url(x) for x in KZ_SHOTS],
        'trailer': video_object(TRAILER_ID, 'Kagezan: Samurai Parry official trailer',
                                'Official trailer for Kagezan: Samurai Parry, a mobile samurai parry action game with a boss fight in every chapter.',
                                ['/img/kagezan-trailer.jpg'], trailer_date),
    }
    if same: d['sameAs'] = same
    return d


def faq_nodes(page_html):
    """FAQPage from the page's own visible accordion (details.fq-item), English side. None if there is no accordion."""
    items = []
    for m in re.finditer(r'<details class="fq-item"[^>]*>(.*?)</details>', page_html, re.S):
        blk = m.group(1)
        q = re.search(r'<span class="fq-q">.*?<span data-lang-block="en">(.*?)</span></span>', blk, re.S)
        a = re.search(r'<div class="fq-a-in">(.*)</div></div>\s*$', blk, re.S)
        if not (q and a): continue
        en = re.search(r'<(p|div) data-lang-block="en">(.*)$', a.group(1), re.S)
        if not en: continue
        ans = plain(re.sub(r'</(p|div)>\s*$', '', en.group(2)))
        if ans: items.append({'@type': 'Question', 'name': plain(q.group(1)), 'acceptedAnswer': {'@type': 'Answer', 'text': ans}})
    return {'@type': 'FAQPage', 'mainEntity': items} if items else None


def script(nodes):
    """One JSON-LD script tag: Organization + WebSite + the page's nodes, as a single @graph."""
    graph = [organization(), website()] + [n for n in nodes if n]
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


def blog_posting(path, headline, description, published, modified, image, video=None):
    d = {'@type': 'BlogPosting', '@id': url(path) + '#post', 'mainEntityOfPage': {'@type': 'WebPage', '@id': url(path), 'url': url(path)},
         'headline': headline, 'description': description, 'image': [url(image)],
         'datePublished': published, 'dateModified': modified,
         'author': {'@type': 'Organization', '@id': ORG_ID, 'name': 'Synq Studio', 'url': SITE + '/'},
         'publisher': {'@type': 'Organization', '@id': ORG_ID, 'name': 'Synq Studio', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/logo-mark.svg'}}, 'inLanguage': ['en', 'vi'], 'about': {'@id': SITE + '/kagezan#game'}}
    if video: d['video'] = video
    return d
