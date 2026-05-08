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
function illustration(button, draw, duration = 8000) {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  let running = !reduce.matches;
  let phase = running ? 0 : 1;
  let handle = 0, origin = 0;
  function tick(now) {
    phase = (Math.max(0, now - origin) / duration) % 1;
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
