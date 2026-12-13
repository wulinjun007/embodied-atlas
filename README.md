# 具身智能图谱 · Embodied Atlas

一个可核实的全球具身智能图谱：58 个实体、165 条来源（142 条 A 级），外加 20 个本地/远程多智能体工作台的实测排名与试跑记录。

**在线站点**：https://wulinjun007.github.io/embodied-atlas/

数据截至 **2026-12-13**。每条事实都带来源、日期与原文摘录；查不到的进「未核实」清单，有相反证据的单独写。

## 页面

| 页面 | 内容 |
|---|---|
| `index.html` | 总览：四层结构、全球分布、2026 时间线、现场照片、官方视频、三个可被推翻的判断 |
| `atlas.html` | 58 个实体，按区域/层级筛选；点开看产品、部署、资金、开放度、反面证据与来源原文 |
| `workbench.html` | 20 个工作台的四维评分排名、逐项机制图解、正常/超时/人工退回三分支演示、试跑记录 |
| `evidence.html` | 来源分级、检索口径、38 条未核实项、反面证据、复核与纠错方式 |
| `judge.html` | 四档薪资层级怎么用 AI、七个第一性问题、二十个思维模型的核对结果 |

## 数据与复现

```
data/
  entities.json        合并后的实体与来源（由 data/research/*.json 生成）
  workbench.json       20 个工作台：评分、版本、机制证据、试跑指令
  trial.json           三组真实试跑：单模型基线 / 工具式 handoff / 显式两段编排
  research/            四路调研原始产出（北美、中国、欧日韩、前沿与标准）
  world-110m.json      Natural Earth 国界（world-atlas v2）
tools/
  merge_research.py    合并 research/*.json → entities.json
  topo2svg.py          TopoJSON → 内联 SVG 世界地图
  sitegen/             页面生成器（无第三方依赖）
```

重建成静态页：

```bash
python3 tools/merge_research.py
python3 tools/sitegen/build.py
```

页面是预生成的静态 HTML，不需要运行时框架，也不发第三方请求（视频点击后才加载）。

## 设计与优化记录

- [设计依据](docs/design-notes.md)：字阶、间距、对比度、动效与组件语义的具体取值。
- [五轮优化记录](docs/optimization-log.md)：每轮发现的问题、改动与验证方式。

## 证据规则

- **A 级**：官网、新闻稿、交易所/监管文件、论文、标准原文、客户方公告——可直接支撑事实。
- **B 级**：可信媒体或二手转述——用于定位一手，或在一手缺失时使用并标注。
- **C 级**：聚合站、自媒体、awesome-list——只作线索，不作依据。

每条来源都附原文摘录，可回到 URL 核对。发现错误请提 issue，附 URL、摘录与日期；若与现有来源冲突，两条都保留并标明冲突，不静默覆盖。

## 试跑环境与结果

Apple Silicon / 24 GB / Ollama 0.34.2 / qwen2.5-coder:7b。

| 运行 | JSON 通过 | 总耗时 | 风险一致 |
|---|---|---|---|
| 单模型基线 | 12/12 | 192.2 s | — |
| SDK 工具式 handoff | 12/12（全是空参数的工具调用） | 41.6 s | 0/12 |
| 显式两段编排 | 11/12 | 143.6 s | 10/12 |

远端模型调用因无 API key 未验证；前 3 名工作台的端到端因 Docker 守护进程未启动未完成。这些限制写在 `workbench.html` 与 `judge.html` 里，不藏。

## 许可

- 代码（`tools/`、`assets/js`、`assets/css`）：MIT
- 文字与整理后的数据（`data/*.json`、页面正文）：CC BY 4.0，署名「具身智能图谱」
- 照片：Wikimedia Commons，作者与许可见图注（CC BY-SA 4.0 / CC0）
- 视频：版权归各厂商，本站仅嵌入官方频道，不作二次剪辑
- 地图底图：Natural Earth，经 world-atlas v2 转换

本站是独立整理，不代表任何被收录公司的立场。
