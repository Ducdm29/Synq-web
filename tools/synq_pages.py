"""Store-linked Synq pages (privacy, terms, delete-account, support) and the SynqTag / Music Check privacy pages.
Text: content/synq/*.html and support.json (copied word for word from the old pages, language blocks baked in).
Layout: the shared legal / FAQ templates in tools/templates.py."""
import os, re, sys, json, html, urllib.parse as up
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path.insert(0, HERE)
from templates import legal_page, faq_page
EMAIL = 'support.synq@gmail.com'
C = os.path.join(ROOT, 'content', 'synq')


def _legal(slug, brand, steps=False, cta=None):
    s = open(os.path.join(C, slug + '.html'), encoding='utf-8').read()
    meta = json.loads(re.match(r'<!--meta (.*?)-->', s, re.S).group(1))
    return legal_page(slug, html.unescape(meta['title']), meta['desc'], s, brand=brand, steps=steps, cta=cta)


def privacy(): return _legal('privacy', 'synq')
def terms(): return _legal('terms', 'synq')
def synqtag_privacy(): return _legal('synqtag-privacy', 'synqtag')
def music_check_privacy(): return _legal('music-check-privacy', 'music-check')


def delete_account():
    q = lambda x: up.quote(x, safe='')
    cta = ('mailto:%s?subject=%s&body=%s' % (EMAIL, q('Delete my Synq account / Xoá tài khoản Synq'),
           q('Email của tài khoản Synq cần xoá:\n\nEmail of the Synq account to delete:\n')), 'Gửi yêu cầu xoá', 'Send deletion request')
    return _legal('delete-account', 'synq', steps=True, cta=cta)


def support():
    d = json.load(open(os.path.join(C, 'support.json'), encoding='utf-8'))
    f = d['faqs']; st = d['started']
    item = lambda qid, i: (qid, f[i]['q']['vi'], f[i]['q']['en'], f[i]['a']['vi'], f[i]['a']['en'])
    started = ('started', st['title']['vi'], st['title']['en'], st['body']['vi'], st['body']['en'])
    groups = [
        ('start', 'Bắt đầu', 'Getting started', [started, item('import', 2)]),
        ('playing', 'Nghe nhạc', 'Playing music', [item('formats', 0), item('offline', 1), item('eq', 3), item('stutter', 6)]),
        ('account', 'Tài khoản và gói', 'Account and subscription', [item('sync', 4), item('subscription', 5), item('delete-account', 7)]),
    ]
    eyebrow = '<span data-lang-block="vi">%s</span><span data-lang-block="en">%s</span> · <a href="/synq">Synq</a>' % (d['eyebrow']['vi'], d['eyebrow']['en'])
    return faq_page('support', html.unescape(d['title']), d['desc'], 'synq', eyebrow, (d['h1']['vi'], d['h1']['en']), (d['sub']['vi'], d['sub']['en']), groups,
                    dict(email=EMAIL, label=(d['contact']['label']['vi'], d['contact']['label']['en']), heading=(d['contact']['heading']['vi'], d['contact']['heading']['en']),
                         hint=(d['contact']['desc']['vi'], d['contact']['desc']['en'])),
                    [('/privacy', 'Quyền riêng tư', 'Privacy'), ('/terms', 'Điều khoản', 'Terms'), ('/delete-account', 'Xoá tài khoản', 'Delete account')],
                    ('/synq', '← Về Synq', '← Back to Synq'), 'Synq%20support')


def build(pub):
    for slug, fn in (('privacy', privacy), ('terms', terms), ('delete-account', delete_account), ('support', support),
                     ('synqtag-privacy', synqtag_privacy), ('music-check-privacy', music_check_privacy)):
        open(os.path.join(pub, slug + '.html'), 'w', encoding='utf-8').write(fn())
