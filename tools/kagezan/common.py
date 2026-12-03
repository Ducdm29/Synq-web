# Shared shell for the Kagezan pages on synqstudio.cloud. Moved into the site repo (tools/kagezan/); this is now the source of truth.
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from chrome import header, footer
EMAIL = "support.synq@gmail.com"
UPDATED_VI = "13/11/2026"
UPDATED_EN = "13 November 2026"
# Store links: paste the approved URLs here to switch the badges on. Empty = that platform is "coming soon"
# (seo.store_status words every state: none, Play only, App Store only, both). Used by /kagezan, the news pages,
# the home page, JSON-LD sameAs and llms.txt. The store-linked legal/support pages do not read these.
APP_STORE = "https://apps.apple.com/app/kagezan-samurai-parry/id6834301595"
PLAY = "https://play.google.com/store/apps/details?id=com.dots111.shadowblade"

def updated(vi=None, en=None):  # a page may carry its own date (privacy 1.0.1); the others keep UPDATED_*
    vi, en = vi or UPDATED_VI, en or UPDATED_EN
    return f'''    <div class="last-updated" role="note">
      <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>
      <span data-lang-block="vi">Cập nhật: {vi}</span><span data-lang-block="en">Last updated: {en}</span>
    </div>
'''


def sec(n, h_vi, h_en, inner):
    return f'''      <section class="policy-section reveal">
        <h2><span class="num" aria-hidden="true">{n}</span><span data-lang-block="vi">{h_vi}</span><span data-lang-block="en">{h_en}</span></h2>
{inner}
      </section>
      <hr class="divider" />
'''


def both(tag, vi, en, attrs=""):
    return f'        <{tag}{attrs} data-lang-block="vi">{vi}</{tag}>\n        <{tag}{attrs} data-lang-block="en">{en}</{tag}>\n'


def ul(items_vi, items_en):
    # One span per item: the site's list items are flex rows (bullet + text), a bare <strong> became its own column.
    a = "".join(f"<li><span>{x}</span></li>" for x in items_vi)
    b = "".join(f"<li><span>{x}</span></li>" for x in items_en)
    return f'        <ul data-lang-block="vi">{a}</ul>\n        <ul data-lang-block="en">{b}</ul>\n'


def hero(eyebrow, h_vi, h_en, sub_vi, sub_en):
    return f'''    <section class="page-hero">
      <span class="eyebrow">{eyebrow}</span>
      <h1 data-lang-block="vi">{h_vi}</h1>
      <h1 data-lang-block="en">{h_en}</h1>
      <p class="subtitle" data-lang-block="vi">{sub_vi}</p>
      <p class="subtitle" data-lang-block="en">{sub_en}</p>
    </section>
'''


def contact(vi_h, en_h, subject):
    return f'''    <div class="contact-card reveal">
      <p class="contact-label"><span data-lang-block="vi">Cần giúp?</span><span data-lang-block="en">Need help?</span></p>
      <h2><span data-lang-block="vi">{vi_h}</span><span data-lang-block="en">{en_h}</span></h2>
      <a href="mailto:{EMAIL}?subject={subject}" class="btn-primary">{EMAIL}</a>
    </div>
'''


# Templates live in tools/templates.py (shared by the whole site).
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..'))
from templates import legal_page  # noqa: E402
