"use strict";

// The URL carries the language so a shared demo opens in the same language.
const locale = (() => {
  const url = new URL(location.href);
  const button = document.getElementById("language");
  let chinese = /^(?:cn|zh(?:[-_]cn|[-_]hans)?)$/i.test(url.searchParams.get("lang") || "");
  const text = (en, zh) => chinese ? zh : en;
  const pairs = [];
  for (const [key, attr] of [["cn", null], ["cnLabel", "aria-label"], ["cnTitle", "title"]]) {
    const dataAttr = key.replace(/[A-Z]/g, c => "-" + c.toLowerCase());
    for (const el of document.querySelectorAll("[data-" + dataAttr + "]")) {
      const en = attr ? el.getAttribute(attr) : el.textContent;
      pairs.push(() => {
        const value = text(en, el.dataset[key]);
        if (attr) el.setAttribute(attr, value);
        else el.textContent = value;
      });
    }
  }

  function apply() {
    document.documentElement.lang = text("en", "zh-CN");
    button.textContent = text("中文", "EN");
    button.lang = text("zh-CN", "en");
    button.setAttribute("aria-label", text("切换到简体中文", "Switch to English"));
    button.title = button.getAttribute("aria-label");
    for (const update of pairs) update();
  }
  button.addEventListener("click", () => {
    chinese = !chinese;
    const link = new URL(location.href);
    link.searchParams.set("lang", text("en", "zh"));
    // Some browsers restrict replaceState when the file is opened from disk.
    try { history.replaceState(history.state, "", link.href); } catch { /* offline file */ }
    apply();
    document.dispatchEvent(new Event("languagechange"));
  });
  apply();
  return { text, get zh() { return chinese; } };
})();

// One clock for the drawing and its caption. The page's recording stays untouched.
function illustration(button, draw, duration = 8000, once = false) {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  let running = !reduce.matches;
  let phase = running ? 0 : 1;
  let handle = 0, origin = 0;
  function tick(now) {
    const elapsed = Math.max(0, now - origin) / duration;
    if (once && elapsed >= 1) return seek(1);
    phase = elapsed % 1;
    draw(phase);
    handle = requestAnimationFrame(tick);
  }
  function update() {
    cancelAnimationFrame(handle);
    const action = running ? locale.text("Pause", "暂停")
      : phase >= 1 ? locale.text("Replay", "重播") : locale.text("Play", "播放");
    button.textContent = action;
    button.setAttribute("aria-label", action + locale.text(" animation", "动画"));
    draw(phase);
    if (running && !document.hidden) {
      origin = performance.now() - phase * duration;
      handle = requestAnimationFrame(tick);
    }
  }
  function seek(fraction) {
    running = false;
    phase = Math.min(1, Math.max(0, fraction));
    update();
  }
  button.addEventListener("click", () => {
    running = !running;
    if (running && phase >= 1) phase = 0;
    update();
  });
  document.addEventListener("visibilitychange", update);
  document.addEventListener("languagechange", update);
  reduce.addEventListener("change", () => { if (reduce.matches) seek(1); });
  return {
    start(ms = duration) {
      duration = ms;
      phase = running ? 0 : 1;
      update();
    },
    seek,
    refresh: update
  };
}

// Keep ordinary links usable with the keyboard, in a new tab or as a copied URL.
(() => {
  const nav = document.querySelector(".demo-links");
  const trigger = nav.querySelector(".demo-switch");
  const list = nav.querySelector(".demo-list");
  const links = [...list.querySelectorAll("a")];
  function setOpen(open) {
    list.hidden = !open;
    trigger.setAttribute("aria-expanded", String(open));
    if (open) list.scrollTop = 0;
  }
  function updateLinks() {
    for (const a of nav.querySelectorAll("a")) {
      a.search = locale.zh ? "?lang=zh" : "";
    }
    setOpen(false);
  }
  trigger.addEventListener("click", () => setOpen(list.hidden));
  nav.addEventListener("keydown", event => {
    if (event.ctrlKey || event.metaKey || event.altKey) return;
    const key = event.key;
    // Arrow shortcuts on the recording must not run while choosing a demo.
    if (key.startsWith("Arrow")) event.stopPropagation();
    if (key === "Escape" && !list.hidden) {
      event.preventDefault();
      event.stopPropagation();
      setOpen(false);
      trigger.focus();
      return;
    }
    if (event.target === trigger && (key === "ArrowDown" || key === "ArrowUp")) {
      event.preventDefault();
      setOpen(true);
      links[key === "ArrowDown" ? 0 : links.length - 1].focus();
      return;
    }
    const i = links.indexOf(event.target);
    if (i < 0) return;
    const next = {
      ArrowDown: (i + 1) % links.length,
      ArrowUp: (i + links.length - 1) % links.length,
      Home: 0,
      End: links.length - 1
    }[key];
    if (next !== undefined) {
      event.preventDefault();
      links[next].focus();
    }
  });
  function dismiss(event) {
    if (!list.hidden && !nav.contains(event.target)) setOpen(false);
  }
  document.addEventListener("click", dismiss);
  document.addEventListener("focusin", dismiss);
  document.addEventListener("languagechange", updateLinks);
  window.addEventListener("pageshow", updateLinks);
  updateLinks();
})();
