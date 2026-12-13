import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from pages_a import atlas, index
from pages_b import evidence, judge, workbench

ents = common.load("entities.json")
wb = common.load("workbench.json")
trial = common.load("trial.json")
index(ents["entities"], trial, wb)
atlas(ents["entities"])
workbench(wb, trial)
evidence(ents, wb)
judge()
print("built:", ", ".join(sorted(f for f in os.listdir(common.SITE) if f.endswith(".html"))))
print("entity count:", len(ents["entities"]))

# 404 page
html404 = common.head("页面不存在 · 具身智能图谱", "这个地址没有内容。", "")
html404 += '<section class="hero"><div class="wrap"><div class="kicker">404</div><h1>这个地址没有内容</h1>' \
           '<p class="lede">可能是链接写错了，或者这一页还没做。回到总览，或者直接看图谱。</p>' \
           '<p class="mt-3"><a class="tag solid" href="index.html">回到总览</a> <a class="tag" href="atlas.html">打开图谱</a></p></div></section>'
html404 += common.foot()
open(os.path.join(common.SITE, "404.html"), "w", encoding="utf-8").write(html404)
print("built: 404.html")
