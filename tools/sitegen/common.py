#!/usr/bin/env python3
"""Shared helpers and hand-built SVG diagrams for the atlas site."""
import html
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = ROOT
DATA = os.path.join(ROOT, "data")


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)


NAV = [
    ("index.html", "总览"),
    ("atlas.html", "图谱"),
    ("workbench.html", "工作台"),
    ("evidence.html", "证据"),
    ("judge.html", "判断"),
]


def head(title, desc, active, extra_css=""):
    links = "".join(
        '<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == active else "", t)
        for h, t in NAV)
    return """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#f5f2ec">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="具身智能图谱">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:image" content="assets/img/atlas.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="assets/css/site.css">
%s</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<nav class="nav"><div class="wrap">
  <a class="brand" href="index.html">具身智能图谱<span>EMBODIED&nbsp;ATLAS</span></a>
  <div class="nav-links">%s</div>
  <div class="nav-meta">2026-12-13</div>
</div></nav>
<main id="main">
""" % (esc(title), esc(desc), esc(title), esc(desc), extra_css, links)


def foot():
    return """</main>
<footer class="footer"><div class="wrap">
  <div class="cols">
    <div>
      <p><b>具身智能图谱</b> · 数据截至 2026-12-13。每条事实都附来源与原文摘录，未核实项单独列出，不猜、不补。</p>
      <p class="mt-2">本站是静态页面，无追踪脚本；图表为手绘 SVG，地图底图来自 world-atlas（Natural Earth）。</p>
    </div>
    <div>
      <h4>页面</h4>
      <ul>%s</ul>
    </div>
    <div>
      <h4>怎么读</h4>
      <ul>
        <li>数字后面的上标指向来源</li>
        <li>绿色点＝A 级一手来源</li>
        <li>琥珀点＝只有 B 级佐证</li>
        <li>红点＝存在相反证据</li>
      </ul>
    </div>
  </div>
</div></footer>
<script src="assets/js/site.js"></script>
</body></html>""" % "".join('<li><a href="%s">%s</a></li>' % (h, t) for h, t in NAV)


def _wrap(text, max_em):
    """Greedy wrap by visual width: CJK ~1em, latin ~0.55em."""
    out, cur, w = [], "", 0.0
    for ch in text:
        cw = 1.0 if ord(ch) > 0x2E80 else 0.55
        if w + cw > max_em and cur:
            out.append(cur)
            cur, w = "", 0.0
        cur += ch
        w += cw
    if cur:
        out.append(cur)
    return out


def flow_svg(labels, uid, w=880, h=176):
    """Five-stage flow: client -> model -> agents -> review -> artifact."""
    n = len(labels)
    gap = 14
    bw = (w - gap * (n - 1)) / n
    bh = 92
    top = 46
    parts = []
    heads = ["客户端", "推理", "智能体", "审查", "产物 / 恢复"]
    for i in range(n):
        x = i * (bw + gap)
        parts.append('<rect class="dg-box%s" x="%.1f" y="%d" width="%.1f" height="%d" rx="3"/>' % (
            " dg-box-accent" if i == 2 else "", x, top, bw - 2, bh))
        parts.append('<text class="dg-label" x="%.1f" y="32">%s</text>' % (x, esc(heads[i] if i < len(heads) else "")))
        lines = []
        for seg in str(labels[i]).split("\n"):
            lines.extend(_wrap(seg, (bw - 18) / 11.5))
        for j, ln in enumerate(lines[:4]):
            cls = "dg-node-title" if j == 0 else "dg-node-sub"
            parts.append('<text class="%s" x="%.1f" y="%d">%s</text>' % (
                cls, x + 9, top + 20 + j * 15, esc(ln)))
        if i < n - 1:
            ax = x + bw - 2
            ay = top + bh / 2
            parts.append('<path class="dg-line" d="M%.1f,%.1f h%d" marker-end="url(#ar-%s)"/>' % (ax, ay, gap - 4, uid))
    defs = ('<defs><marker id="ar-%s" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">'
            '<path d="M0,0 L8,4 L0,8 z" fill="#b9b1a1"/></marker></defs>' % uid)
    return ('<svg class="diagram" viewBox="0 0 %d %d" role="img" aria-label="机制流程图">%s%s</svg>'
            % (w, h, defs, "".join(parts)))


def stack_svg(counts, total, w=520, h=330):
    """Four-layer stack with entity counts."""
    layers = [("场景 / 部署", "deploy", "工厂、仓储、家庭、巡检"),
              ("大脑 / 模型", "brain", "VLA、世界模型、数据闭环"),
              ("本体 / 部件", "body", "整机、关节、灵巧手、芯片"),
              ("数据 / 仿真 / 治理", "base", "数据集、仿真器、标准与监管")]
    parts = []
    y = 8
    for i, (name, key, sub) in enumerate(layers):
        hgt = 72
        cnt = counts.get(key, 0)
        dark = key == "brain"
        parts.append('<g><rect x="0" y="%d" width="%d" height="%d" rx="4" fill="%s" stroke="%s"/>'
                     % (y, w, hgt, "#14120f" if dark else "#faf8f4", "#14120f" if dark else "#d8d2c6"))
        parts.append('<text x="18" y="%d" font-size="15" font-weight="600" fill="%s">%s</text>'
                     % (y + 30, "#f5f2ec" if dark else "#14120f", esc(name)))
        parts.append('<text x="18" y="%d" font-size="11" fill="%s">%s</text>'
                     % (y + 50, "#b8b0a2" if dark else "#787066", esc(sub)))
        parts.append('<text x="%d" y="%d" text-anchor="end" font-size="34" font-weight="600" fill="%s" font-variant-numeric="tabular-nums">%d</text>'
                     % (w - 18, y + 44, "#f5f2ec" if dark else "#14120f", cnt))
        parts.append("</g>")
        y += hgt + 10
    return '<svg class="diagram" viewBox="0 0 %d %d" role="img" aria-label="四层结构图">%s</svg>' % (w, h, "".join(parts))


def map_svg(counts_by_country, w=1000, h=460):
    """World map (from generated paths) with markers sized by entity count."""
    world = open(os.path.join(SITE, "assets/img/world.svg"), encoding="utf-8").read()
    inner = re.sub(r"^<svg[^>]*>", "", world).replace("</svg>", "")
    dots = load("world_dots.json")
    anchor = {"United States of America": ("美", 14, 4, "start"),
              "China": ("中", 14, 4, "start"),
              "Germany": ("德", 12, -8, "start"),
              "United Kingdom": ("英", -12, -10, "end"),
              "Switzerland": ("瑞士", 12, 18, "start"),
              "Japan": ("日", 14, -2, "start"),
              "South Korea": ("韩", 14, 16, "start"),
              "Norway": ("挪", 12, -8, "start"),
              "Israel": ("以", -12, 14, "end"),
              "Canada": ("加", -12, 4, "end")}
    pts = []
    for name, n in sorted(counts_by_country.items(), key=lambda kv: -kv[1]):
        p = dots.get(name)
        if not p:
            continue
        x, y = p
        r = 5 + min(13, math.sqrt(n) * 3.4)
        label, dx, dy, anc = anchor.get(name, (name[:2], 12, 4, "start"))
        pts.append('<g><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#bf4318" fill-opacity="0.16"/>'
                   '<circle cx="%.1f" cy="%.1f" r="3" fill="#bf4318"/>'
                   '<text x="%.1f" y="%.1f" text-anchor="%s" font-size="10.5" font-weight="600" fill="#14120f" stroke="#f5f2ec" stroke-width="3" paint-order="stroke">%s %d</text></g>'
                   % (x, y, r, x, y, x + dx, y + dy, anc, esc(label), n))
    return ('<svg class="diagram" viewBox="0 0 %d %d" role="img" aria-label="全球分布图">%s%s</svg>'
            % (w, h, inner, "".join(pts)))


def branch_svg(w=900, h=430):
    """Three paths: normal / model timeout / human rejection."""
    def lane(y, color, title, steps):
        out = ['<text x="0" y="%d" font-size="12.5" font-weight="600" fill="%s">%s</text>' % (y - 10, color, title)]
        x = 0
        for i, (label, kind) in enumerate(steps):
            bw, bh = 196, 54
            fill = {"ok": "#eef3ee", "bad": "#fbeee9", "wait": "#fbf3e3", "plain": "#faf8f4"}[kind]
            stroke = {"ok": "#9fbcaa", "bad": "#d3a08a", "wait": "#d8bd8a", "plain": "#cfc7b8"}[kind]
            out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s" stroke="%s"/>' % (x, y, bw, bh, fill, stroke))
            for j, ln in enumerate(label.split("\n")):
                out.append('<text x="%d" y="%d" font-size="11.5" fill="#38342e">%s</text>' % (x + 12, y + 22 + j * 15, esc(ln)))
            if i < len(steps) - 1:
                out.append('<path d="M%d,%d h%d" stroke="%s" stroke-width="1" marker-end="url(#ar-b)"/>' % (x + bw, y + bh / 2, 24, stroke))
            x += bw + 26
        return "".join(out)

    normal = lane(78, "#2c6448", "正常", [
        ("任务入队\n模型/智能体就绪", "plain"), ("解析 + 风险标注\n写入 out/<id>.json", "ok"),
        ("人工只看高风险\n其余自动通过", "plain"), ("产物 + 运行记录\n可回放", "ok")])
    timeout = lane(208, "#8a5a12", "模型超时", [
        ("调用超过 deadline\n无产物落盘", "plain"), ("标记 timeout\n不重试副作用步骤", "wait"),
        ("指数退避重试\n同一 id 幂等写入", "wait"), ("产物 1 份\nfiles_after_retry=1", "ok")])
    reject = lane(338, "#bf4318", "人工退回", [
        ("审查员判 high\n进入 pending_human", "plain"), ("人读理由\n退回重写", "bad"),
        ("原产物保留\n退回理由落盘", "wait"), ("重新入队\n不覆盖历史", "plain")])
    defs = ('<defs><marker id="ar-b" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">'
            '<path d="M0,0 L8,4 L0,8 z" fill="#b9b1a1"/></marker></defs>')
    return '<svg class="diagram" viewBox="0 0 %d %d" role="img" aria-label="正常、超时、人工退回三条路径">%s%s%s%s</svg>' % (
        w, h, defs, normal, timeout, reject)


def tier_svg(w=900, h=250):
    tiers = [("30–80 万", "效率放大器", "写、改、查、测"),
             ("100–300 万", "自动化实验台", "批量跑、对比、复现"),
             ("500 万–千万", "假设生成 + 红队", "定标准、开方向"),
             ("上亿", "路线沙盘", "押注与资源分配")]
    parts = []
    bw = (w - 3 * 12) / 4
    for i, (pay, role, act) in enumerate(tiers):
        x = i * (bw + 12)
        dark = i == 3
        parts.append('<rect x="%.1f" y="10" width="%.1f" height="150" rx="4" fill="%s" stroke="%s"/>'
                     % (x, bw, "#14120f" if dark else "#faf8f4", "#14120f" if dark else "#d8d2c6"))
        parts.append('<text x="%.1f" y="42" font-size="11" letter-spacing="1" fill="%s">TIER %d</text>'
                     % (x + 14, "#b8b0a2" if dark else "#787066", i + 1))
        parts.append('<text x="%.1f" y="78" font-size="24" font-weight="600" fill="%s">%s</text>'
                     % (x + 14, "#f5f2ec" if dark else "#14120f", esc(pay)))
        parts.append('<text x="%.1f" y="108" font-size="13" fill="%s">%s</text>'
                     % (x + 14, "#e8e3d9" if dark else "#38342e", esc(role)))
        parts.append('<text x="%.1f" y="132" font-size="11.5" fill="%s">%s</text>'
                     % (x + 14, "#9a9387" if dark else "#787066", esc(act)))
    return '<svg class="diagram" viewBox="0 0 %d %d" role="img" aria-label="四档年薪与 AI 角色">%s</svg>' % (w, h, "".join(parts))
