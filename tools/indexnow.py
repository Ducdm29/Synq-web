#!/usr/bin/env python3
"""IndexNow ping (Bing, Yandex, Seznam, Naver... share one endpoint). Run it BY HAND after a deploy is live; never from a build.

    python3 tools/indexnow.py --changed HEAD~1        # pages whose public/ file changed since that commit (both languages)
    python3 tools/indexnow.py /kagezan /en/kagezan    # these paths
    python3 tools/indexnow.py --all                   # every URL in public/sitemap.xml
    add --dry-run to print the request without sending it

The key file is public/<KEY>.txt (its content is the key); Vercel serves it at https://www.synqstudio.cloud/<KEY>.txt.
Only URLs that are in the sitemap are sent (no gated news, no 404, no admin), at most 10,000 per call.
"""
import json, os, re, subprocess, sys, urllib.request, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import seo, seo_build

ROOT, PUB, SITE = seo.ROOT, seo_build.PUB, seo.SITE
ENDPOINT = 'https://api.indexnow.org/indexnow'


def key():
    ks = [f[:-4] for f in os.listdir(PUB) if re.fullmatch(r'[0-9a-f]{32}\.txt', f)]
    if len(ks) != 1: sys.exit('expected exactly one IndexNow key file public/<32 hex>.txt, found %d' % len(ks))
    k = ks[0]
    if open(os.path.join(PUB, k + '.txt'), encoding='utf-8').read().strip() != k: sys.exit('key file content does not match its name')
    return k


def sitemap_urls():
    ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
    return [u.find('s:loc', ns).text for u in ET.parse(os.path.join(PUB, 'sitemap.xml')).getroot().findall('s:url', ns)]


def changed_since(ref):
    out = subprocess.run(['git', '-C', ROOT, 'diff', '--name-only', ref, '--', 'public'], capture_output=True, text=True, check=True).stdout.split()
    out += subprocess.run(['git', '-C', ROOT, 'ls-files', '--others', '--exclude-standard', '--', 'public'], capture_output=True, text=True, check=True).stdout.split()
    return [SITE + seo_build.url_of(os.path.relpath(os.path.join(ROOT, f), PUB)) for f in out if f.endswith('.html')]


def main(argv):
    dry = '--dry-run' in argv
    args = [a for a in argv if a != '--dry-run']
    known = sitemap_urls()
    if not args: sys.exit(__doc__)
    if args[0] == '--all': urls = known
    elif args[0] == '--changed': urls = changed_since(args[1] if len(args) > 1 else 'HEAD~1')
    else: urls = [a if a.startswith('http') else SITE + a for a in args]
    urls = [u for u in dict.fromkeys(urls) if u in known]
    if not urls: print('nothing to send (no changed page that is in the sitemap)'); return
    k = key()
    body = {'host': SITE.split('://', 1)[1], 'key': k, 'keyLocation': '%s/%s.txt' % (SITE, k), 'urlList': urls[:10000]}
    print('%d URL(s):' % len(body['urlList'])); print('\n'.join('  ' + u for u in body['urlList']))
    if dry: print('dry run, not sent'); return
    req = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json; charset=utf-8'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=30) as r: print('IndexNow:', r.status, '(200/202 = accepted)')
    except urllib.error.HTTPError as e:
        print('IndexNow error:', e.code, e.read()[:300].decode('utf-8', 'replace'), '(403 = key file not live yet: deploy first)'); sys.exit(1)


if __name__ == '__main__':
    main(sys.argv[1:])
