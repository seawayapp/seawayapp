// German read-aloud for the reading notes (de-DE-ConradNeural, made by make_de_audio.py).
// deAudio.button(text) → a 🔊 button for that German text. The mp3 name is a hash of the text itself,
// so notes can be added, moved or shuffled freely; after changing German text, run make_de_audio.py again.
(() => {
  "use strict";
  const BASE = new URL("audio/de/", document.currentScript.src).href;
  // <br> and line breaks count as a space, tags are dropped (make_de_audio.py does exactly the same)
  const plain = (s) => String(s || "").replace(/<br\s*\/?>/gi, " ").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
  function fnv(bytes, h) {
    for (const b of bytes) h = Math.imul(h ^ b, 0x01000193);
    return (h >>> 0).toString(16).padStart(8, "0");
  }
  const src = (s) => {
    const b = new TextEncoder().encode(plain(s));
    return BASE + fnv(b, 0x811c9dc5) + fnv(b, 0x9747b28c) + ".mp3";
  };
  const button = (s) => plain(s)
    ? ` <button type="button" class="de-play" data-src="${src(s)}" title="Deutsch vorlesen · 读德语" aria-label="Deutsch vorlesen">🔊</button>` : "";

  const audio = new Audio();
  let cur = null;
  function stop() {
    audio.pause();
    if (cur) cur.classList.remove("on");
    cur = null;
  }
  function toggle(btn) {
    const same = cur === btn;
    stop();
    if (same) return;
    cur = btn; btn.classList.add("on");
    audio.src = btn.dataset.src;
    audio.play().catch((e) => { if (e.name !== "AbortError" && cur === btn) { btn.classList.add("missing"); btn.title = "No audio yet: run make_de_audio.py"; stop(); } });
  }
  audio.addEventListener("ended", stop);
  document.addEventListener("click", (e) => {
    const b = e.target.closest && e.target.closest(".de-play");
    if (b) { e.preventDefault(); e.stopPropagation(); toggle(b); }
  }, true);

  const st = document.createElement("style");
  st.textContent = `
    .de-play { display: inline-flex; align-items: center; justify-content: center; vertical-align: middle; width: 36px; height: 36px; margin: 0 0 0 4px; padding: 0;
      border: 0; border-radius: 50%; background: rgba(176,122,42,.16); font-size: 17px; line-height: 1; font-style: normal; cursor: pointer; touch-action: manipulation; }
    .de-play:hover { background: rgba(176,122,42,.3); }
    .de-play.on { background: #b07a2a; }
    .de-play.missing { opacity: .35; }
    @media print { .de-play { display: none !important; } }`;
  document.head.appendChild(st);

  window.deAudio = { button, src, stop, plain };
})();
