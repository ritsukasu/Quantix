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
    document.querySelectorAll(".ad-slide").forEach((slide) => {
      if (slide.dataset.a === slide.className) return;  // React may reuse the node for the next slide
      slide.dataset.a = slide.className;
      slide.querySelectorAll(".ad-anim, .ad-pop").forEach((n) => { n.style.opacity = 0; });
      const tl = anime.timeline({ easing: "easeOutExpo", duration: 700 });
      tl.add({ targets: slide.querySelectorAll(".ad-anim"), opacity: [0, 1], translateY: [18, 0], delay: anime.stagger(80) });
      const pops = slide.querySelectorAll(".ad-pop");
      if (pops.length) tl.add({ targets: pops, opacity: [0, 1], scale: [0.86, 1], translateY: [14, 0], delay: anime.stagger(90), easing: "easeOutBack", duration: 650 }, 120);
      const path = slide.querySelector(".route-line"), truck = slide.querySelector(".route-truck");
      if (path && truck) {
        const svg = path.ownerSVGElement, box = svg.getBoundingClientRect(), wrap = truck.parentElement.getBoundingClientRect();
        const k = box.width / svg.viewBox.baseVal.width, ox = box.left - wrap.left, oy = box.top - wrap.top;
        const half = truck.offsetWidth / 2, len = path.getTotalLength(), pos = { t: 0 };
        const place = () => { const pt = path.getPointAtLength(pos.t * len); truck.style.transform = "translate(" + (ox + pt.x * k - half) + "px," + (oy + pt.y * k - half) + "px)"; };
        place();
        anime({ targets: pos, t: 1, easing: "easeInOutSine", duration: 2800, delay: 400, update: place });
        anime({ targets: path, strokeDashoffset: [0, -44], easing: "linear", duration: 2600, loop: true });
      }
    });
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
