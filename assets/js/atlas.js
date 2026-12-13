/* Atlas drawer: render one entity's evidence from the embedded JSON. */
(function () {
  "use strict";
  var E = window.ENTITIES || {};
  var drawer = document.getElementById("drawer");
  if (!drawer) return;
  var inner = drawer.querySelector(".body");
  var lastFocus = null;

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }
  function list(items, render) {
    if (!items || !items.length) return "";
    return "<ul>" + items.map(function (x) { return "<li>" + render(x) + "</li>"; }).join("") + "</ul>";
  }
  function srcLine(s) {
    var q = s.quote ? "「" + esc(s.quote) + "」" : "";
    var meta = [s.publisher, s.date, s.type, s.grade ? s.grade + " 级" : ""].filter(Boolean).join(" · ");
    return '<a href="' + esc(s.url) + '" target="_blank" rel="noopener">' + esc(s.title || s.url) + "</a>" +
      q + '<div class="src">' + esc(meta) + "</div>";
  }

  function render(e) {
    var h = "";
    h += '<div class="kicker">' + esc(e.region || "") + " · " + esc(e.layer_label || "") + "</div>";
    h += "<h3>" + esc(e.name_zh || e.name_en) + "</h3>";
    if (e.name_en && e.name_en !== e.name_zh) h += '<div class="src">' + esc(e.name_en) + "</div>";
    h += '<p class="lede" style="font-size:17px;margin-top:12px">' + esc(e.one_line_zh || "") + "</p>";
    h += '<div class="blocks">';
    if (e.products_models && e.products_models.length) {
      h += '<div class="blk"><h4>产品与模型</h4>' + list(e.products_models, function (x) {
        return "<b>" + esc(x.name || "") + "</b> " + esc(x.date || "") + " — " + esc(x.fact_zh || "");
      }) + "</div>";
    }
    if (e.deployments && e.deployments.length) {
      h += '<div class="blk"><h4>部署</h4>' + list(e.deployments, function (x) {
        var tier = { paid: "付费", pilot: "试点", internal: "内部", demo: "演示" }[x.tier] || (x.tier || "");
        return esc(x.customer || "") + " · " + esc(x.fact_zh || "") +
          (x.scale ? "（" + esc(x.scale) + "）" : "") + ' <span class="tag">' + esc(tier) + "</span>";
      }) + "</div>";
    }
    if (e.money && e.money.length) {
      h += '<div class="blk"><h4>资金</h4>' + list(e.money, function (x) {
        return esc(x.date || "") + " · " + esc(x.item_zh || "") + " " + esc(x.value || "");
      }) + "</div>";
    }
    if (e.numbers && e.numbers.length) {
      h += '<div class="blk"><h4>关键数字</h4>' + list(e.numbers, function (x) {
        return esc(x.label_zh || "") + "：" + esc(x.value) + " " + esc(x.unit || "") +
          (x.date ? "（" + esc(x.date) + "）" : "");
      }) + "</div>";
    }
    if (e.openness && (e.openness.weights || e.openness.note_zh)) {
      h += '<div class="blk"><h4>开放程度</h4><p class="small">权重：' +
        esc(e.openness.weights || "未说明") + " · 数据：" + esc(e.openness.data || "未说明") +
        " · 许可：" + esc(e.openness.license || "未说明") + "<br>" + esc(e.openness.note_zh || "") + "</p></div>";
    }
    if (e.failure_or_counter_zh) {
      h += '<div class="blk"><h4>反面证据</h4><p class="small">' + esc(e.failure_or_counter_zh) + "</p></div>";
    }
    if (e.sources && e.sources.length) {
      h += '<div class="blk"><h4>来源（' + e.sources.length + "）</h4>" + list(e.sources, srcLine) + "</div>";
    }
    h += '<div class="blk"><h4>置信度</h4><p class="small">' + esc(e.confidence || "未标注") +
      "。绿点＝多数来源为 A 级；琥珀点＝依赖 B 级；红点＝有明确相反证据。</p></div>";
    h += "</div>";
    return h;
  }

  function close() {
    drawer.classList.remove("open");
    drawer.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    if (lastFocus) lastFocus.focus();
  }

  document.querySelectorAll("[data-entity]").forEach(function (el) {
    function open() {
      var id = el.getAttribute("data-open");
      var e = E[id];
      if (!e) return;
      lastFocus = el;
      inner.innerHTML = render(e);
      drawer.classList.add("open");
      drawer.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      drawer.querySelector(".drawer-inner").scrollTop = 0;
    }
    el.addEventListener("click", open);
    el.addEventListener("keydown", function (ev) {
      if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); open(); }
    });
  });
  drawer.addEventListener("click", function (ev) { if (ev.target === drawer) close(); });
  var btn = drawer.querySelector(".drawer-close");
  if (btn) btn.addEventListener("click", close);
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") close(); });
})();
