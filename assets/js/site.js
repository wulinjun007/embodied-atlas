/* Small, dependency-free interactions. Everything degrades gracefully. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.documentElement.classList.add("js-reveal");

  /* nav hairline on scroll */
  var nav = document.querySelector(".nav");
  function onScroll() {
    if (nav) nav.classList.toggle("is-scrolled", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* reveal on enter */
  var rv = document.querySelectorAll(".rv");
  if (!reduce && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          e.target.classList.add("is-in");
          io.unobserve(e.target);
        }
      });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    rv.forEach(function (el) { io.observe(el); });
    /* never let content stay invisible if the observer misses */
    window.setTimeout(function () {
      rv.forEach(function (el) { el.classList.add("is-in"); });
    }, 2600);
  } else {
    rv.forEach(function (el) { el.classList.add("is-in"); });
  }

  /* tabs */
  document.querySelectorAll("[data-tabs]").forEach(function (group) {
    var buttons = group.querySelectorAll("button[role=tab]");
    buttons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        var id = btn.getAttribute("aria-controls");
        buttons.forEach(function (b) {
          var on = b === btn;
          b.setAttribute("aria-selected", on ? "true" : "false");
          var p = document.getElementById(b.getAttribute("aria-controls"));
          if (p) p.hidden = !on;
        });
        if (id) {
          var panel = document.getElementById(id);
          if (panel) panel.querySelectorAll(".rv").forEach(function (el) { el.classList.add("is-in"); });
        }
      });
    });
  });

  /* filters: buttons carry data-filter-group / data-filter-value */
  document.querySelectorAll("[data-filter-group]").forEach(function (groupEl) {
    var group = groupEl.getAttribute("data-filter-group");
    var chips = groupEl.querySelectorAll(".chip");
    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        var val = chip.getAttribute("data-filter-value");
        chips.forEach(function (c) { c.setAttribute("aria-pressed", c === chip ? "true" : "false"); });
        document.querySelectorAll("[data-entity]").forEach(function (card) {
          var ok = val === "all" || card.getAttribute("data-" + group) === val;
          card.classList.toggle("hide", !ok);
        });
        var shown = document.querySelectorAll("[data-entity]:not(.hide)").length;
        var out = document.getElementById("count-out");
        if (out) out.textContent = shown;
      });
    });
  });

  /* drawer */
  var drawer = document.getElementById("drawer");
  if (drawer) {
    var inner = drawer.querySelector(".drawer-inner");
    var lastFocus = null;
    function close() {
      drawer.classList.remove("open");
      drawer.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
      if (lastFocus) lastFocus.focus();
    }
    document.querySelectorAll("[data-open]").forEach(function (el) {
      el.addEventListener("click", function (ev) {
        var id = el.getAttribute("data-open");
        var src = document.getElementById("d-" + id);
        if (!src) return;
        ev.preventDefault();
        lastFocus = el;
        inner.innerHTML = src.innerHTML;
        drawer.classList.add("open");
        drawer.setAttribute("aria-hidden", "false");
        document.body.style.overflow = "hidden";
        inner.scrollTop = 0;
        var c = inner.querySelector(".drawer-close");
        if (c) c.addEventListener("click", close);
      });
    });
    drawer.addEventListener("click", function (e) { if (e.target === drawer) close(); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
  }

  /* one-time number settle (skipped for reduced motion) */
  if (!reduce) {
    document.querySelectorAll("[data-count]").forEach(function (el) {
      var target = parseFloat(el.getAttribute("data-count"));
      var decimals = (el.getAttribute("data-decimals") || "0") | 0;
      var suffix = el.getAttribute("data-suffix") || "";
      var prefix = el.getAttribute("data-prefix") || "";
      var start = null, dur = 900;
      function step(ts) {
        if (!start) start = ts;
        var p = Math.min(1, (ts - start) / dur);
        var eased = 1 - Math.pow(1 - p, 3);
        var v = target * eased;
        el.textContent = prefix + v.toFixed(decimals).replace(/\B(?=(\d{3})+(?!\d))/g, ",") + suffix;
        if (p < 1) requestAnimationFrame(step);
      }
      var io2 = new IntersectionObserver(function (es) {
        es.forEach(function (e) {
          if (e.isIntersecting) { requestAnimationFrame(step); io2.disconnect(); }
        });
      }, { threshold: 0.4 });
      io2.observe(el);
    });
  }
})();

/* Click-to-load video facades (no third-party requests before opt-in). */
document.querySelectorAll("[data-video]").forEach(function (btn) {
  btn.addEventListener("click", function () {
    var id = btn.getAttribute("data-video");
    if (!id) return;
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + id + "?autoplay=1&rel=0&modestbranding=1";
    f.title = btn.getAttribute("aria-label") || "视频";
    f.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture";
    f.setAttribute("allowfullscreen", "");
    btn.replaceWith(f);
  });
});
