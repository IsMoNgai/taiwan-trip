#!/usr/bin/env python3
"""Make every map file of the trip site from trip.json.

  pip install overturemaps shapely
  python3 maps.py trip.json OUTDIR [base] [routes] [overview] [walks]     (no step named = all four)

Writes in OUTDIR:
  base-map.json   background of the day maps (area outlines and names)
  mr.js           `const MR=[...]` for the page, one entry per day map; prints km and minutes per leg
  overview.js     land outline, route and stops for the header drawing (viewBox 0 8 560 672)
  walks.json      small walking maps, one entry per key; prints metres and minutes
Look at every route on the finished page: routers do take detours and miss lanes.
"""
import json, math, os, re, sys, time, urllib.request

T = json.load(open(sys.argv[1], encoding='utf8'))
OUT = sys.argv[2]
STEPS = sys.argv[3:] or ['base', 'routes', 'overview', 'walks']
os.makedirs(OUT, exist_ok=True)
save = lambda f, s: (open(os.path.join(OUT, f), 'w', encoding='utf8').write(s), print('wrote', f, len(s) // 1024, 'KB'))
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':'))


def get(url):
    for wait in (2, 5, 15, 0):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'trip-site-maps/1.0'})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as e:
            if not wait: raise SystemExit(f'{url}\n{e}')
            time.sleep(wait)


def simp(p, tol):
    "Douglas-Peucker, in degrees; a loop for long routes"
    keep, todo = {0, len(p) - 1}, [(0, len(p) - 1)]
    while todo:
        i, j = todo.pop()
        a, b = p[i], p[j]; dx, dy = b[0] - a[0], b[1] - a[1]; n = math.hypot(dx, dy); m = k = 0
        for q in range(i + 1, j):
            c = p[q]
            d = abs(dy * (c[0] - a[0]) - dx * (c[1] - a[1])) / n if n else math.hypot(c[0] - a[0], c[1] - a[1])
            if d > m: m, k = d, q
        if m > tol: keep.add(k); todo += [(i, k), (k, j)]
    return [p[i] for i in sorted(keep)]


def release(memo=[]):
    "newest Overture release, read from the public bucket"
    if not memo:
        x = urllib.request.urlopen('https://overturemaps-us-west-2.s3.amazonaws.com/?list-type=2&prefix=release/&delimiter=/', timeout=60).read().decode()
        memo.append(max(re.findall(r'release/(\d{4}-\d\d-\d\d\.\d+)/', x))); print('Overture', memo[0])
    return memo[0]


def overture(kind, bbox):
    "features of an Overture type in a box, as (properties, shapely geometry)"
    from overturemaps import core
    from shapely import from_wkb
    r = core.record_batch_reader(kind, bbox=tuple(bbox), release=release(), stac=False)
    for batch in r or []:
        for row in batch.to_pylist():
            yield row, from_wkb(row.pop('geometry'))


def name_of(row):
    n = row.get('names') or {}
    common = n.get('common') or {}
    common = dict(common) if not isinstance(common, dict) else common
    for l in T.get('languages', []):
        if common.get(l): return common[l]
    return n.get('primary') or ''


def base():
    "outlines: subtype T['area'] (region, county, locality); big labels: T['group']"
    from shapely import set_precision, coverage_simplify, box
    area, group, rows, big = T.get('area', 'county'), T.get('group', 'region'), [], []
    for r, g in overture('division_area', T['bbox']):
        if r.get('country') != T['country'] or r.get('class') != 'land': continue
        if r['subtype'] == area: rows.append((name_of(r), g))
        if r['subtype'] == group and group != area: big.append((name_of(r), g.representative_point()))
    if not rows: raise SystemExit(f'no areas of subtype {area}; try region or locality')
    view = box(*T['bbox'])
    shapes = [set_precision(g.intersection(view), .0001) for _, g in rows]
    polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon']
    from shapely import MultiPolygon
    shapes = coverage_simplify([MultiPolygon(polys(s)) for s in shapes], .0012)
    o = []
    for (n, _), s in zip(rows, shapes):
        ps = sorted(polys(s), key=lambda q: -q.area)
        ps = [q for i, q in enumerate(ps) if i == 0 or q.area > 2e-6]
        if not ps or ps[0].is_empty: continue
        c = ps[0].representative_point()
        o.append(dict(n=n, p=[round(c.x, 3), round(c.y, 3)], r=[[round(v, 4) for xy in q.exterior.coords for v in xy] for q in ps]))
    o += [dict(c=n, p=[round(c.x, 3), round(c.y, 3)]) for n, c in big]   # shown when zoomed out
    save('base-map.json', js(o)); print(len(rows), 'areas,', len(big), 'group labels')


def routes():
    "driving: public OSRM demo server, one request a second"
    o = []
    for m in T['maps']:
        P = m['points']
        u = 'https://router.project-osrm.org/route/v1/driving/' + ';'.join(f"{p['lon']},{p['lat']}" for p in P) + '?overview=full&geometries=geojson'
        r = get(u)['routes'][0]
        l = simp([(y, x) for x, y in r['geometry']['coordinates']], .0003)
        o.append(dict(l=[[round(a, 4), round(b, 4)] for a, b in l], p=[[[p['lat'], p['lon']], p['name']] for p in P if p.get('name')]))
        print(m.get('title', ''), round(r['distance'] / 1000), 'km', round(r['duration'] / 60), 'min |',
              ', '.join(f"{b.get('name') or 'via'} {round(g['distance'] / 1000)} km {round(g['duration'] / 60)} min" for b, g in zip(P[1:], r['legs'])))
        time.sleep(1)
    save('mr.js', 'const MR=' + js(o) + ';\n')


def overview():
    "header drawing; reads base-map.json and mr.js from OUTDIR"
    from shapely import unary_union, Polygon
    B = json.load(open(os.path.join(OUT, 'base-map.json'), encoding='utf8'))
    M = json.loads(open(os.path.join(OUT, 'mr.js'), encoding='utf8').read()[len('const MR='):].rstrip(';\n'))
    use = T.get('overview_maps') or range(len(M))
    line = [q for i in use for q in M[i]['l']]
    k = math.cos(math.radians(sum(q[0] for q in line) / len(line)))
    ys, xs = [q[0] for q in line], [q[1] * k for q in line]
    s = min(400 / (max(xs) - min(xs) + 1e-9), 560 / (max(ys) - min(ys) + 1e-9))
    cx, cy = (max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2
    f = lambda lat, lon: (round(280 + (lon * k - cx) * s), round(344 - (lat - cy) * s))
    land = unary_union([Polygon([f(r[i + 1], r[i]) for i in range(0, len(r), 2)]).buffer(1) for b in B if 'r' in b for r in b['r'] if len(r) > 7]).simplify(1.2)
    from shapely import box
    land = land.intersection(box(-40, -40, 600, 720))
    d = ''.join('M' + 'L'.join('%d %d' % c for c in q.exterior.coords[:-1]) + 'Z' for q in getattr(land, 'geoms', [land]) if q.geom_type == 'Polygon' and q.area > 12)
    route = [f(*q) for q in simp([tuple(q) for q in line], 6 / s)]
    stops = [[*f(p['lat'], p['lon']), p['name'], p.get('date', '')] for p in T['overview']]
    save('overview.js', f'land path d: {d}\n\nconst route={js(route)};\n\nstops (x, y, name, date; add label x, label y, side -1 or 1): {js(stops)}\n')


def walks():
    "walking: FOSSGIS foot router; streets and water: Overture; one or two minutes per walk"
    r5 = lambda v: round(v * 1e5)

    def enc(p):
        o, px, py = [], 0, 0
        for x, y in p: X, Y = r5(x), r5(y); o += [X - px, Y - py]; px, py = X, Y
        return o
    from shapely import box
    parts = lambda g, t: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == t and not q.is_empty]
    out = {}
    for key, P in T.get('walks', {}).items():
        u = 'https://routing.openstreetmap.de/routed-foot/route/v1/foot/' + ';'.join(f"{p['lon']},{p['lat']}" for p in P) + '?overview=full&geometries=geojson'
        R = get(u); r = R['routes'][0]; l = [tuple(q) for q in r['geometry']['coordinates']]
        k = 111 * math.cos(math.radians(l[0][1]))
        xs, ys = [q[0] for q in l], [q[1] for q in l]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
        h = max((max(xs) - min(xs)) * k / 2 + .18, (max(ys) - min(ys)) * 111 / 2 + .18, .3)
        b = (cx - h * 1.5 / k, cy - h * 1.3 / 111, cx + h * 1.5 / k, cy + h * 1.3 / 111); view = box(*b)
        road, foot, names, water, stream = [], [], {}, [], []
        for row, g in overture('segment', b):
            c = row.get('class')
            if row.get('subtype') != 'road' or c == 'unknown': continue
            n = name_of(row); small = c in ('footway', 'steps', 'path', 'pedestrian', 'cycleway', 'track')
            for q in parts(g.intersection(view), 'LineString'):
                q = simp(list(q.coords), 3e-5); (foot if small else road).append(enc(q))
                if n and len(n) < 20:
                    names.setdefault(n, []).append((sum(math.hypot((a[0] - z[0]) * k, (a[1] - z[1]) * 111) for a, z in zip(q, q[1:])), q[len(q) // 2]))
        for row, g in overture('water', b):
            g = g.intersection(view)
            water += [enc(simp(list(q.exterior.coords), 3e-5)) for q in parts(g, 'Polygon')]
            stream += [enc(simp(list(q.coords), 3e-5)) for q in parts(g, 'LineString')]
        N = []
        for n, e in sorted(names.items(), key=lambda e: -sum(x[0] for x in e[1])):
            c = max(e)[1]
            if all(abs(c[0] - x[1] / 1e5) * k > h * .45 or abs(c[1] - x[2] / 1e5) * 111 > h * .14 for x in N): N.append([n, r5(c[0]), r5(c[1])])
            if len(N) >= 9: break
        near = lambda p: min(l, key=lambda q: ((q[0] - p['lon']) * k) ** 2 + ((q[1] - p['lat']) * 111) ** 2)
        pts = [[near(p)[1], near(p)[0], p.get('name', '')] for p in P]
        out[key] = dict(b=[round(v, 5) for v in b], w=[q for q in water if len(q) > 6], s=stream, r=road, f=foot, n=N, l=enc(simp(l, 1e-5)), p=pts, m=r['distance'])
        off = [round(w['distance']) for w in R['waypoints']]
        print(key, round(r['distance']), 'm,', max(1, round(r['distance'] / 75)), 'min, points moved', off, 'm', '<- CHECK' if max(off) > 60 else '', '| streets', len(road), len(foot)); time.sleep(1)
    save('walks.json', js(out))


for s in STEPS: print('==', s); globals()[s]()
