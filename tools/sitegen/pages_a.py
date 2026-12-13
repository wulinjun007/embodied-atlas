#!/usr/bin/env python3
"""Page builders: index, atlas."""
import json
import os
import re
from collections import Counter

from common import (DATA, SITE, branch_svg, esc, flow_svg, foot, head, load,
                    map_svg, stack_svg, tier_svg)

COUNTRIES = {
    "美国": "United States of America", "中国": "China", "德国": "Germany",
    "日本": "Japan", "韩国": "South Korea", "挪威": "Norway",
    "英国": "United Kingdom", "瑞士": "Switzerland", "以色列": "Israel",
    "加拿大": "Canada", "法国": "France", "意大利": "Italy",
    "荷兰": "Netherlands", "西班牙": "Spain", "瑞典": "Sweden",
}


def find_fact(entities, eid, needle, pool=("products_models", "deployments", "money", "numbers")):
    e = next((x for x in entities if x.get("id") == eid), None)
    if not e:
        return None
    for k in pool:
        for it in e.get(k, []):
            blob = json.dumps(it, ensure_ascii=False)
            if needle in blob:
                txt = it.get("fact_zh") or it.get("item_zh") or it.get("label_zh") or ""
                return {"text": txt, "source": it.get("source"), "date": it.get("date", "")}
    return None


def timeline(entities):
    picks = [
        ("2026-01-06", "mentee-robotics", "Mobileye 在 CES 2026 宣布签署最终协议收购 Mentee",
         "Mobileye 收购 Mentee：人形团队被并入一家自动驾驶公司，交易金额未披露。"),
        ("2026-01-14", "skild-ai", "Series C：14 亿美元", "Skild AI 完成 14 亿美元 C 轮，估值超 140 亿美元。"),
        ("2026-01-27", "figure-ai", "单一神经网络从像素直控全身", "Figure 发布 Helix 02：一个网络控制全身，替代 109,504 行手写 C++。"),
        ("2026-05-13", "humanoid-ltd", "有约束力的分阶段部署与供货协议", "Humanoid 与舍弗勒签约束性协议：2032 年前部署四位数轮式人形。"),
        ("2026-06-10", "neura-robotics", "Series C，总额最高 14 亿美元", "NEURA 拿到最高 14 亿美元 C 轮，但官方只说「正在为量产做准备」。"),
        ("2026-08-19", "unitree", "科创板上市，证券代码688836", "宇树以 688836 上市，发行价 150.80 元/股，2025 年营收 16.99 亿元。"),
        ("2026-08-28", "ubtech", "全尺寸具身智能人形机器人收入5.90亿元", "优必选上半年人形收入 5.90 亿元、同比 +1445%，同期净亏 3.39 亿元。"),
        ("2026-09-17", "figure-ai", "零样本泛化", "Helix 2.5 在 30 个陌生家庭把零样本成功率从 9% 提到 56%。"),
        ("2026-09-30", "figure-ai", "F.02", "Figure 把 F.02 整队退役：维护旧机队已不划算，拆解会拖慢 F.04。"),
        ("2026-11-05", "agility-robotics", "Nasdaq 上市", "Agility 以 AGLT 在纳斯达克上市，另握超 3 亿美元 Digit 5 多年期订单。"),
        ("2026-11-10", "nvidia-isaac-groot", "开源权重", "GR00T N1.7 开放权重并允许商用，Hugging Face 下载 2.5 万次。"),
        ("2026-12-03", "asylon-robotics", "SBIR", "美国空军用 Digit 做飞机检查：18 个月 SBIR，人形接入 DroneIQ 调度。"),
    ]
    out = []
    for date, eid, needle, line in picks:
        f = find_fact(entities, eid, needle)
        out.append({"date": date, "text": line, "source": (f or {}).get("source")})
    return out


def index(entities, trial, wb):
    n = len(entities)
    src = sum(len(e.get("sources", [])) for e in entities)
    ga = sum(e.get("grade_a", 0) for e in entities)
    layers = Counter(e.get("layer") for e in entities)
    base = layers.get("data", 0) + layers.get("sim", 0) + layers.get("govern", 0) + layers.get("part", 0)
    counts = {"body": layers.get("body", 0), "brain": layers.get("brain", 0),
              "deploy": layers.get("deploy", 0), "base": base}
    cc = Counter()
    for e in entities:
        c = e.get("country") or ""
        cc[c] += 1
    map_counts = {}
    for c, k in cc.items():
        key = COUNTRIES.get(c)
        if key:
            map_counts[key] = map_counts.get(key, 0) + k

    tl = timeline(entities)
    tl_html = "".join(
        '<div class="tl-item"><div class="tl-date">%s</div><div><h4>%s</h4>'
        '<p class="src">%s</p></div></div>' % (
            esc(t["date"]), esc(t["text"]),
            ('<a href="%s" target="_blank" rel="noopener">来源 ↗</a>' % esc(t["source"])) if t.get("source") else "来源待补")
        for t in tl)

    dates = 0
    for e in entities:
        for k in ("products_models", "deployments", "money"):
            dates += sum(1 for it in e.get(k, []) if str(it.get("date", "")).startswith("2026"))

    html = head("具身智能图谱 · 2026", "全球具身智能的公司、模型、数据、标准与工作台，逐条附一手来源。", "index.html",
            extra_css='<link rel="stylesheet" href="assets/css/media.css">\n')
    html += """
<header class="hero"><div class="wrap"><div class="hero-grid">
  <div class="rv">
    <div class="kicker">全球具身智能 · 2026 年 12 月</div>
    <h1>机器人不缺演示，<br>缺的是可复现的班次。</h1>
    <p class="lede">这份图谱只记录能被一手来源核实的事：谁在出货、谁在训练、谁的标准开始生效，以及哪些说法至今没有证据。共 %d 个实体、%d 条来源，其中 %d 条为 A 级（官网、公告、论文、监管文件）。</p>
    <div class="hero-meta">
      <span>数据截至 <b>2026-12-13</b></span>
      <span>2026 年带日期事件 <b>%d</b> 条</span>
      <span>未核实项 <b>单列</b></span>
    </div>
  </div>
  <div class="rv">
    <div class="figures">
      <div class="figure-row"><span class="k">实体（公司 / 实验室 / 开源 / 标准）</span><span class="v">%d</span></div>
      <div class="figure-row"><span class="k">一手来源</span><span class="v">%d</span></div>
      <div class="figure-row"><span class="k">A 级证据</span><span class="v">%d<small>条</small></span></div>
      <div class="figure-row"><span class="k">有确切日期的 2026 事件</span><span class="v">%d</span></div>
    </div>
  </div>
</div></div></header>

<section class="section"><div class="wrap">
  <div class="sec-head rv">
    <div><div class="kicker">结构</div><h2>四层，不是一个赛道</h2></div>
    <p>把「具身智能」当一个整体看，会漏掉瓶颈本身。拆成四层之后，谁在赚钱、谁在烧钱、谁在定规则，位置立刻不同。数字是本图谱收录的实体数，不是市场规模。</p>
  </div>
  <div class="two-col">
    <div class="rv">%s</div>
    <div class="rv">
      <div class="note"><b>本体层最拥挤。</b>%d 个实体在做整机或部件，但公开可查的付费部署仍集中在汽车厂、仓储和巡检三类场景。</div>
      <div class="note"><b>大脑层最集中。</b>%d 个实体掌握模型，其中真正开放权重的只有 GR00T N1.7、π 系列与 LeRobot 生态的一小部分。</div>
      <div class="note"><b>治理层刚开始有牙齿。</b>ISO 10218 第三版已发布，EU 机械法规 2027-01-20 适用；中国的人形标准体系还在部委文件阶段。</div>
    </div>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv">
    <div><div class="kicker">分布</div><h2>三极，各有一条短板</h2></div>
    <p>按总部所在国聚合（不是部署地）。点的大小是该国收录实体数。中国在整机数量上最多，美国在模型与算力上最集中，欧洲把力气放在工业集成与标准。</p>
  </div>
  <div class="rv">%s</div>
  <div class="stats mt-3 rv">
    <div class="stat"><div class="k">北美</div><div class="v">%d</div><div class="s">模型、算力、资本；短板是制造节拍</div></div>
    <div class="stat"><div class="k">中国</div><div class="v">%d</div><div class="s">整机与出货；短板是模型与高端部件</div></div>
    <div class="stat"><div class="k">欧洲 / 日韩 / 其他</div><div class="v">%d</div><div class="s">工业集成、标准、零部件</div></div>
    <div class="stat"><div class="k">开源 / 标准 / 数据</div><div class="v">%d</div><div class="s">跨国，不属于任何单一市场</div></div>
  </div>
</div></section>

<section class="section dark"><div class="wrap">
  <div class="sec-head rv">
    <div><div class="kicker">2026 时间线</div><h2>十二件事，能看出方向</h2></div>
    <p>只选有确切日期、且能改变判断的事件。融资额不等于交付，退役也不等于失败——放在一起看才有意义。</p>
  </div>
  <div class="timeline rv">%s</div>
</div></section>

<!--GALLERY-->

<!--VIDEOS-->

<section class="section"><div class="wrap">
  <div class="sec-head rv">
    <div><div class="kicker">三个判断</div><h2>能被证据推翻的说法，才值得写</h2></div>
    <p>下面三句都可以被新证据推翻。每句后面跟了最短的验证路径。</p>
  </div>
  <div class="grid grid-3 rv">
    <div class="card"><div class="k">判断 01</div><h3>竞争重心已从「能不能动」转到「节拍与良率」</h3>
      <p>Figure 把 F.03 节拍做到 1 台/小时、末端一次通过率 &gt;80%%；Agility 上市时握 3 亿美元订单；优必选人形收入同比 +1445%% 但净亏 3.39 亿。收入与亏损同时放大，说明量产在发生，单位经济还没跑通。</p>
      <div class="meta"><span>验证：看下一季报的人形收入与毛利率</span></div></div>
    <div class="card"><div class="k">判断 02</div><h3>开放在「权重」这一层是真的，在「数据与评测」这层不是</h3>
      <p>GR00T N1.7 开放权重且允许商用，HF 下载 24,955 次；但最大规模的数据集仍由单家掌握（AgiBot World 100 万条），基准以仿真为主，真机结果不可比。PhAIL 在 2026-12 才试图统一真机评测口径。</p>
      <div class="meta"><span>验证：看有多少团队能复现同一真机任务</span></div></div>
    <div class="card"><div class="k">判断 03</div><h3>三地的瓶颈是同一个：可靠性证据</h3>
      <p>北美有模型缺产线，中国有产线缺高端模型，欧洲有集成缺规模。三方都不缺 demo，缺的是连续运行时长、故障率、责任划分。谁先给出可审计的运行数据，谁先拿到下一轮订单。</p>
      <div class="meta"><span>验证：看客户是否公布连续运行与故障数据</span></div></div>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">入口</div><h2>四个部分，按你的问题选</h2></div>
    <p>图谱看全貌，工作台看工具，证据看方法，判断看怎么用。</p></div>
  <div class="grid grid-4 rv">
    <a class="card" href="atlas.html"><div class="k">58 个实体</div><h3>图谱</h3><p>按区域、层级、开放度筛选；点开看产品、部署、资金、反面证据与来源原文。</p><div class="meta"><span>→ 进入图谱</span></div></a>
    <a class="card" href="workbench.html"><div class="k">20 个工作台</div><h3>工作台评测</h3><p>同一份 12 条样本，按业务适配 40%%、本地远端 30%%、追踪恢复 20%%、维护 10%% 打分。</p><div class="meta"><span>→ 看排名与试跑</span></div></a>
    <a class="card" href="evidence.html"><div class="k">165 条来源</div><h3>证据与方法</h3><p>来源分级、检索词、未核实清单、纠错方式。每条事实都能回到原文。</p><div class="meta"><span>→ 查证据</span></div></a>
    <a class="card" href="judge.html"><div class="k">4 档 × 7 问 × 20 模型</div><h3>判断</h3><p>不同薪资层级怎么用 AI；七个第一性问题；二十个思维模型对本站的核对结果。</p><div class="meta"><span>→ 看判断</span></div></a>
  </div>
</div></section>
""" % (n, src, ga, dates, n, src, ga, dates, stack_svg(counts, n), counts["body"], counts["brain"],
       map_svg(map_counts), sum(1 for e in entities if e.get("region") == "北美"),
       sum(1 for e in entities if e.get("region") == "中国"),
       sum(1 for e in entities if e.get("region") in ("欧洲", "日韩", "其他")),
       sum(1 for e in entities if e.get("region") == "全球"), tl_html)
    gallery = """
<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">现场</div><h2>四张照片，四种距离</h2></div>
  <p>不是渲染图。Atlas 在现代汽车的展厅里给参观者演示；G1 在嘈杂的展馆地毯上；Optimus 被围栏和亚克力罩住；Spot 在米兰的展台上。照片来自 Wikimedia Commons，作者与许可写在图注里。</p></div>
  <div class="gallery rv">
    <figure class="lead"><img src="assets/img/atlas.jpg" alt="波士顿动力 Atlas 人形机器人在现代汽车工作室展出，背景是巨幅机器人影像" loading="lazy">
      <figcaption><b>Atlas</b> · 现代汽车工作室（高阳），正在演示控球<em class="lic">摄影 Damian B Oh · CC BY-SA 4.0 · Wikimedia Commons</em></figcaption></figure>
    <figure class="small-img"><img src="assets/img/unitree-g1.jpg" alt="宇树 G1 人形机器人在无人机展的展馆地毯上" loading="lazy">
      <figcaption><b>Unitree G1</b> · 2024 无人机展<em class="lic">摄影 Sayanesy · CC0 · Wikimedia Commons</em></figcaption></figure>
    <figure class="small-img"><img src="assets/img/optimus.jpg" alt="特斯拉 Optimus 机器人站在展厅的展台上，两侧是特斯拉汽车" loading="lazy">
      <figcaption><b>Tesla Optimus</b> · 特斯拉展厅，2025-11-18<em class="lic">摄影 Sikander · CC BY-SA 4.0 · Wikimedia Commons</em></figcaption></figure>
  </div>
  <div class="gallery rv mt-2" style="grid-template-columns:1fr 1.35fr">
    <figure class="small-img" style="grid-row:span 1"><img src="assets/img/spot.jpg" alt="波士顿动力 Spot 四足机器人" loading="lazy">
      <figcaption><b>Spot</b> · 户外测试<em class="lic">摄影 Jonte · CC BY-SA 4.0 · Wikimedia Commons</em></figcaption></figure>
    <div class="card">
      <div class="kicker">为什么放实照</div><h3 class="mt-1">演示视频会挑最好的十秒，照片不会</h3>
      <p class="mt-2">展厅、围栏、噪点、围观的人——这些才是机器人现在的处境。图谱里的每个数字，都应该能对上这样一台具体的机器。</p>
      <div class="stats mt-3" style="grid-template-columns:repeat(3,1fr)">
        <div class="stat" style="padding:12px"><div class="k">Atlas</div><div class="v" style="font-size:20px">展厅演示</div></div>
        <div class="stat" style="padding:12px"><div class="k">G1</div><div class="v" style="font-size:20px">展馆地毯</div></div>
        <div class="stat" style="padding:12px"><div class="k">Optimus</div><div class="v" style="font-size:20px">围栏与罩</div></div>
      </div>
      <div class="src mt-3">照片仅作现场记录，不代表厂商背书；许可与作者见图注。</div>
    </div>
  </div>
</div></section>
"""
    videos = """
<section class="section dark"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">影像</div><h2>四段官方视频，<br>看动作不看剪辑</h2></div>
  <p>全部嵌入厂商官方频道，点击后才加载。看三件事：机器人是否连续作业、失败后能否自己恢复、镜头外有没有人拿着遥控器。</p></div>
  <div class="videos rv">
    <figure class="vitem"><button class="video" data-video="NL65Awuv8gU" aria-label="播放：Atlas on a Roll"><img src="assets/img/yt-NL65Awuv8gU.jpg" alt="Atlas on a Roll 视频封面" loading="lazy"><span class="play"><span>▶</span></span></button><figcaption class="cap"><b>Atlas on a Roll</b>古典控制 + 全身强化学习<em>Boston Dynamics · 官方频道</em></figcaption></figure>
    <figure class="vitem"><button class="video" data-video="HOoRnv3lA0k" aria-label="播放：Scaling Helix – Laundry"><img src="assets/img/yt-HOoRnv3lA0k.jpg" alt="Scaling Helix – Laundry 视频封面" loading="lazy"><span class="play"><span>▶</span></span></button><figcaption class="cap"><b>Scaling Helix – Laundry</b>叠衣物的长程操作<em>Figure · 官方频道</em></figcaption></figure>
    <figure class="vitem"><button class="video" data-video="LTYMWadOW7c" aria-label="播放：NEO · The Home Robot"><img src="assets/img/yt-LTYMWadOW7c.jpg" alt="NEO · The Home Robot 视频封面" loading="lazy"><span class="play"><span>▶</span></span></button><figcaption class="cap"><b>NEO · The Home Robot</b>两万美元买断的家用叙事<em>1X · 官方频道</em></figcaption></figure>
    <figure class="vitem"><button class="video" data-video="Y3zb4o47yqA" aria-label="播放：H2-X Kung Fu Legend"><img src="assets/img/yt-Y3zb4o47yqA.jpg" alt="H2-X Kung Fu Legend 视频封面" loading="lazy"><span class="play"><span>▶</span></span></button><figcaption class="cap"><b>H2-X Kung Fu Legend</b>为传播而设计的动作演示<em>Unitree · 官方频道</em></figcaption></figure>
  </div>
  <p class="small mt-3">嵌入使用 youtube-nocookie.com；不点击不产生第三方请求。视频版权归各厂商，本站不作二次剪辑。</p>
</div></section>
"""
    html = html.replace("<!--GALLERY-->", gallery).replace("<!--VIDEOS-->", videos)
    html += foot()
    open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(html)
    return html


def atlas(entities):
    order = {"body": 0, "brain": 1, "part": 2, "data": 3, "sim": 4, "deploy": 5, "govern": 6}
    ents = sorted(entities, key=lambda e: (order.get(e.get("layer"), 9), -(e.get("src_count") or 0)))
    regions = ["全部", "北美", "中国", "欧洲", "日韩", "全球", "其他"]
    layers = [("全部", "all")] + [(v, k) for k, v in
              [("本体", "body"), ("大脑", "brain"), ("数据", "data"), ("仿真", "sim"),
               ("场景", "deploy"), ("部件", "part"), ("治理", "govern")]]
    chip_r = "".join('<button class="chip" data-filter-value="%s" aria-pressed="%s">%s</button>' % (
        esc(k), "true" if k == "全部" else "false", esc(v)) for k, v in
        [(x, x) for x in regions])
    chip_l = "".join('<button class="chip" data-filter-value="%s" aria-pressed="%s">%s</button>' % (
        esc(k), "true" if k == "all" else "false", esc(v)) for v, k in layers)

    cards = []
    for e in ents:
        grade = "a" if e.get("grade_a", 0) >= max(1, e["src_count"] // 2) else ("b" if e.get("src_count") else "c")
        num = e.get("headline_number") or {}
        numtxt = ("%s %s" % (num.get("value"), num.get("unit") or "")).strip() if num else ""
        cards.append(
            '<article class="entity" data-entity data-region="%s" data-layer="%s" data-open="%s" '
            'tabindex="0" role="button" aria-label="查看 %s 的详情">'
            '<div class="top"><div><h4>%s</h4><div class="en">%s</div></div><span class="tag">%s</span></div>'
            '<p class="one">%s</p>'
            '<div class="foot"><span class="dot %s"></span><span class="small">%d 条来源</span>%s</div>'
            '</article>' % (
                esc(e.get("region") or ""), esc(e.get("layer") or ""), esc(e.get("id")),
                esc(e.get("name_zh") or e.get("name_en")),
                esc(e.get("name_zh") or e.get("name_en")),
                esc(e.get("name_en") or ""), esc(e.get("layer_label") or ""),
                esc(e.get("one_line_zh") or ""), grade, e.get("src_count", 0),
                ('<span class="small mono">%s</span>' % esc(numtxt)) if numtxt else ""))

    payload = json.dumps({e["id"]: e for e in ents}, ensure_ascii=False, separators=(",", ":"))
    html = head("图谱 · 58 个实体", "按区域、层级、开放度筛选全球具身智能实体，附来源原文与反面证据。", "atlas.html")
    html += """
<header class="hero"><div class="wrap">
  <div class="kicker">图谱</div>
  <h1 style="max-width:16em">谁在造身体，谁在造大脑，谁在定规则</h1>
  <p class="lede">%d 个实体。每个卡片都可以点开：产品与日期、部署与客户、资金、开放程度、反面证据，以及来源原文摘录。</p>
  <div class="hero-meta"><span>当前显示 <b id="count-out">%d</b> 个</span><span>点开卡片看详情</span></div>
</div></header>
<section class="section" style="padding-top:8px"><div class="wrap">
  <div class="kicker">区域</div>
  <div class="filters" data-filter-group="region">%s</div>
  <div class="kicker">层级</div>
  <div class="filters" data-filter-group="layer">%s</div>
  <div class="entities">%s</div>
</div></section>
<div class="drawer" id="drawer" aria-hidden="true" role="dialog" aria-label="实体详情">
  <div class="drawer-inner"><button class="drawer-close" aria-label="关闭">×</button><div class="body"></div></div>
</div>
<script>window.ENTITIES=%s;</script>
<script src="assets/js/atlas.js"></script>
""" % (len(ents), len(ents), chip_r, chip_l, "".join(cards), payload)
    html += foot()
    open(os.path.join(SITE, "atlas.html"), "w", encoding="utf-8").write(html)
    return html
