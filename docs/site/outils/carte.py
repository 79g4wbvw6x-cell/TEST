import json, math, sys
d = json.load(open(sys.argv[1]))
K = math.cos(math.radians(46.5))
def P(lon, lat): return (lon * K, -lat)
feats = []
for f in d['features']:
    g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    rings = [[P(*pt) for pt in poly[0]] for poly in polys]
    feats.append((f['properties']['code'], f['properties']['nom'], rings))
def inside(x, y, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
xs = [p[0] for _, _, rs in feats for r in rs for p in r]; ys = [p[1] for _, _, rs in feats for r in rs for p in r]
x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
step = float(sys.argv[2]) if len(sys.argv) > 2 else .2
dots = []; per = {}
j = 0; y = y0 + step / 2
while y < y1:
    off = step / 2 if j % 2 else 0; x = x0 + off + step / 4
    while x < x1:
        for di, (code, nom, rs) in enumerate(feats):
            if any(inside(x, y, r) for r in rs):
                dots.extend([round((x - x0) / step * 4), j, di]); per.setdefault(di, []).append((x, y)); break
        x += step
    y += step * .866; j += 1
deps = []
for di, (code, nom, rs) in enumerate(feats):
    pts = per.get(di)
    if pts: cx = sum(p[0] for p in pts) / len(pts); cy = sum(p[1] for p in pts) / len(pts)
    else:
        r = max(rs, key=len); cx = sum(p[0] for p in r) / len(r); cy = sum(p[1] for p in r) / len(r)
    lon, lat = cx / K, -cy
    deps.append([code, nom, round(lat, 3), round(lon, 3), len(pts or [])])
out = {'step': step, 'K': round(K,5), 'x0': round(x0,4), 'y0': round(y0,4), 'dots': dots, 'deps': [[a,b,c,dd] for a,b,c,dd,_ in deps]}
print(len(dots), 'dots', [d for d in deps if d[4] < 2], file=sys.stderr)
json.dump(out, open('geo.json', 'w'), separators=(',', ':'))
