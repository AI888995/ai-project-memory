import { liquidGlass, isLensSupported } from "./vendor/glasswork-lens.js";

const header = document.querySelector(".site-header");
const reduced = matchMedia("(prefers-reduced-transparency: reduce)");
const forced = matchMedia("(forced-colors: active)");
let lens;

function updateLens() {
  const enabled = header && "ResizeObserver" in window && isLensSupported() && !reduced.matches && !forced.matches;
  if (enabled && !lens) lens = liquidGlass(header, { rim: 16, edge: 0.55, dispersion: 0.08 });
  else if (!enabled && lens) { lens.destroy(); lens = null; }
}
updateLens();
if (reduced.addEventListener) reduced.addEventListener("change", updateLens);
if (forced.addEventListener) forced.addEventListener("change", updateLens);
