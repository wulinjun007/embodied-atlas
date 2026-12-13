#!/usr/bin/env python3
"""TopoJSON (world-atlas) -> inline SVG world map, Mercator, no runtime deps.

Writes:
  site/assets/img/world.svg      standalone map (land + graticule, no markers)
  site/data/world_dots.json      projected centroids for country markers
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "world-110m.json")
OUT_SVG = os.path.join(ROOT, "assets", "img", "world.svg")
OUT_DOTS = os.path.join(ROOT, "data", "world_dots.json")
W, H = 1000, 460
LAT_TOP, LAT_BOT = 80.0, -58.0


def merc(lon, lat):
    lat = max(min(lat, 89.0), -89.0)
    x = math.radians(lon)
    y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2))
    return x, y


def make_proj():
    x0, y0 = merc(-180, LAT_TOP)
    x1, y1 = merc(180, LAT_BOT)
    sx = W / (x1 - x0)
    sy = H / (y0 - y1)
    s = min(sx, sy)

    xoff = (W - (x1 - x0) * s) / 2

    def proj(lon, lat):
        x, y = merc(lon, lat)
        return (xoff + (x - x0) * s, (y0 - y) * s)

    return proj


def decode_arcs(topo):
    tr = topo["transform"]
    sx, sy = tr["scale"]
    tx, ty = tr["translate"]
    arcs = []
    for arc in topo["arcs"]:
        pts = []
        x = y = 0
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    return arcs


def ring_points(arc_idx, arcs):
    pts = []
    for i in arc_idx:
        if i >= 0:
            seg = arcs[i]
        else:
            seg = list(reversed(arcs[~i]))
        if pts and seg:
            seg = seg[1:]
        pts.extend(seg)
    return pts


def path_of(geom, arcs, proj, min_area=0.6):
    polys = []
    if geom["type"] == "Polygon":
        polys = [geom["arcs"]]
    elif geom["type"] == "MultiPolygon":
        polys = geom["arcs"]
    out = []
    for poly in polys:
        rings = []
        for ring in poly:
            pts = ring_points(ring, arcs)
            if len(pts) < 4:
                continue
            proj_pts = [proj(lon, lat) for lon, lat in pts]
            # split rings that jump across the antimeridian, otherwise the
            # closing segment draws a horizontal line across the whole map
            chunks, cur = [], [proj_pts[0]]
            for prev, point in zip(proj_pts, proj_pts[1:]):
                if abs(point[0] - prev[0]) > W * 0.45:
                    chunks.append(cur)
                    cur = [point]
                else:
                    cur.append(point)
            chunks.append(cur)
            for chunk in chunks:
                if len(chunk) < 4:
                    continue
                xs = [p[0] for p in chunk]
                ys = [p[1] for p in chunk]
                if (max(xs) - min(xs)) * (max(ys) - min(ys)) < min_area:
                    continue
                rings.append("M" + "L".join("%.1f,%.1f" % p for p in chunk) + "Z")
        if rings:
            out.append("".join(rings))
    return "".join(out)


def centroid(geom, arcs, proj):
    best = None
    polys = [geom["arcs"]] if geom["type"] == "Polygon" else geom.get("arcs", [])
    for poly in polys:
        pts = ring_points(poly[0], arcs)
        if len(pts) < 4:
            continue
        pp = [proj(lon, lat) for lon, lat in pts]
        xs = [p[0] for p in pp]
        ys = [p[1] for p in pp]
        area = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if best is None or area > best[0]:
            best = (area, (sum(xs) / len(xs), sum(ys) / len(ys)))
    return best[1] if best else None


def main():
    topo = json.load(open(SRC, encoding="utf-8"))
    arcs = decode_arcs(topo)
    proj = make_proj()
    geoms = topo["objects"]["countries"]["geometries"]
    land, borders, dots = [], [], {}
    skip = {"Antarctica"}
    for g in geoms:
        name = (g.get("properties") or {}).get("name") or ""
        if name in skip:
            continue
        d = path_of(g, arcs, proj)
        if not d:
            continue
        land.append(d)
        c = centroid(g, arcs, proj)
        if c:
            dots[name] = [round(c[0], 1), round(c[1], 1)]
    # no graticule: at small sizes it reads as banding artefacts
    grat = []
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="世界地图底图">'
        '%s'
        '<g fill="#e7e1d5" stroke="#cfc7b8" stroke-width="0.45">%s</g>'
        "</svg>"
    ) % (W, H, W, H, "".join('<path d="%s"/>' % d for d in grat),
         "".join('<path d="%s"/>' % d for d in land))
    os.makedirs(os.path.dirname(OUT_SVG), exist_ok=True)
    open(OUT_SVG, "w", encoding="utf-8").write(svg)
    json.dump(dots, open(OUT_DOTS, "w", encoding="utf-8"), ensure_ascii=False)
    print("wrote", OUT_SVG, len(svg) // 1024, "KB; countries with dots:", len(dots))
    for k in ("United States of America", "China", "Germany", "Japan", "South Korea",
              "Norway", "United Kingdom", "Switzerland", "Israel", "Canada"):
        print(" ", k, dots.get(k))


if __name__ == "__main__":
    main()
