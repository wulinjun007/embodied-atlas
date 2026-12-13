#!/usr/bin/env python3
"""Merge research JSONs into site/data/entities.json and print a compact digest."""
import glob
import json
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "research")
OUT = os.path.join(ROOT, "data", "entities.json")
FILES = ["north_america.json", "china.json", "europe_asia.json", "frontier_open_source.json"]
LAYERS = {"body": "本体", "brain": "大脑", "data": "数据", "sim": "仿真", "part": "部件",
          "deploy": "场景", "govern": "治理"}


def norm(e):
    e = dict(e)
    e.setdefault("products_models", [])
    e.setdefault("deployments", [])
    e.setdefault("money", [])
    e.setdefault("numbers", [])
    e.setdefault("video", [])
    e.setdefault("sources", [])
    e.setdefault("openness", {})
    e["layer_label"] = LAYERS.get(e.get("layer"), e.get("layer") or "其他")
    e["src_count"] = len(e["sources"])
    grades = Counter(s.get("grade") for s in e["sources"])
    e["grade_a"] = grades.get("A", 0)
    # pick one headline number for the card
    head = None
    for n in e["numbers"]:
        if n.get("value"):
            head = n
            break
    e["headline_number"] = head
    return e


def main():
    ents, stats, trends, bottlenecks, failures, unverified = [], [], [], [], [], []
    for f in FILES:
        p = os.path.join(SRC, f)
        if not os.path.exists(p):
            print("missing (skipped):", f)
            continue
        d = json.load(open(p, encoding="utf-8"))
        for e in d.get("entities", []):
            ents.append(norm(e))
        cc = d.get("cross_cutting", {})
        for s in cc.get("stats", []):
            s["_scope"] = d.get("scope")
            stats.append(s)
        trends += cc.get("trends", [])
        bottlenecks += cc.get("bottlenecks", [])
        failures += cc.get("failures", [])
        unverified += [dict(u, _scope=d.get("scope")) for u in d.get("unverified", [])]
    # dedupe by id
    seen, uniq = set(), []
    for e in ents:
        key = e.get("id") or e.get("name_en")
        if key in seen:
            continue
        seen.add(key)
        uniq.append(e)
    out = {
        "as_of": "2026-12-13",
        "entities": uniq,
        "stats": stats,
        "trends": trends,
        "bottlenecks": bottlenecks,
        "failures": failures,
        "unverified": unverified,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("entities:", len(uniq), "| sources:", sum(e["src_count"] for e in uniq),
          "| grade A:", sum(e["grade_a"] for e in uniq))
    print("by region:", dict(Counter(e.get("region") for e in uniq)))
    print("by layer:", dict(Counter(e["layer_label"] for e in uniq)))
    print("\n-- headline numbers --")
    for e in uniq:
        n = e.get("headline_number")
        if n:
            print("%-14s %-10s %s %s (%s)" % (e["id"][:14], e["layer_label"],
                  n.get("value"), n.get("unit") or "", n.get("date") or ""))
    print("\n-- dated 2026 events (candidates for timeline) --")
    ev = []
    for e in uniq:
        for k in ("products_models", "deployments", "money"):
            for it in e.get(k, []):
                d = it.get("date") or ""
                if d.startswith("2026"):
                    txt = it.get("fact_zh") or it.get("item_zh") or it.get("name") or ""
                    ev.append((d, e["name_zh"], k, txt[:90]))
    for d, n, k, t in sorted(ev)[:40]:
        print(d, "|", n, "|", k, "|", t)


if __name__ == "__main__":
    main()
