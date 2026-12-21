import { liquidGlass, isLensSupported } from "./vendor/glasswork-lens.js";
import { sampler, pickInk, adapt, tintFloor } from "./vendor/glasswork-adapt.js";

const diagram = document.querySelector(".diagram");
const pane = diagram?.querySelector(":scope > svg");
const root = document.documentElement;
const darkMode = matchMedia("(prefers-color-scheme: dark)");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const reducedTransparency = matchMedia("(prefers-reduced-transparency: reduce)");
const forcedColors = matchMedia("(forced-colors: active)");
const settingsKey = "ai-project-memory-glass-tint";
const clamp = value => Math.min(1.5, Math.max(0, value));
const scales = { light: 1, dark: 1 };

function readSettings() {
  try {
    const stored = JSON.parse(localStorage.getItem(settingsKey) || "{}");
    for (const kind of ["light", "dark"]) {
      if (typeof stored[kind] === "number" && Number.isFinite(stored[kind])) {
        scales[kind] = clamp(stored[kind]);
      }
    }
  } catch { /* Storage may be unavailable. */ }
}

function applySettings() {
  for (const kind of ["light", "dark"]) {
    root.style.setProperty("--glass-" + kind + "-scale", String(scales[kind]));
    const input = document.getElementById("glass-" + kind);
    const output = document.getElementById("glass-" + kind + "-value");
    if (input) {
      input.value = String(scales[kind]);
      input.setAttribute("aria-valuetext", scales[kind].toFixed(1) + "×");
    }
    if (output) output.value = scales[kind].toFixed(1) + "×";
  }
}

readSettings();
applySettings();
for (const kind of ["light", "dark"]) {
  const input = document.getElementById("glass-" + kind);
  input?.addEventListener("input", () => {
    scales[kind] = clamp(Number(input.value));
    applySettings();
  });
  input?.addEventListener("change", () => {
    try { localStorage.setItem(settingsKey, JSON.stringify(scales)); } catch { /* Optional storage. */ }
  });
}

if (diagram && pane) {
  const reader = sampler();
  const sampleCanvas = document.createElement("canvas");
  const context = sampleCanvas.getContext("2d");
  let image = null;
  let imageVersion = 0;
  let ink = darkMode.matches ? "light" : "dark";
  let visible = true;
  let lens = null;

  function setInk(next) {
    ink = next;
    if (diagram.dataset.ink !== next) diagram.dataset.ink = next;
  }
  setInk(ink);

  function useLens() {
    return isLensSupported() && !reducedTransparency.matches && !forcedColors.matches;
  }
  if (useLens()) lens = liquidGlass(pane, { rim: 44, edge: 1.1, power: 2.6, dispersion: .15 });

  function fallback() {
    setInk(darkMode.matches ? "light" : "dark");
    diagram.style.setProperty("--sample-density", "1");
    diagram.style.setProperty("--glass-floor", ".75");
    diagram.style.setProperty("--glass-keep", "1");
  }

  // The scene is the page's own local SVG. Match its CSS background-size and
  // animated position before sampling the 5 × 3 grid beneath the glass.
  function sampleScene() {
    if (!visible || document.hidden || !image || !context) return;
    const bounds = pane.getBoundingClientRect();
    if (bounds.width < 1 || bounds.height < 1) return;
    const width = Math.max(1, Math.round(bounds.width * .25));
    const height = Math.max(1, Math.round(bounds.height * .25));
    if (sampleCanvas.width !== width) sampleCanvas.width = width;
    if (sampleCanvas.height !== height) sampleCanvas.height = height;
    const position = getComputedStyle(diagram, "::before").backgroundPosition.split(/\s+/);
    const fraction = value => value.endsWith("%") ? parseFloat(value) / 100 : .5;
    const x = (width - width * 1.8) * fraction(position[0] || "50%");
    const y = (height - height * 1.8) * fraction(position[1] || "50%");
    context.clearRect(0, 0, width, height);
    context.drawImage(image, x, y, width * 1.8, height * 1.8);
    if (!reader.capture(sampleCanvas, bounds.width, bounds.height)) { fallback(); return; }
    const patch = reader.sample({ x: 0, y: 0, w: bounds.width, h: bounds.height });
    if (!patch) { fallback(); return; }
    const next = darkMode.matches ? "light" : pickInk(patch.luminance, ink, .5, .05);
    setInk(next);
    const material = adapt(patch, next);
    const floor = Math.min(.95, tintFloor(patch.luminance, patch.texture, next, next === "light" ? 16 / 255 : 1) + .025);
    diagram.style.setProperty("--sample-density", material.density.toFixed(3));
    diagram.style.setProperty("--glass-density", material.density.toFixed(3));
    diagram.style.setProperty("--glass-keep", material.saturate.toFixed(3));
    diagram.style.setProperty("--glass-floor", floor.toFixed(3));
  }

  function loadScene() {
    const version = ++imageVersion;
    image = null;
    setInk(darkMode.matches ? "light" : "dark");
    const candidate = new Image();
    candidate.onload = () => {
      if (version !== imageVersion) return;
      image = candidate;
      sampleScene();
    };
    candidate.onerror = () => { if (version === imageVersion) fallback(); };
    candidate.src = new URL(darkMode.matches ? "./glass-scene-dark.svg" : "./glass-scene-light.svg", import.meta.url).href;
  }

  function accessibilityChanged() {
    if (!useLens()) {
      lens?.destroy();
      lens = null;
    } else if (!lens) {
      lens = liquidGlass(pane, { rim: 44, edge: 1.1, power: 2.6, dispersion: .15 });
    }
    sampleScene();
  }
  darkMode.addEventListener("change", loadScene);
  reducedMotion.addEventListener("change", sampleScene);
  reducedTransparency.addEventListener("change", accessibilityChanged);
  forcedColors.addEventListener("change", accessibilityChanged);
  document.addEventListener("visibilitychange", sampleScene);
  if ("ResizeObserver" in window) new ResizeObserver(sampleScene).observe(pane);
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(entries => {
      visible = entries[0].isIntersecting;
      if (visible) sampleScene();
    }).observe(diagram);
  }
  setInterval(() => { if (!reducedMotion.matches) sampleScene(); }, 1200);
  loadScene();
}

