(() => {
  "use strict";
  const prompts = window.MEMORY_PROMPTS || {};
  const tabs = Array.from(document.querySelectorAll("[role=tab]"));
  const panel = document.getElementById("tool-panel");
  const picker = document.getElementById("other-picker");
  const select = document.getElementById("other-tool");
  const lines = document.getElementById("prompt-lines");
  const label = document.getElementById("prompt-name");
  const copy = document.getElementById("copy-prompt");
  const status = document.getElementById("copy-status");
  const primary = new Set(["Codex", "Claude Code", "Cursor", "TRAE"]);
  let active = "Codex";
  let resetTimer;

  Object.keys(prompts).filter(name => !primary.has(name)).forEach(name => {
    const option = document.createElement("option");
    option.value = name;
    option.textContent = name === "其他工具或无法原生安装时" ? "其他工具 / 手动安装" : name;
    select.appendChild(option);
  });

  function render(name) {
    active = name;
    label.textContent = (name === "其他工具或无法原生安装时" ? "通用" : name) + " 安装提示词";
    lines.replaceChildren();
    (prompts[name] || "").split("\n").forEach(line => {
      const item = document.createElement("li");
      const text = document.createElement("span");
      text.textContent = line || " ";
      item.appendChild(text);
      lines.appendChild(item);
    });
    clearTimeout(resetTimer);
    status.textContent = "";
  }

  function choose(tab, focus) {
    tabs.forEach(item => {
      const selected = item === tab;
      item.setAttribute("aria-selected", String(selected));
      item.tabIndex = selected ? 0 : -1;
    });
    panel.setAttribute("aria-labelledby", tab.id);
    const other = tab.dataset.tool === "other";
    picker.hidden = !other;
    render(other ? select.value : tab.dataset.tool);
    if (focus) tab.focus();
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => choose(tab, false));
    tab.addEventListener("keydown", event => {
      let next;
      if (event.key === "ArrowRight") next = (index + 1) % tabs.length;
      else if (event.key === "ArrowLeft") next = (index + tabs.length - 1) % tabs.length;
      else if (event.key === "Home") next = 0;
      else if (event.key === "End") next = tabs.length - 1;
      else return;
      event.preventDefault();
      choose(tabs[next], true);
    });
  });
  select.addEventListener("change", () => render(select.value));

  function fallbackCopy(value) {
    const field = document.createElement("textarea");
    field.value = value;
    field.setAttribute("readonly", "");
    field.style.position = "fixed";
    field.style.opacity = "0";
    document.body.appendChild(field);
    field.select();
    let success = false;
    try { success = document.execCommand("copy"); } finally { field.remove(); }
    copy.focus();
    return success;
  }

  copy.addEventListener("click", async () => {
    const value = prompts[active];
    if (!value) return;
    let success = false;
    try {
      if (!navigator.clipboard || !navigator.clipboard.writeText) throw new Error("Clipboard unavailable");
      await navigator.clipboard.writeText(value);
      success = true;
    } catch (_) {
      try { success = fallbackCopy(value); } catch (_) { success = false; }
    }
    status.textContent = success ? "已复制提示词" : "复制失败，请选中上方文字手动复制。";
    clearTimeout(resetTimer);
    resetTimer = setTimeout(() => { status.textContent = ""; }, 4500);
  });
  choose(tabs[0], false);
})();
