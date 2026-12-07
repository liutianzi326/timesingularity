/* TimeSingularity — front-end logic (vanilla JS, no build step) */
(function () {
  "use strict";

  var TOOLS = window.TS_TOOLS || [];
  var POSTS = window.TS_POSTS || [];
  var CATS = window.TS_CATS || [];

  var state = { q: "", cat: "All", sort: "hot" };

  /* ---------- helpers ---------- */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function initial(name) { return (name || "?").trim().charAt(0).toUpperCase(); }
  function priceClass(p) {
    p = (p || "").toLowerCase();
    if (p.indexOf("free") === 0 && p !== "freemium") return "price-free";
    if (p === "freemium") return "price-freemium";
    return "price-paid";
  }
  /* Affiliate-aware outbound link.
     Priority: affiliate.js registry  >  tool.aff  >  tool.url
     Every outbound link gets utm params so the network dashboard and our own
     click log can both be reconciled. */
  function affLink(t) {
    return (window.TS_AFFILIATE && window.TS_AFFILIATE[t.id]) || t.aff || "";
  }
  function isAff(t) { return !!affLink(t); }
  function outLink(t) {
    var base = affLink(t) || t.url;
    if (!base) return "#";
    return base + (base.indexOf("?") > -1 ? "&" : "?") +
      "utm_source=timesingularity&utm_medium=directory" +
      "&utm_campaign=" + encodeURIComponent(t.id) +
      "&utm_content=" + encodeURIComponent(t.cat.replace(/\s+/g, "-").toLowerCase());
  }

  function toolCard(t) {
    return '<article class="card" data-id="' + esc(t.id) + '">' +
      '<div class="card-top">' +
        '<div class="avatar" aria-hidden="true">' + esc(initial(t.name)) + '</div>' +
        '<div><h3>' + esc(t.name) + '</h3>' +
        '<div class="small muted">' + esc(t.cat) + '</div></div>' +
      '</div>' +
      '<p>' + esc(t.tagline) + '</p>' +
      '<div class="tagrow">' +
        '<span class="tag ' + priceClass(t.pricing) + '">' + esc(t.pricing) + '</span>' +
        (t.hot ? '<span class="tag">Trending</span>' : '') +
        (isAff(t) ? '<span class="tag tag-aff">Affiliate</span>' : '') +
      '</div>' +
      '<div class="card-actions">' +
        '<a class="link-out" href="' + esc(outLink(t)) + '" target="_blank" rel="noopener nofollow sponsored" ' +
        'data-click="tool" data-id="' + esc(t.id) + '">Visit →</a>' +
        '<span class="small muted" style="margin-left:auto">' + esc(t.cat) + '</span>' +
      '</div>' +
    '</article>';
  }

  function postRow(p) {
    return '<a class="post" href="blog/' + esc(p.slug) + '.html">' +
      '<div class="post-date">' + esc(p.date) + '</div>' +
      '<div><h3>' + esc(p.title) + '</h3><p>' + esc(p.excerpt) + '</p></div>' +
    '</a>';
  }

  function filterTools() {
    var q = state.q.trim().toLowerCase();
    var list = TOOLS.filter(function (t) {
      if (state.cat !== "All" && t.cat !== state.cat) return false;
      if (!q) return true;
      return (t.name + " " + t.tagline + " " + t.cat + " " + t.pricing).toLowerCase().indexOf(q) > -1;
    });
    if (state.sort === "az") list.sort(function (a, b) { return a.name.localeCompare(b.name); });
    if (state.sort === "hot") list.sort(function (a, b) { return (b.hot ? 1 : 0) - (a.hot ? 1 : 0); });
    return list;
  }

  function renderGrid(el, list) {
    if (!el) return;
    el.innerHTML = list.length ? list.map(toolCard).join("") :
      '<div class="empty">No tools match “' + esc(state.q) + '”. Try a broader keyword.</div>';
  }

  /* ---------- homepage ---------- */
  function initHome() {
    var featured = document.getElementById("featured-grid");
    if (featured) {
      renderGrid(featured, TOOLS.filter(function (t) { return t.hot; }).slice(0, 8));
    }
    var latest = document.getElementById("latest-posts");
    if (latest) latest.innerHTML = POSTS.slice(0, 3).map(postRow).join("");
    renderCatChips();
    renderCatGrid();
  }

  function renderCatChips() {
    var box = document.getElementById("cat-chips");
    if (!box) return;
    var all = ["All"].concat(CATS);
    box.innerHTML = all.map(function (c) {
      return '<button class="chip' + (c === "All" ? " active" : "") + '" data-cat="' + esc(c) + '">' + esc(c) + '</button>';
    }).join("");
  }

  function renderCatGrid() {
    var box = document.getElementById("cat-grid");
    if (!box) return;
    box.innerHTML = CATS.map(function (c) {
      var n = TOOLS.filter(function (t) { return t.cat === c; }).length;
      return '<a class="cat" href="tools.html?cat=' + encodeURIComponent(c) + '">' +
        '<b>' + esc(c) + '</b><span>' + n + ' tools</span></a>';
    }).join("");
  }

  /* ---------- directory page ---------- */
  function initDirectory() {
    var grid = document.getElementById("tool-grid");
    var input = document.getElementById("tool-search");
    var chips = document.getElementById("cat-chips");
    var count = document.getElementById("tool-count");
    var sortSel = document.getElementById("tool-sort");

    var params = new URLSearchParams(location.search);
    state.cat = params.get("cat") || "All";

    function paint() {
      var list = filterTools();
      renderGrid(grid, list);
      if (count) count.textContent = list.length + " tools";
    }

    if (chips) {
      chips.innerHTML = ["All"].concat(CATS).map(function (c) {
        return '<button class="chip' + (c === state.cat ? " active" : "") + '" data-cat="' + esc(c) + '">' + esc(c) + '</button>';
      }).join("");
      chips.addEventListener("click", function (e) {
        var b = e.target.closest(".chip");
        if (!b) return;
        state.cat = b.getAttribute("data-cat");
        chips.querySelectorAll(".chip").forEach(function (x) { x.classList.remove("active"); });
        b.classList.add("active");
        paint();
      });
    }
    if (input) {
      input.addEventListener("input", function () { state.q = input.value; paint(); });
    }
    if (sortSel) {
      sortSel.addEventListener("change", function () { state.sort = sortSel.value; paint(); });
    }
    paint();
  }

  /* ---------- blog list ---------- */
  function initBlog() {
    var box = document.getElementById("post-list");
    if (box) box.innerHTML = POSTS.map(postRow).join("");
  }

  /* ---------- legacy article route ---------- */
  /* Articles live at /blog/<slug>.html now. article.html self-redirects; nothing to do here. */
  function initArticle() {}

  /* ---------- newsletter ---------- */
  /* 接入方式：把 window.TS_SUBSCRIBE_ENDPOINT 换成你的后端/表单服务地址
     （Formspree / Buttondown / ConvertKit / Cloudflare Worker 均可）。
     未配置时本地演示：写入 localStorage，不丢用户。 */
  function initSubscribe() {
    document.querySelectorAll(".nl-form").forEach(function (form) {
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var input = form.querySelector('input[type="email"]');
        var note = form.parentNode.querySelector(".nl-note") || form.querySelector(".nl-note");
        var email = (input.value || "").trim();
        if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
          if (note) { note.textContent = "请输入有效的邮箱地址。"; note.style.color = "#c0392b"; }
          return;
        }
        var ep = window.TS_SUBSCRIBE_ENDPOINT;
        if (ep) {
          fetch(ep, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email: email, source: location.pathname })
          }).then(function () {
            if (note) { note.textContent = "已订阅 ✅ 每周一封，随时退订。"; note.style.color = "#0f9d58"; }
            input.value = "";
          }).catch(function () {
            if (note) { note.textContent = "网络错误，请稍后重试。"; note.style.color = "#c0392b"; }
          });
        } else {
          try {
            var k = "ts_subs", arr = JSON.parse(localStorage.getItem(k) || "[]");
            arr.push({ email: email, at: new Date().toISOString() });
            localStorage.setItem(k, JSON.stringify(arr));
          } catch (err) { /* ignore */ }
          if (note) { note.textContent = "已记录（演示模式，未配置后端）。配好 TS_SUBSCRIBE_ENDPOINT 即真实收件。"; note.style.color = "#0f9d58"; }
          input.value = "";
        }
      });
    });
  }

  /* ---------- outbound click tracking ---------- */
  function initTracking() {
    document.addEventListener("click", function (e) {
      var a = e.target.closest("[data-click]");
      if (!a) return;
      var payload = { t: a.getAttribute("data-click"), id: a.getAttribute("data-id"), path: location.pathname, ts: Date.now() };
      // 接入 GA4 / Plausible / 自建端点时在此上报
      if (window.TS_TRACK_ENDPOINT) {
        navigator.sendBeacon && navigator.sendBeacon(window.TS_TRACK_ENDPOINT, JSON.stringify(payload));
      }
      if (window.dataLayer) window.dataLayer.push({ event: "outbound_click", payload: payload });
    });
  }

  /* ---------- misc ---------- */
  function initMisc() {
    var y = document.getElementById("year");
    if (y) y.textContent = new Date().getFullYear();
    var tg = document.querySelector(".nav-toggle");
    var links = document.querySelector(".nav-links");
    if (tg && links) tg.addEventListener("click", function () { links.classList.toggle("open"); });
    document.querySelectorAll(".nav-links a").forEach(function (a) {
      if (a.getAttribute("href") === location.pathname.split("/").pop()) a.classList.add("active");
    });
    var hs = document.getElementById("hero-search");
    if (hs) hs.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && hs.value.trim()) {
        location.href = "tools.html?q=" + encodeURIComponent(hs.value.trim());
      }
    });
    var ds = document.getElementById("tool-search");
    if (ds) {
      var q = new URLSearchParams(location.search).get("q");
      if (q) { ds.value = q; state.q = q; }
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    initMisc();
    initHome();
    initDirectory();
    initBlog();
    initArticle();
    initSubscribe();
    initTracking();
  });
})();
