(() => {
  "use strict";
  const root = document.documentElement;
  const theme = document.getElementById("theme-select");
  const motion = document.getElementById("motion-toggle");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const scales = { light: 1, dark: 1 };
  const glassKey = "ai-project-memory-glass-tint";
  const uiKey = "ai-project-memory-display";

  function read(key) {
    try { return JSON.parse(localStorage.getItem(key) || "{}"); } catch (_) { return {}; }
  }
  function save(key, value) {
    try { localStorage.setItem(key, JSON.stringify(value)); } catch (_) { /* Optional storage. */ }
  }
  function clamp(value) { return Math.min(1.5, Math.max(0, value)); }
  const savedGlass = read(glassKey);
  for (const kind of ["light", "dark"]) {
    if (typeof savedGlass[kind] === "number" && Number.isFinite(savedGlass[kind])) scales[kind] = clamp(savedGlass[kind]);
  }
  function applyGlass() {
    for (const kind of ["light", "dark"]) {
      const input = document.getElementById("glass-" + kind);
      const output = document.getElementById("glass-" + kind + "-value");
      input.value = String(scales[kind]);
      input.setAttribute("aria-valuetext", scales[kind].toFixed(1) + "×");
      output.value = scales[kind].toFixed(1) + "×";
    }
    const kind = root.dataset.theme === "light" ? "light" : "dark";
    const alpha = kind === "light" ? 0.60 + 0.24 * scales.light : 0.55 + 0.23 * scales.dark;
    root.style.setProperty("--glass-alpha", Math.min(0.97, alpha).toFixed(3));
  }
  const settings = read(uiKey);
  theme.value = settings.theme === "light" ? "light" : "dark";
  motion.checked = typeof settings.motion === "boolean" ? settings.motion : true;
  function applyDisplay() {
    root.dataset.theme = theme.value;
    const enabled = motion.checked && !reduced.matches;
    root.dataset.motion = enabled ? "on" : "off";
    document.querySelector('meta[name="theme-color"]').content = theme.value === "light" ? "#f2f5ff" : "#080d1c";
    applyGlass();
    if (!enabled) document.querySelectorAll(".reveal-pending").forEach(el => el.classList.remove("reveal-pending"));
    document.dispatchEvent(new Event("site-motion-change"));
  }
  function saveDisplay() {
    applyDisplay();
    save(uiKey, { theme: theme.value, motion: motion.checked });
  }
  theme.addEventListener("change", saveDisplay);
  motion.addEventListener("change", saveDisplay);
  if (reduced.addEventListener) reduced.addEventListener("change", applyDisplay);
  for (const kind of ["light", "dark"]) {
    const input = document.getElementById("glass-" + kind);
    input.addEventListener("input", () => { scales[kind] = clamp(Number(input.value)); applyGlass(); });
    input.addEventListener("change", () => save(glassKey, scales));
  }
  applyDisplay();

  if ("IntersectionObserver" in window && root.dataset.motion === "on") {
    const reveal = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.remove("reveal-pending");
          reveal.unobserve(entry.target);
        }
      });
    }, { threshold: 0.06 });
    document.querySelectorAll("[data-reveal]").forEach(el => {
      if (el.getBoundingClientRect().top > window.innerHeight) {
        el.classList.add("reveal-pending");
        reveal.observe(el);
      }
    });
    document.addEventListener("site-motion-change", () => {
      if (root.dataset.motion === "off") reveal.disconnect();
    });
  }

  const links = Array.from(document.querySelectorAll(".main-nav a"));
  const sections = links.map(link => document.querySelector(link.getAttribute("href")));
  let scheduled = false;
  function updateNavigation() {
    scheduled = false;
    let current = -1;
    const offset = document.querySelector(".site-header").offsetHeight + 110;
    sections.forEach((section, index) => {
      if (section && section.getBoundingClientRect().top <= offset) current = index;
    });
    links.forEach((link, index) => {
      if (index === current) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }
  window.addEventListener("scroll", () => {
    if (!scheduled) { scheduled = true; requestAnimationFrame(updateNavigation); }
  }, { passive: true });
  window.addEventListener("resize", updateNavigation);
  updateNavigation();
})();
