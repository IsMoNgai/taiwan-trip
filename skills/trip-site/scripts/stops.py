#!/usr/bin/env python3
"""Free-licence stop photos and the tap-to-open blocks under each stop.

  pip install pillow
  python3 stops.py trip.json OUTDIR search "太宰府天満宮"   list photos on Wikimedia Commons, save small copies to look at
  python3 stops.py trip.json OUTDIR get                   download trip.json "photos" -> s-KEY.jpg, photo-credits.json
  python3 stops.py trip.json OUTDIR blocks                trip.json "blocks" + walks.json -> blocks.html (paste into the page)
Look at every photo before you use it: titles are often wrong. Keep the credit line with the photo.
"""
import html, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

T = json.load(open(sys.argv[1], encoding='utf8')); OUT = sys.argv[2]; MODE = sys.argv[3]
os.makedirs(OUT, exist_ok=True)
E = html.escape
OK = re.compile(r'^(CC BY(-SA)? \d|CC0|Public domain)', re.I)


def fetch(url):
    for i in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'trip-site-photos/1.0'}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            wait = e.headers.get('Retry-After') or ''
            wait = min(60, int(wait) if wait.isdigit() else 10 * (i + 1))
            print('429 from Wikimedia, waiting', wait, 's', flush=True); time.sleep(wait)
    raise SystemExit('Wikimedia keeps answering 429; wait a few minutes')


def picture(x):
    "the small copy, or the original where the thumbnail server is blocked"
    try: return fetch(x['thumb'])
    except urllib.error.URLError: return fetch(x['full'])


def info(**q):
    q = dict(action='query', format='json', prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=q.pop('w'), **q)
    for wait in (5, 15, 30, 60, 0):
        r = json.loads(fetch('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q)))
        if 'error' not in r: break
        print('Wikimedia:', r['error'].get('info', '')[:90], flush=True); time.sleep(wait)
    else: raise SystemExit('Wikimedia is busy; try again later')
    pages = r.get('query', {}).get('pages', {})
    for p in sorted(pages.values(), key=lambda p: p.get('index', 0)):
        if 'imageinfo' not in p: raise SystemExit('not on Commons: ' + p['title'])
        i = p['imageinfo'][0]; m = {k: re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', str(v['value'])))).strip() for k, v in i['extmetadata'].items()}
        yield dict(title=p['title'], thumb=i['thumburl'], full=i['url'], page=i['descriptionurl'], author=m.get('Artist', '')[:60] or 'unknown',
                   licence=m.get('LicenseShortName', ''), url=m.get('LicenseUrl', '').replace('http:', 'https:'))


if MODE == 'search':
    for n, x in enumerate(info(w=480, generator='search', gsrsearch=sys.argv[4] + ' filetype:bitmap', gsrnamespace=6, gsrlimit=12)):
        if not OK.match(x['licence']): continue
        data = picture(x)
        open(os.path.join(OUT, f'look-{n}.jpg'), 'wb').write(data); time.sleep(1)
        print(f"look-{n}.jpg | {x['title']} | {x['author']} | {x['licence']}")

if MODE == 'get':
    from PIL import Image, ImageOps
    credits = {}
    for key, p in T['photos'].items():
        x = next(info(w=1280, titles=p['file']))
        if not OK.match(x['licence']): raise SystemExit(f"{key}: licence {x['licence']} is not free to reuse")
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(picture(x)))).convert('RGB')
        if im.height > im.width * .8: h = int(im.width * .75); t = int((im.height - h) * .4); im = im.crop((0, t, im.width, t + h))
        im.thumbnail((800, 800)); im.save(os.path.join(OUT, f's-{key}.jpg'), quality=74, progressive=True)
        credits[key] = dict(alt=p['alt'], w=im.width, h=im.height, **{k: x[k] for k in ('title', 'page', 'author', 'licence', 'url')})
        print(key, im.size, x['author'], x['licence']); time.sleep(1)
    json.dump(credits, open(os.path.join(OUT, 'photo-credits.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)

if MODE == 'blocks':
    load = lambda f: json.load(open(os.path.join(OUT, f), encoding='utf8')) if os.path.exists(os.path.join(OUT, f)) else {}
    C, W, o = load('photo-credits.json'), load('walks.json'), []
    for b in T['blocks']:
        fig, w = '', b.get('walk')
        for k in b.get('photos', []):
            c = C[k]; lic = f'<a href="{E(c["url"])}">{E(c["licence"])}</a>' if c['url'] else E(c['licence'])
            fig += f'<figure><img src="s-{k}.jpg" width="{c["w"]}" height="{c["h"]}" loading="lazy" alt="{E(c["alt"])}"><figcaption>{E(c["alt"])}。相片：<a href="{E(c["page"])}">{E(c["author"])}</a>，{lic}，已裁切縮小</figcaption></figure>'
        s = '<details class="sp"><summary>' + (E(b['title']) + '：' if b.get('title') else '') + '、'.join(['相片'] * bool(fig) + ['步行地圖'] * bool(w))
        if w:
            m, p = W[w]['m'], W[w]['p']
            s += f'<span>單程 {f"{m / 1000:.1f} km" if m >= 1000 else f"{round(m, -1):.0f} m"}，步行約 {max(1, round(m / 75))} 分鐘</span>'
        s += '</summary>' + fig
        if w:
            q = f'https://www.google.com/maps/dir/?api=1&origin={p[0][0]},{p[0][1]}&destination={p[-1][0]},{p[-1][1]}'
            if len(p) > 2: q += '&waypoints=' + '%7C'.join(f'{a},{z}' for a, z, _ in p[1:-1])
            s += f'<div class="map wm" data-w="{w}" role="application" aria-label="{E(b["stop"])}步行地圖，可以拖動"></div><p class="go"><a href="{E(q)}&amp;travelmode=walking">在 Google 地圖開啟步行路線</a></p>'
        o.append(f'<!-- under the stop: {E(b["stop"])} -->\n<!--sp-->{s}<p class="wn">{E(b.get("note", ""))}</p></details><!--/sp-->\n')
    open(os.path.join(OUT, 'blocks.html'), 'w', encoding='utf8').write('\n'.join(o)); print(len(o), 'blocks')
