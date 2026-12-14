(() => {
  const root = document.documentElement;
  root.classList.add("js");
  try { if (sessionStorage.getItem("qx-seen")) root.classList.add("qx-seen"); } catch (e) {}

  const ease = (t) => (t === 1 ? 1 : 1 - Math.pow(2, -10 * t));
  const count = (el) => {
    const end = parseFloat(el.dataset.count), suffix = el.dataset.suffix || "", start = performance.now(), dur = 1400;
    const tick = (now) => {
      const t = Math.min((now - start) / dur, 1);
      el.textContent = Math.round(end * ease(t)) + suffix;
      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  const io = new IntersectionObserver(
    (entries) => entries.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.classList.add("in");
      if (e.target.dataset.count) count(e.target);
      io.unobserve(e.target);
    }),
    { threshold: 0.18 }
  );
  const typed = (el) => {
    const words = el.dataset.typed.split("|");
    let w = 0, c = words[0].length, deleting = true;
    const tick = () => {
      const word = words[w];
      c += deleting ? -1 : 1;
      el.textContent = word.slice(0, c);
      let delay = deleting ? 38 : 75;
      if (!deleting && c === word.length) { deleting = true; delay = 1500; }
      else if (deleting && c === 0) { deleting = false; w = (w + 1) % words.length; delay = 320; }
      setTimeout(tick, delay);
    };
    setTimeout(tick, 2800);
  };
  // anime.js entrances (skipped when the visitor prefers reduced motion)
  const calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (window.anime && !calm) root.classList.add("anime-ok");
  const motion = () => {
    if (!window.anime || calm) return;
    const cards = [...document.querySelectorAll(".product-card:not([data-a]), .m-card:not([data-a])")];
    if (cards.length) {
      cards.forEach((c) => c.setAttribute("data-a", "1"));
      anime({ targets: cards.slice(0, 24), opacity: [0, 1], translateY: [16, 0], delay: anime.stagger(40), duration: 520, easing: "easeOutCubic" });
    }
  };
  const scan = () => {
    motion();
    document.querySelectorAll("[data-typed]:not([data-o])").forEach((el) => { el.setAttribute("data-o", "1"); typed(el); });
    document.querySelectorAll(".reveal:not([data-o]), .reveal-words:not([data-o]), [data-count]:not([data-o])").forEach((el) => { el.setAttribute("data-o", "1"); io.observe(el); });
    const loader = document.getElementById("qx-loader");
    if (loader && !loader.dataset.o) {
      loader.dataset.o = "1";
      if (root.classList.contains("qx-seen")) loader.classList.add("skip");
      try { sessionStorage.setItem("qx-seen", "1"); } catch (e) {}
    }
  };
  new MutationObserver(scan).observe(root, { childList: true, subtree: true });
  scan();

  document.addEventListener("error", (e) => { if (e.target && e.target.tagName === "IMG") e.target.classList.add("img-fail"); }, true);

  document.addEventListener("pointermove", (e) => {
    const el = e.target.closest && e.target.closest(".spot");
    if (!el) return;
    const r = el.getBoundingClientRect();
    el.style.setProperty("--mx", e.clientX - r.left + "px");
    el.style.setProperty("--my", e.clientY - r.top + "px");
  });

  const onScroll = () => root.classList.toggle("scrolled", window.scrollY > 24);
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();
})();

// A photo that fails to load is hidden so the white tile stays clean (no broken-image icon).
document.addEventListener("error", function (e) {
  var t = e.target;
  if (t && t.tagName === "IMG" && t.classList.contains("media-img")) t.style.visibility = "hidden";
}, true);

// Icon-only buttons get a hover tooltip from their label, so nobody has to guess what an icon does.
(function () {
  var pending = 0;
  function label() {
    pending = 0;
    document.querySelectorAll("button[aria-label]:not([title]), a[aria-label]:not([title])").forEach(function (el) {
      el.setAttribute("title", el.getAttribute("aria-label"));
    });
  }
  new MutationObserver(function () { if (!pending) pending = setTimeout(label, 400); }).observe(document.documentElement, { childList: true, subtree: true });
  label();
})();

document.addEventListener("animationend", function (e) {
  if (!e.target.classList || !e.target.classList.contains("bn-fill")) return;
  var next = document.querySelector(".bn-next");
  if (next) next.click();
});

(function () {
  var x0 = 0, y0 = 0, on = false;
  document.addEventListener("touchstart", function (e) {
    var t = e.target.closest && e.target.closest(".bn-main");
    on = !!t;
    if (on) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }
  }, { passive: true });
  document.addEventListener("touchend", function (e) {
    if (!on) return;
    on = false;
    var t = e.changedTouches[0], dx = t.clientX - x0, dy = t.clientY - y0;
    if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy) * 1.4) return;
    var btn = document.querySelector(dx < 0 ? ".bn-next" : ".bn-prev");
    if (btn) btn.click();
  }, { passive: true });
})();

document.addEventListener("click", function (e) {
  var it = e.target.closest && e.target.closest(".seg-item");
  if (!it) return;
  setTimeout(function () { it.scrollIntoView({ inline: "center", block: "nearest", behavior: "smooth" }); }, 60);
});

window.qxNotice = function (text, tr, patterns, lang) {
  if (!text || !tr) return text;
  if (tr[text] !== undefined) return tr[text];
  for (const [source, key] of patterns) {
    const m = new RegExp(source).exec(text);
    if (m && tr[key] !== undefined) {
      return m.slice(1).reduce((out, v, i) => out.split("{" + i + "}").join(v), tr[key]);
    }
  }
  const d = /^([A-Z][a-z]{2}) (\d{2}), (\d{4})$/.exec(text);
  if (d) {
    const when = new Date(d[1] + " " + d[2] + ", " + d[3] + " 12:00:00");
    const tag = { fil: "fil-PH", ko: "ko-KR", ja: "ja-JP", zh: "zh-CN", es: "es-ES" }[lang];
    if (tag && !isNaN(when)) {
      return when.toLocaleDateString(tag, { year: "numeric", month: "short", day: "numeric" });
    }
  }
  return text;
};
