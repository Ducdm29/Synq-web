/* SYNQ Studio — shared chrome behaviour: mobile menu + language toggle fallback */
(function () {
  'use strict';
  function init() {
    var btn = document.querySelector('.sq-menu'), nav = document.getElementById('sq-nav');
    if (btn && nav) {
      var set = function (open) { btn.setAttribute('aria-expanded', open ? 'true' : 'false'); nav.classList.toggle('is-open', open); };
      btn.addEventListener('click', function () { set(btn.getAttribute('aria-expanded') !== 'true'); });
      nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
    }
    // Split pages (/... Vietnamese, /en/... English): the VI/EN pill is two plain links. Clicking one only remembers the choice,
    // so the bilingual support/legal pages open in that language too. No automatic redirect by browser language.
    document.querySelectorAll('.sq-header a.lang-btn').forEach(function (a) {
      a.addEventListener('click', function () { try { localStorage.setItem('synq-lang', a.getAttribute('data-lang')); } catch (e) {} });
    });
    hint();
    if (!window.SynqI18n) { // pages without i18n.js still get a working toggle
      document.querySelectorAll('.sq-header button.lang-btn').forEach(function (b) {
        b.addEventListener('click', function () {
          var l = b.getAttribute('data-lang');
          try { localStorage.setItem('synq-lang', l); } catch (e) {}
          document.documentElement.lang = l;
        });
      });
    }
  }
  /* A small, dismissible "English version" hint on a Vietnamese split page for visitors whose browser (or saved choice) is not Vietnamese. */
  function hint() {
    var en = document.querySelector('.sq-header a.lang-btn[data-lang="en"]');
    if (!en || document.documentElement.lang !== 'vi') return;
    var saved = null;
    try { saved = localStorage.getItem('synq-lang'); if (localStorage.getItem('synq-hint-off')) return; } catch (e) {}
    var nav = (navigator.languages && navigator.languages[0]) || navigator.language || 'vi';
    if (saved === 'vi' || (!saved && /^vi/i.test(nav))) return;
    var bar = document.createElement('div');
    bar.className = 'sq-langhint'; bar.setAttribute('lang', 'en'); bar.setAttribute('role', 'note');
    bar.innerHTML = '<a href="' + en.getAttribute('href') + '" hreflang="en">English version</a><button type="button" aria-label="Dismiss">&times;</button>';
    bar.querySelector('a').addEventListener('click', function () { try { localStorage.setItem('synq-lang', 'en'); } catch (e) {} });
    bar.querySelector('button').addEventListener('click', function () { try { localStorage.setItem('synq-hint-off', '1'); } catch (e) {} bar.remove(); });
    document.body.appendChild(bar);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
