#!/usr/bin/env python3
"""Page builders: workbench, evidence, judge."""
import json
import os
from collections import Counter

from common import (DATA, SITE, branch_svg, esc, flow_svg, foot, head, load,
                    tier_svg)


def workbench(wb, trial):
    items = wb["items"]
    rows = []
    for it in items:
        s = it["scores"]
        rows.append(
            '<tr><td class="rank">%02d</td><td><a href="#%s"><b>%s</b></a><div class="src">%s</div></td>'
            '<td class="n"><b>%.2f</b></td><td class="n">%.1f</td><td class="n">%.1f</td><td class="n">%.1f</td><td class="n">%.1f</td>'
            '<td class="src">%s<div>%s</div></td><td class="src">%s</td></tr>' % (
                it["rank"], esc(it["id"]), esc(it["name"]), esc(it["repo"]), it["total"],
                s["fit"], s["localremote"], s["tracking"], s["maint"],
                esc(it["version"]), esc(it["released"]),
                ('<span class="tag ok">实测通过</span>' if it["status"].startswith("实测通过")
                 else '<span class="tag">%s</span>' % esc(it["status"].split("（")[0]))))

    blocks = []
    for it in items:
        s = it["scores"]
        ev = "".join('<li><a href="%s" target="_blank" rel="noopener">%s</a>「%s」</li>' % (
            esc(x["url"]), esc(x["kind"]), esc(x["quote"])) for x in it["evidence"])
        blocks.append("""
<article class="wb-row rv" id="%s">
  <div class="rk">%02d</div>
  <div>
    <h3>%s <span class="src">%s</span></h3>
    <div class="sub">%s · %s · %s star · %s</div>
    <p>%s</p>
    <div class="wb-flow">%s<div class="src" style="margin-top:-6px">机制示意：客户端 → 推理 → 智能体 → 审查 → 产物</div></div>
    <div class="wb-scores">
      <div>业务适配<b>%.1f</b><span class="bar"><i style="width:%.0f%%"></i></span></div>
      <div>本地/远端<b>%.1f</b><span class="bar"><i style="width:%.0f%%"></i></span></div>
      <div>追踪/恢复<b>%.1f</b><span class="bar"><i style="width:%.0f%%"></i></span></div>
      <div>维护/许可<b>%.1f</b><span class="bar"><i style="width:%.0f%%"></i></span></div>
    </div>
    <details class="mt-2"><summary class="small">机制证据与试跑指令</summary>
      <ul class="small">%s</ul>
      <pre>%s</pre>
      <p class="small">通过条件：%s</p>
      <p class="small">核验状态：%s</p>
    </details>
  </div>
  <aside class="wb-side">
    <div class="kv">客户端 <b>%s</b></div>
    <div class="kv">推理 <b>%s</b></div>
    <div class="kv">交接 <b>%s</b></div>
    <div class="kv">产物 <b>%s</b></div>
    <div class="kv">可借用 <b>%s</b></div>
  </aside>
</article>""" % (
            esc(it["id"]), it["rank"], esc(it["name"]), esc(it["repo"]), esc(it["version"]),
            esc(it["released"]), format(it["stars"], ","), esc(it["license"]), esc(it["role"]),
            flow_svg(it["flow"], "f-" + it["id"]),
            s["fit"], s["fit"] * 10, s["localremote"], s["localremote"] * 10,
            s["tracking"], s["tracking"] * 10, s["maint"], s["maint"] * 10,
            ev, esc(it["try_cmd"]), esc(it["try_pass"]), esc(it["verified"]),
            esc(it["client"]), esc(it["inference"]), esc(it["handoff"]),
            esc(it["storage"]), esc(it["borrow"])))

    runs = "".join(
        '<tr><td><b>%s</b></td><td>%s</td><td class="n">%s</td><td class="n">%s</td><td class="n">%s</td><td class="src">%s</td></tr>' % (
            esc(r["name"]), esc(r["model"]), r.get("json_ok", "—"), r.get("total_sec", "—"),
            r.get("risk_agreement", "—"), esc(r.get("note", ""))) for r in trial["runs"])
    drills = trial["drills"]
    alt = "".join('<li><b>%s</b>：%s</li>' % (esc(a["repo"]), esc(a["why"])) for a in wb["alternates"])

    html = head("工作台评测 · 20 个项目", "用同一份 12 条座舱语音样本，按四个维度给 20 个本地/远程多智能体工作台打分，并记录真实试跑。", "workbench.html")
    html += """
<header class="hero"><div class="wrap">
  <div class="kicker">工作台评测 · 2026-12-13 核验</div>
  <h1>把模型、智能体和<br>证据放在一张桌子上</h1>
  <p class="lede">目标不是找「最强的 agent」，而是找能让你看清任务如何分配、执行、审查、恢复的那一个。20 个项目用同一份样本、同一套权重排序；前 3 名的试跑结果如实记录，包括失败。</p>
  <div class="hero-meta"><span>检索日 <b>2026-12-13</b></span><span>候选 <b>52</b> 个仓库</span><span>入选 <b>20</b></span><span>实测 <b>3</b> 组</span></div>
</div></header>

<section class="section" style="padding-top:12px"><div class="wrap">
  <div class="grid grid-2 rv">
    <div class="callout"><h4>统一样题</h4>
      <p><b>输入</b>：%s</p>
      <p class="mt-1"><b>交付物</b>：%s</p>
      <p class="mt-1"><b>通过标准</b>：%s</p>
    </div>
    <div class="callout"><h4>权重（先定，再看分数）</h4>
      <p>业务适配 40%% · 本地与远端协同 30%% · 运行追踪与恢复 20%% · 维护与许可 10%%。Star 只在同分时作参考；归档仓库直接降档。</p>
      <p class="mt-1">分数是判断，不是测量。每项的机制证据都附原文摘录，你可按自己的场景重排权重。</p>
    </div>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">先分清三种模式</div><h2>手动切、按任务选、<br>多智能体协作</h2></div>
  <p>这三件事经常被混成一句「支持多模型多智能体」。它们的成本、可观测性和失败方式完全不同，选型时先确认你要哪一种。</p></div>
  <div class="table-wrap rv"><table class="t-modes">
    <thead><tr><th>模式</th><th>谁在做（本项目中的例子）</th><th>判断依据</th><th>主要风险</th></tr></thead>
    <tbody>
      <tr><td><b>手动切换</b></td><td>Cherry Studio、Open WebUI、Jan、Chatbox</td><td>同一个界面列出本地与远端模型，由人选择</td><td>人会偷懒：难例也用便宜模型；切换没有记录</td></tr>
      <tr><td><b>按任务自动选</b></td><td>AgentScope 的 ModelRouter、Mastra 的 model routing、Agno 的 Team 路由、Dify 的节点级模型</td><td>按角色、步骤或单次回复的难度路由</td><td>路由理由不可见时，出错无法归因；成本会悄悄上升</td></tr>
      <tr><td><b>多智能体协作</b></td><td>DeerFlow（coordinator → planner/researcher/coder）、Orca（机队）、OpenHands（多会话 + automation）、AgentScope TeamPipeline</td><td>任务被拆给不同角色的 agent，结果汇总或交回人</td><td>交接丢上下文；并行改同一份文件；责任边界模糊</td></tr>
    </tbody>
  </table></div>
  <p class="small mt-2">本站的试跑用的是第三种的最小版本：解析员 → 审查员。结果见下方「试跑记录」：工具式 handoff 被 7B 模型短路，改成显式两段才稳定。</p>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">排名总表</div><h2>20 个，按加权总分</h2></div>
  <p>版本与发布日期取自 GitHub release（核验日）。「实测通过」只有一项：OpenAI Agents SDK 用本机 Ollama 跑通了显式两段编排；其余为源码/文档可见。</p></div>
  <div class="table-wrap rv"><table>
    <thead><tr><th>#</th><th>项目</th><th class="n">总分</th><th class="n">适配</th><th class="n">本地/远端</th><th class="n">追踪/恢复</th><th class="n">维护</th><th>版本 / 发布</th><th>核验</th></tr></thead>
    <tbody>%s</tbody>
  </table></div>
  <p class="small mt-2">未入选但值得知道：<ul class="small">%s</ul></p>
  <figure class="rv mt-4" style="margin-left:0;margin-right:0">
    <img src="assets/img/oh-ui.jpg" alt="OpenHands Automations 界面：左侧是会话列表，右侧是自动化的运行与调度" style="width:100%%;border:1px solid var(--line)" loading="lazy">
    <figcaption class="src mt-1">真实界面：OpenHands 的 Automations 页。左侧会话按最近活动排序（1s / 6h / 18h），右侧是 Active 与 Inactive 的自动化，每个都标了触发方式（Weekdays at 09:00 / Runs on every push）和 Run now。来源：OpenHands README 官方截图（assets.openhands.dev），2026-12-13 抓取。界面为英文。</figcaption>
  </figure>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">逐项图解</div><h2>每个项目，<br>一条自己的链路</h2></div>
  <p>图是机制示意，不是界面截图：五段分别是客户端、推理位置、智能体交接、审查点、产物与恢复。下面的事实按「客户端在哪跑、推理在哪发生、智能体怎么交接、数据存在哪」四项核对。</p></div>
  %s
</div></section>

<section class="section dark"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">分支演示</div><h2>正常、超时、人工退回</h2></div>
  <p>三条路径来自真实试跑：正常路径写入产物；超时路径不写半成品，重试后仍只有一份；人工退回保留原件并落盘理由。</p></div>
  <div class="rv">%s</div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">试跑记录</div><h2>用同一份样本，跑了三组</h2></div>
  <p>环境：Apple Silicon / 24 GB / Ollama 0.34.2 / qwen2.5-coder:7b。远端调用因无凭证未验证；Docker 守护进程未启动，前 3 名的端到端因此未完成。</p></div>
  <div class="table-wrap rv"><table>
    <thead><tr><th>运行</th><th>模型</th><th class="n">JSON 通过</th><th class="n">总耗时(s)</th><th class="n">风险一致</th><th>备注</th></tr></thead>
    <tbody>%s</tbody>
  </table></div>
  <div class="grid grid-3 mt-3 rv">
    <div class="card"><div class="k">超时演练</div><h3>没有半成品</h3><p>给 c07 设 1.0 秒 deadline：超时前无产物；重试后目录里只有 1 份 <code>c07.json</code>。幂等写入比「重试就重跑」更重要。</p></div>
    <div class="card"><div class="k">人工退回</div><h3>原件保留</h3><p>c11「切换运动模式」被判 high，进入 <code>pending_human</code>；人工退回后原件仍在，退回理由单独落盘。</p></div>
    <div class="card"><div class="k">失败样本</div><h3>c12 没有 JSON</h3><p>「我要睡觉了」在 7B 模型上没有返回可解析 JSON。这不是噪声，是选型边界：小模型不能独立兜底。</p></div>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">移植建议</div><h2>只搬一项：幂等产物 + 可恢复中断</h2></div>
  <p>20 个项目里，最值得搬进你工作台的不是某个框架，而是一组约定：每个任务一个 id；产物按 id 写；中断点存状态；人工退回不覆盖历史。LangGraph 的 interrupt、Trigger.dev 的 waitpoint、Orca 的一任务一 worktree，都是这条约定的不同实现。</p></div>
  <div class="callout rv"><h4>落地成四行</h4>
    <p class="mono">out/&lt;task_id&gt;.json　　幂等写，重试不产生第二份<br>
    state/&lt;task_id&gt;.json　记录 step、model、started_at、deadline<br>
    pending/&lt;task_id&gt;.json　高风险等待人审，超时不影响产物<br>
    rejected/&lt;task_id&gt;.json　退回理由与原件指针，不删历史</p>
    <p class="mt-2">试跑里这三条都验证过：超时无半成品、重试仅一份、退回原件保留。</p>
  </div>
</div></section>
""" % (esc(wb["sample_task"]["input"]), esc(wb["sample_task"]["deliverable"]),
       esc(wb["sample_task"]["pass"]), "".join(rows), alt, "".join(blocks),
       branch_svg(), runs)
    html += foot()
    open(os.path.join(SITE, "workbench.html"), "w", encoding="utf-8").write(html)


def evidence(entities_doc, wb):
    ents = entities_doc["entities"]
    srcs = [s for e in ents for s in e.get("sources", [])]
    by_grade = Counter(s.get("grade") for s in srcs)
    by_type = Counter(s.get("type") for s in srcs)
    unv = entities_doc.get("unverified", [])
    fails = entities_doc.get("failures", [])
    type_zh = {"official": "官网/新闻稿", "filing": "交易所/监管文件", "paper": "论文",
               "customer": "客户方公告", "regulator": "监管", "standards": "标准",
               "media": "媒体"}
    grade_rows = "".join('<tr><td><b>%s</b></td><td class="n">%d</td><td>%s</td></tr>' % (
        esc(k), by_grade.get(k, 0), esc(v)) for k, v in [
        ("A", "官网、公告、论文、监管文件、标准原文——可直接支撑事实"),
        ("B", "可信媒体或二手转述——用于定位一手，或在一手缺失时使用并标注"),
        ("C", "聚合站、自媒体、awesome-list——只作线索，不作依据")])
    type_rows = "".join('<tr><td>%s</td><td class="n">%d</td></tr>' % (
        esc(type_zh.get(k, k)), v) for k, v in by_type.most_common())
    unv_rows = "".join('<li>%s<div class="src">已尝试：%s</div></li>' % (
        esc(u.get("claim_zh", "")), esc(u.get("tried", ""))) for u in unv[:60])
    fail_rows = "".join('<li><b>%s</b> %s <a href="%s" target="_blank" rel="noopener">来源</a></li>' % (
        esc(f.get("date", "")), esc(f.get("what_zh", "")), esc(f.get("source", ""))) for f in fails[:30])

    html = head("证据与方法", "来源分级、检索词、未核实清单与纠错方式；每条事实可回到原文。", "evidence.html")
    html += """
<header class="hero"><div class="wrap">
  <div class="kicker">证据与方法</div>
  <h1 style="max-width:15em">先问「怎么知道」，<br>再问「知道什么」</h1>
  <p class="lede">这份图谱不收「业内普遍认为」。每条事实都带来源、日期与原文摘录；查不到的进未核实清单，有相反证据的单独写。下面的数字可以逐条复核。</p>
  <div class="hero-meta"><span>来源 <b>%d</b> 条</span><span>A 级 <b>%d</b></span><span>实体 <b>%d</b></span><span>未核实 <b>%d</b></span></div>
</div></header>

<section class="section" style="padding-top:12px"><div class="wrap">
  <div class="two-col">
    <div class="rv">
      <h2>检索口径</h2>
      <p class="mt-2">检索日期 2026-12-13。范围：整机、模型、数据、仿真、部件、场景、治理七层；地区覆盖北美、中国、欧洲、日韩、以色列与其他。语言：中英日德韩。</p>
      <p class="mt-2"><b>主要查询词</b>（节选）：embodied AI、humanoid robot 2026、vision-language-action、robot foundation model、humanoid deployment 2026、具身智能、人形机器人 量产、具身大模型、人形机器人 融资、releases/latest、HF downloads。</p>
      <p class="mt-2"><b>纳入规则</b>：有 2026 年可核实动作（发版、部署、财报、标准生效）；或虽无 2026 动作，但构成理解所必需的基础设施（如 MuJoCo、Open X-Embodiment）。剔除：只有概念图、无可核实主体的项目。</p>
    </div>
    <div class="rv">
      <h2>来源分级</h2>
      <div class="table-wrap"><table><thead><tr><th>级别</th><th class="n">条数</th><th>含义</th></tr></thead><tbody>%s</tbody></table></div>
      <h2 class="mt-4">来源类型</h2>
      <div class="table-wrap"><table><thead><tr><th>类型</th><th class="n">条数</th></tr></thead><tbody>%s</tbody></table></div>
    </div>
  </div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">未核实</div><h2>%d 条，没查到就是没查到</h2></div>
  <p>这些说法在媒体或社区里流传，但在一手来源里没有找到足够证据。它们没有被写进实体卡片的结论，只在这里留档，方便后来者补。</p></div>
  <ul class="small rv">%s</ul>
</div></section>

<section class="section dark"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">反面证据</div><h2>失败、退役、跳票与争议</h2></div>
  <p>只收有来源的。它们和正面事实权重相同：一个行业如果只有好消息，说明采集方法有问题。</p></div>
  <ul class="small rv">%s</ul>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">可复现</div><h2>怎么复核，怎么纠错</h2></div>
  <p>本站的全部数据在 <code>data/entities.json</code> 与 <code>data/workbench.json</code>，页面由脚本生成。发现错误时，改数据文件而不是改 HTML。</p></div>
  <div class="grid grid-3 rv">
    <div class="card"><div class="k">复核一步</div><h3>点开来源</h3><p>实体详情里的每条来源都有 URL 与原文摘录。先看摘录是否真的出现在页面上，再看日期与口径。</p></div>
    <div class="card"><div class="k">复核二步</div><h3>看是否一手</h3><p>如果来源是媒体转述，顺着它找原始公告。找不到原始公告，就把这条降为 B 级。</p></div>
    <div class="card"><div class="k">复核三步</div><h3>看反面</h3><p>每条实体都有「反面证据」栏。没有反面证据的实体，置信度不应标 high。</p></div>
  </div>
  <div class="note mt-3">纠错方式：在 GitHub 提 issue，附上 URL、原文摘录与日期。若与现有来源冲突，两条都保留，标明冲突，不静默覆盖。</div>
</div></section>
""" % (len(srcs), by_grade.get("A", 0), len(ents), len(unv), grade_rows, type_rows, len(unv), unv_rows, fail_rows)
    html += foot()
    open(os.path.join(SITE, "evidence.html"), "w", encoding="utf-8").write(html)


def judge():
    tiers = [
        ("30–80 万", "效率放大器", "让 AI 写原型、读论文、生成基线与测试；人定框架、全量审核、跑埋点。",
         "把 AI 当最终方案直接交付，缺验证与边界校验。"),
        ("100–300 万", "自动化实验台", "自建小工作流：拉论文、复现代码、跑消融、记指标；人选方向、读失败案例。",
         "只优化指标，不定义新评测；实验很多，假设很少。"),
        ("500 万–千万", "假设生成器 + 红队", "设计新基准与新评估范式；让 AI 攻击自己的路线；争算力与团队。",
         "把「新基准」做成对自己有利的指标；红队变成表演。"),
        ("上亿", "路线沙盘", "推演多条路线的概率、算力、监管与竞品；人下注并承担不对称风险。",
         "把沙盘当预测机；用 AI 的一致性替代真实世界的不确定性。"),
    ]
    tier_rows = "".join('<tr><td><b>%s</b></td><td>%s</td><td>%s</td><td class="src">%s</td></tr>' % (
        esc(a), esc(b), esc(c), esc(d)) for a, b, c, d in tiers)

    qa = [
        ("哪些是行业惯例，哪些只是历史习惯？",
         "惯例：按公司罗列、按融资额排序、用「万亿市场」开头、把 demo 当进展。它们不是真理，只是写起来省事。本站改成按层、按可核实事实、按日期。"),
        ("基础构成单元是什么？成本多少？溢价在哪？",
         "单元是一条「实体 + 日期 + 来源 + 原文」的事实。边际成本≈一次抓取加一次核对；溢价不在信息，在对比与判断——同一组事实，能否看出谁在真交付。"),
        ("需求是谁的？原始问题还在吗？",
         "三类读者：求职者要知道哪些技能在变贵；工程团队要选型；投资人要排雷。原始问题只有一个——「到哪一步了」。可删：融资排行榜、参数表、无日期的愿景。"),
        ("规模极大时，问题还一样吗？从零怎么做？",
         "不一样。一万个实体时，问题变成去重、版本与检索。从零会做两张表：实体表与证据表，多对多；每条事实带版本与失效日期。"),
        ("护城河是静态资源，还是迭代与交付能力？",
         "静态名单会被抄。可重跑的采集脚本、分级规则、纠错记录与「未核实清单」抄不走，因为它们要求承认不知道。"),
        ("目标只为赚钱还是创造价值？最坏结果？",
         "目标是让判断可被检验。最坏结果是没人看，或者某条数据错了被指出——后者可接受，前者要靠选题解决。坏消息：很多实体没有公开的付费部署；不因为写了就保留。"),
        ("先砍哪 30%%？驱动力是什么？危机来了怎么办？",
         "砍掉无来源的形容词、重复的融资条目、证据最弱的区域长尾。驱动力是「把不确定变清楚」。危机时先保证据链，砍掉所有解释性文字。"),
    ]
    qa_html = "".join('<div class="tl-item"><div class="tl-date">Q%d</div><div><h4>%s</h4><p>%s</p></div></div>' % (
        i + 1, esc(q), esc(a)) for i, (q, a) in enumerate(qa))

    models = [
        ("第一性原理", "剥到不可推翻的事实是什么？", "不是「具身智能很热」，而是「某台机器在某天完成了某件事，有来源」。", "以事实为单元重建结构"),
        ("系统思维", "要素之间怎么互相拖累？", "本体—模型—数据—场景四层互相卡：有本体缺数据，有模型缺产线。", "四层结构图 + 跨层判断"),
        ("概率思维", "这个说法的胜率与误差？", "融资额与 demo 常有，付费部署与连续运行数据很少。", "给每条事实标证据级别"),
        ("复利思维", "什么会越用越值钱？", "可重跑的采集与纠错流程，而不是一次性名单。", "数据与脚本分离"),
        ("逆向思维", "怎么把这件事搞砸？", "把 demo 当交付、把融资当收入、把开源当免费。", "先写反面证据栏"),
        ("二阶思维", "然后呢？", "人形进厂 → 维保与责任划分 → 保险与标准；标准又反过来抬高门槛。", "治理层单列"),
        ("机会成本", "选了 A 放弃了什么？", "选 20 个工作台深挖，放弃覆盖 200 个。", "只保留可核验的前 20"),
        ("边际思维", "再一条来源带来多少新信息？", "第 30 条融资讯息接近零；一条部署客户公告信息很高。", "按信息量而非数量采集"),
        ("均值回归", "这是异常还是基准？", "单季 +1445% 是低基数；看两年复合更稳。", "同时给同比与绝对额"),
        ("帕累托 80/20", "哪 20% 解释 80%？", "12 个事件解释了 2026 的方向。", "时间线只留 12 条"),
        ("奥卡姆剃刀", "有没有更简单的解释？", "「量产在即」更简单的解释是「产能爬坡 + 旧机型退役」。", "把退役与量产并列写"),
        ("证实偏差", "我在找支持自己的证据吗？", "只收好消息会让行业看起来比实际顺。", "强制采集失败与跳票"),
        ("认知偏误清单", "锚定、损失厌恶在哪？", "锚定在「上亿美元融资」；损失厌恶让公司不愿公布故障率。", "数字都带日期与口径"),
        ("峰终定律", "读者会记住哪两个点？", "开头的判断与最后的可执行清单。", "首屏给结论，结尾给动作"),
        ("福格模型", "读者为什么不动？", "动机有，能力不足（不知道从哪查），触发缺失。", "每页给一个下一步"),
        ("地图≠疆域", "这张图漏了什么？", "漏了没被报道的公司、失败后消失的团队、非英语市场。", "未核实清单与范围声明"),
        ("能力圈", "哪些我不该下结论？", "具体公司的技术优劣、未公开的财务。", "只写有来源的部分"),
        ("囚徒困境", "谁有动机隐藏信息？", "厂商隐藏故障率，客户隐藏产线数据，双方都怕被对比。", "优先采信客户方公告"),
        ("代理问题", "谁的激励和事实不一致？", "卖方分析师的评级、厂商的 demo 剪辑。", "分级时降权"),
        ("反脆弱", "怎么从错误中变强？", "多源冗余 + 可重跑 + 公开纠错，单条错了不至于毁掉整站。", "数据文件 + 生成脚本 + issue 纠错"),
    ]
    model_rows = "".join('<tr><td><b>%s</b></td><td class="src">%s</td><td>%s</td><td class="src">%s</td></tr>' % (
        esc(a), esc(b), esc(c), esc(d)) for a, b, c, d in models)

    html = head("判断 · 分层、七问与二十个模型", "四档薪资层级如何使用 AI；七个第一性问题；二十个思维模型对本站的核对。", "judge.html")
    html += """
<header class="hero"><div class="wrap">
  <div class="kicker">判断</div>
  <h1 style="max-width:16em">工具会过时，<br>判断标准不会</h1>
  <p class="lede">同一批模型，在不同人手里产出完全不同。差别不在提示词，在谁定义「什么算对」、谁掌握验证回路、谁承担下注的后果。</p>
</div></header>

<section class="section" style="padding-top:8px"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">分层</div><h2>四档，四种用法</h2></div>
  <p>薪资越高，AI 承担的「执行」越少，「反证与推演」越多；人守住目标函数与风险底线。下表是角色差异，不是能力鄙视链。</p></div>
  <div class="rv">%s</div>
  <div class="table-wrap mt-3 rv"><table class="t-modes">
    <thead><tr><th>年包</th><th>AI 的角色</th><th>人的核心工作</th><th>典型失效</th></tr></thead>
    <tbody>%s</tbody></table></div>
</div></section>

<section class="section dark"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">七问</div><h2>用同一套问题，<br>拆这座图谱</h2></div>
  <p>问题本身比答案重要。下面是这套问题在本项目上的实际答案，可以直接换成你的项目再问一遍。</p></div>
  <div class="timeline rv">%s</div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">核对</div><h2>二十个模型，二十次追问</h2></div>
  <p>不是列名词，而是每个模型对本站提出的一个具体问题和它导致的改动。没有导致改动的模型，说明用得不够狠。</p></div>
  <div class="table-wrap rv"><table>
    <thead><tr><th>模型</th><th>追问</th><th>本站的核对结果</th><th>动作</th></tr></thead>
    <tbody>%s</tbody></table></div>
</div></section>

<section class="section"><div class="wrap">
  <div class="sec-head rv"><div><div class="kicker">结论</div><h2>三条能带走的</h2></div><p></p></div>
  <div class="grid grid-3 rv">
    <div class="card"><div class="k">01</div><h3>先定义「错」</h3><p>能让别人指出你错在哪，比说服别人你对更有价值。证据分级与未核实清单，就是把「可能错」的位置先标出来。</p></div>
    <div class="card"><div class="k">02</div><h3>把「人审」做成状态</h3><p>审批不是聊天里的一句「可以」，而是一个可恢复的中断点：状态、超时、退回理由都要落盘。</p></div>
    <div class="card"><div class="k">03</div><h3>只搬一项机制</h3><p>幂等产物 + 可恢复中断。框架会换，这组约定不会。它决定了你能不能放心让 agent 跑一夜。</p></div>
  </div>
</div></section>
""" % (tier_svg(), tier_rows, qa_html, model_rows)
    html += foot()
    open(os.path.join(SITE, "judge.html"), "w", encoding="utf-8").write(html)
