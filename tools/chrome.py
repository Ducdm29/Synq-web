"""Shared header/footer for synqstudio.cloud. Single source: edit here, then run
   python3 tools/sync_chrome.py   (rewrites the marked regions in every page)."""

def t(vi, en):
    return f'<span data-lang-block="vi">{vi}</span><span data-lang-block="en">{en}</span>'

# page file (relative to public/, the Vietnamese file for split pages) -> highlighted nav key. Used by sync_chrome.py and i18n.py.
ACTIVE = {'help.html': 'support', 'support.html': 'support', 'privacy.html': 'support', 'terms.html': 'support', 'delete-account.html': 'support',
          'synqtag-privacy.html': 'products', 'music-check-privacy.html': 'products', 'synqtag.html': 'products',
          'music-check.html': 'products', 'betterscan.html': 'products', 'betterscan-privacy.html': 'support',
          'betterscan-terms.html': 'support', 'betterscan-support.html': 'support',
          'betterstorage.html': 'products', 'betterstorage-privacy.html': 'support', 'betterstorage-terms.html': 'support', 'betterstorage-support.html': 'support',
          'khactinh.html': 'products', 'khactinh-privacy.html': 'support', 'khactinh-support.html': 'support', 'khactinh-delete-account.html': 'support'}


def active_for(rel):
    return ACTIVE.get(rel, 'synq' if rel.startswith('synq/') or rel in ('changelog.html', 'get.html') else '')


NAV = [  # href, vi, en, key
    ("/#products", "Sản phẩm", "Products", "products"),
    ("/help", "Hỗ trợ", "Support", "support"),
]

LANG_SCRIPT = ("<script>var l=null;try{l=localStorage.getItem('synq-lang')}catch(e){}if(!l){var n=(navigator.languages&&navigator.languages[0])||navigator.language||'en';"
               "l=/^vi/i.test(n)?'vi':'en'}document.documentElement.lang=l;</script>\n")
TOGGLE = '''<div class="lang-toggle" role="group" aria-label="Language">
        <button type="button" class="lang-btn" data-lang="en" aria-label="EN English" lang="en">EN</button>
        <button type="button" class="lang-btn" data-lang="vi" aria-label="VI Tiếng Việt" lang="vi">VI</button>
      </div>'''


def lang_switch(lang, vi_path, en_path):
    """Split pages (tools/i18n.py): the VI/EN pill becomes two plain links to the same page in each language. Same look as the
    old toggle (chrome.css styles .lang-btn by html[lang]); the current language carries aria-current."""
    def a(code, href, label):
        cur = ' aria-current="true"' if code == lang else ''
        return f'<a class="lang-btn" data-lang="{code}" href="{href}" hreflang="{code}" lang="{code}" aria-label="{label}"{cur}>{code.upper()}</a>'
    group = 'Ngôn ngữ' if lang == 'vi' else 'Language'
    return (f'<div class="lang-toggle" role="group" aria-label="{group}">\n        {a("en", en_path, "EN English")}\n'
            f'        {a("vi", vi_path, "VI Tiếng Việt")}\n      </div>')


def header(theme="dark", active="", lang=None, vi_path=None, en_path=None):
    """lang=None: the bilingual header (JS toggle) of the store-linked pages, unchanged.
    lang='vi'/'en': a split page; the switch links to vi_path / en_path (run the page through i18n.localize)."""
    cur = ' aria-current="page"'
    links = "".join(
        f'<a href="{h}"{cur if k == active else ""}>{t(vi, en)}</a>'
        for h, vi, en, k in NAV)
    script, toggle = ('', lang_switch(lang, vi_path, en_path)) if lang else (LANG_SCRIPT, TOGGLE)
    navlabel = 'Chính' if lang == 'vi' else 'Main'
    return f'''<!--sq:header-->
{script}<a class="sq-skip" href="#main-content">{t("Bỏ qua điều hướng", "Skip to content")}</a>
<header class="sq-header" data-theme="{theme}">
  <div class="sq-bar">
    <a class="sq-brand" href="/"><b>SYNQ</b> <span>Studio</span></a>
    <nav class="sq-nav" id="sq-nav" aria-label="{navlabel}">{links}</nav>
    <div class="sq-tools">
      {toggle}
      <button type="button" class="sq-menu" aria-expanded="false" aria-controls="sq-nav" aria-label="Menu"><i></i><i></i></button>
    </div>
  </div>
</header>
<!--/sq:header-->'''

def footer(theme="dark"):
    def col(title, items):
        li = "".join(f'<li><a href="{h}">{t(vi, en)}</a></li>' for h, vi, en in items)
        return f'<div class="sq-col"><h2>{t(*title)}</h2><ul>{li}</ul></div>'
    return f'''<!--sq:footer-->
<footer class="sq-footer" data-theme="{theme}">
  <div class="sq-foot">
    <div class="sq-col sq-about">
      <a class="sq-brand" href="/"><b>SYNQ</b> <span>Studio</span></a>
      <p>{t("Studio nhỏ làm game và ứng dụng.", "A small studio making games and apps.")}</p>
      <a class="sq-mail" href="mailto:support.synq@gmail.com">support.synq@gmail.com</a>
    </div>
    {col(("Sản phẩm","Products"), [("/kagezan","Kagezan","Kagezan"),("/kagezan/news","Tin Kagezan","Kagezan news"),("/synq","Synq","Synq"),("/synqtag","SynqTag","SynqTag"),("/music-check","Music Check","Music Check"),("/betterscan","Better Scan","Better Scan")])}
    {col(("Synq","Synq"), [("/synq/guides","Bài viết &amp; hướng dẫn","Articles &amp; guides"),("/changelog","Có gì mới","What’s new"),("/get","Tải Synq","Get Synq")])}
    {col(("Hỗ trợ","Support"), [("/help","Trung tâm hỗ trợ","Help center"),("/support","Hỗ trợ Synq","Synq support"),("/kagezan-support","Hỗ trợ Kagezan","Kagezan support"),("/betterscan-support","Hỗ trợ Better Scan","Better Scan support"),("/privacy","Quyền riêng tư","Privacy"),("/terms","Điều khoản","Terms"),("/delete-account","Xoá tài khoản","Delete account")])}
  </div>
  <p class="sq-legal">© 2026 SYNQ Studio</p>
</footer>
<!--/sq:footer-->'''
