/* Rhea Gupta, Redesign (v2).
   Proposed-edits toggle, theme filter, image viewer, pinned chapter text, [ and ] for previous and
   next project, and on the home page the alphabet storm: the name's tail breaks into a drift of
   letters taken from the work. Motion is condense and dissolve only, and instant under reduced motion. */
(() => {
  "use strict";
  const root = document.documentElement;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $ = (s, el = document) => el.querySelector(s);
  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const debounce = (fn, ms) => { let t; return () => { clearTimeout(t); t = setTimeout(fn, ms); }; };
  const lb = $(".lightbox");

  /* ---------- proposed edits: shown, or the cut words fall away ---------- */
  const editsBtn = $(".edits-btn");
  if (editsBtn) {
    let busy = false;
    const sync = () => editsBtn.setAttribute("aria-pressed", String(!root.classList.contains("edits-off")));
    const save = (v) => { try { localStorage.setItem("rg-edits", v); } catch (e) { /* private mode */ } };
    sync();
    editsBtn.addEventListener("click", () => {
      if (busy) return;
      if (root.classList.contains("edits-off")) {
        root.classList.remove("edits-off");
        sync();
        save("on");
        return;
      }
      save("off");
      editsBtn.setAttribute("aria-pressed", "false");
      const seen = $$("del.ed").filter((d) => {
        const r = d.getBoundingClientRect();
        return r.width > 0 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
      });
      if (reduce || !seen.length || typeof Element.prototype.animate !== "function") {
        root.classList.add("edits-off");
        return;
      }
      busy = true;
      const texts = seen.map((d) => d.textContent);
      const falls = [];
      seen.forEach((d, i) => {
        const frag = document.createDocumentFragment();
        texts[i].split(/(\s+)/).forEach((tok) => {
          if (!tok) return;
          const word = document.createElement("span");
          word.className = "w";
          (/^\s+$/.test(tok) ? [" "] : Array.from(tok)).forEach((c) => {
            const ch = document.createElement("span");
            ch.className = "ch";
            ch.textContent = c;
            word.appendChild(ch);
          });
          frag.appendChild(word);
        });
        d.textContent = "";
        d.appendChild(frag);
      });
      seen.forEach((d) => $$(".ch", d).forEach((ch) => {
        falls.push(ch.animate(
          [{ transform: "none", opacity: 1 }, { transform: "translateY(.5em)", opacity: 0 }],
          { duration: 300, delay: Math.random() * 150, easing: "cubic-bezier(.25, 1, .5, 1)", fill: "forwards" }
        ).finished);
      }));
      Promise.all(falls).catch(() => {}).then(() => {
        root.classList.add("edits-off");
        seen.forEach((d, i) => { d.textContent = texts[i]; });
        busy = false;
      });
    });
  }

  /* ---------- theme filter (home) ---------- */
  const cards = $$(".card");
  if (cards.length) {
    const status = $(".key-status");
    const clearBtn = $(".key-meta .clear");
    let theme = "";
    const label = (t) => { const el = $(`.key .tag[data-theme="${t}"] .tl`); return el ? el.textContent.trim() : t; };
    const setTheme = (t, write) => {
      theme = t;
      $$("button.tag[data-theme]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.theme === t)));
      let n = 0;
      cards.forEach((c) => {
        const hit = !t || c.dataset.themes.split(" ").includes(t);
        c.classList.toggle("is-dim", !hit);
        if (hit) n++;
      });
      if (status) status.textContent = t ? `${n} of ${cards.length} projects: ${label(t)}` : "Filter the work by theme.";
      if (clearBtn) clearBtn.hidden = !t;
      if (write) {
        try {
          const u = new URL(location.href);
          if (t) u.searchParams.set("theme", t); else u.searchParams.delete("theme");
          history.replaceState(history.state, "", u);
        } catch (e) { /* file:// or sandboxed */ }
      }
    };
    document.addEventListener("click", (e) => {
      const b = e.target.closest("button.tag[data-theme]");
      if (b) setTheme(b.dataset.theme === theme ? "" : b.dataset.theme, true);
    });
    if (clearBtn) clearBtn.addEventListener("click", () => {
      setTheme("", true);
      const first = $(".key .tag");
      if (first) first.focus();
    });
    let q = null;
    try { q = new URLSearchParams(location.search).get("theme"); } catch (e) { /* ignore */ }
    if (q && window.CSS && CSS.escape && $(`.key .tag[data-theme="${CSS.escape(q)}"]`)) setTheme(q, false);
  }

  /* ---------- image viewer (projects) ---------- */
  const zoom = $$("main img[data-zoom]");
  if (lb && zoom.length) {
    const mat = $(".mat", lb);
    const count = $(".lb-count", lb);
    const prev = $(".lb-prev", lb), next = $(".lb-next", lb), close = $(".lb-close", lb);
    const big = new Image();
    big.decoding = "async";
    mat.appendChild(big);
    let cap = $("figcaption", lb), at = 0, opener = null;
    if (zoom.length < 2) prev.hidden = next.hidden = true;

    const captionFor = (img) => {
      const fig = img.closest("figure");
      const own = fig && fig.querySelector(":scope > figcaption");
      if (own && own.classList.contains("star")) {
        const c = document.createElement("figcaption");
        const note = $(".gallery-note");
        if (note) c.innerHTML = note.innerHTML;
        return c;
      }
      if (own && own.textContent.trim()) return own.cloneNode(true);
      const wrap = fig && fig.parentElement && fig.parentElement.closest("figure.rowwrap");
      const group = wrap && wrap.querySelector(":scope > figcaption");
      return group ? group.cloneNode(true) : document.createElement("figcaption");
    };
    const show = (i) => {
      at = (i + zoom.length) % zoom.length;
      const src = zoom[at];
      big.src = src.currentSrc || src.src;
      big.alt = src.alt;
      const c = captionFor(src);
      c.hidden = !c.textContent.trim();
      cap.replaceWith(c);
      cap = c;
      count.textContent = `${at + 1} / ${zoom.length}`;
    };
    const open = (i) => {
      opener = document.activeElement;
      show(i);
      lb.hidden = false;
      document.body.style.overflow = "hidden";
      close.focus();
    };
    const shut = () => {
      lb.hidden = true;
      document.body.style.overflow = "";
      if (opener && opener.focus) opener.focus();
    };

    zoom.forEach((img, i) => {
      img.tabIndex = 0;
      img.setAttribute("role", "button");
      img.setAttribute("aria-haspopup", "dialog");
      img.addEventListener("click", () => open(i));
      img.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(i); }
      });
    });
    prev.addEventListener("click", () => show(at - 1));
    next.addEventListener("click", () => show(at + 1));
    close.addEventListener("click", shut);
    lb.addEventListener("click", (e) => {
      const t = e.target;
      if (t === lb || t === big || t === mat || t.classList.contains("lb-fig")) shut();
    });
    document.addEventListener("keydown", (e) => {
      if (lb.hidden) return;
      if (e.key === "Escape") { e.preventDefault(); shut(); }
      else if (e.key === "ArrowLeft") { e.preventDefault(); show(at - 1); }
      else if (e.key === "ArrowRight") { e.preventDefault(); show(at + 1); }
      else if (e.key === "Tab") {
        const f = [prev, next, close].filter((b) => !b.hidden);
        const k = f.indexOf(document.activeElement);
        e.preventDefault();
        f[(k + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
      }
    });
  }

  /* ---------- chapter text stays pinned beside its images, unless it is taller than the window ---------- */
  const pins = $$(".split-ch .ch-text, .gallery-ch .ch-text");
  if (pins.length) {
    const pin = () => pins.forEach((el) => el.classList.toggle("no-pin", el.offsetHeight > innerHeight - 64));
    pin();
    addEventListener("resize", debounce(pin, 150));
    addEventListener("load", pin);
  }

  /* ---------- [ and ] for previous and next project ---------- */
  const pn = { "[": $('.pn a[rel="prev"]'), "]": $('.pn a[rel="next"]') };
  if (pn["["] || pn["]"]) {
    document.addEventListener("keydown", (e) => {
      const a = pn[e.key];
      if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.altKey) return;
      if (lb && !lb.hidden) return;
      const t = e.target;
      if (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName)) return;
      location.href = a.href;
    });
  }

  /* ---------- the alphabet storm (home) ---------- */
  // The name's last letter comes apart: small letters bite its outer edge and it streams off as a drift of
  // letters taken from the work, largest and densest at the letter, wearing down to dust as it rises toward the tools.
  const hero = $(".hero"), nameT = $(".name-t"), storm = $(".storm");
  if (hero && nameT && storm && storm.getContext) {
    const ctx = storm.getContext("2d");
    let strip;
    try { strip = new RegExp("[^\\p{L}\\p{N}]+", "gu"); } catch (e) { strip = /[^A-Za-z0-9]+/g; }
    const letters = Array.from((storm.dataset.words || "").replace(strip, ""));
    let parts = [], W = 0, H = 0, dpr = 1, raf = 0;

    const mulberry32 = (a) => () => {
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };

    // the name's last visible character and its box, in viewport coordinates
    const lastGlyph = () => {
      const tn = Array.from(nameT.childNodes).reverse().find((n) => n.nodeType === 3 && n.textContent.trim());
      if (!tn) return null;
      const end = tn.textContent.replace(/\s+$/, "").length;
      const rg = document.createRange();
      rg.setStart(tn, end - 1);
      rg.setEnd(tn, end);
      const r = rg.getBoundingClientRect();
      return r.width ? { r, ch: tn.textContent[end - 1] } : null;
    };

    // where that letter's ink ends on each pixel row, so the grain and the drift leave from its real outline
    const outline = () => {
      const g0 = lastGlyph();
      if (!g0) return null;
      let bl = $(".bl", nameT);
      if (!bl) {
        bl = document.createElement("span");
        bl.className = "bl";
        nameT.appendChild(bl);
      }
      const cs = getComputedStyle(nameT);
      const fs = parseFloat(cs.fontSize), family = cs.fontFamily;
      const base = bl.getBoundingClientRect().bottom, top = Math.floor(base - fs);
      const w = Math.ceil(g0.r.width + fs * 0.25), h = Math.ceil(fs * 1.2);
      const c = document.createElement("canvas");
      c.width = w;
      c.height = h;
      const g = c.getContext("2d", { willReadFrequently: true });
      g.font = `${cs.fontWeight} ${fs}px ${family}`;
      g.fillText(cs.textTransform === "uppercase" ? g0.ch.toUpperCase() : g0.ch, 0, base - top);
      const capH = g.measureText("H").actualBoundingBoxAscent || fs * 0.7;
      const px = g.getImageData(0, 0, w, h).data;
      const xr = new Float32Array(h).fill(NaN);
      for (let y = 0; y < h; y++) {
        for (let x = w - 1; x >= 0; x--) {
          if (px[(y * w + x) * 4 + 3] > 127) { xr[y] = g0.r.left + x + 1; break; }
        }
      }
      return { top, xr, base, fs, family, capH };
    };

    // small letters bite into the letter from its outer edge, most at the contour, so it wears into type,
    // never into pixels; the rest of the name stays whole and legible
    const erode = (o) => {
      const w = nameT.offsetWidth, h = nameT.offsetHeight;
      if (!w || !h || !letters.length) return;
      const nr = nameT.getBoundingClientRect();
      const R = mulberry32(11);
      const d = Math.min(2, devicePixelRatio || 1), cell = 4, band = o.fs * 0.16;
      const c = document.createElement("canvas");
      c.width = Math.round(w * d);
      c.height = Math.round(h * d);
      const g = c.getContext("2d");
      g.fillStyle = "#fff";
      g.fillRect(0, 0, c.width, c.height);
      g.globalCompositeOperation = "destination-out";
      g.textAlign = "center";
      g.textBaseline = "middle";
      for (let y = 0; y < h; y += cell) {
        const e = o.xr[Math.round(nr.top + y + cell / 2 - o.top)] - nr.left;
        if (!(e > band)) continue;
        for (let x = Math.floor((e - band) / cell) * cell; x < e; x += cell) {
          const f = Math.min(1, Math.max(0, (x + cell / 2 - e + band) / band));
          if (R() >= 0.9 * Math.pow(f, 1.4)) continue;
          const r = (R() * 2 - 1) * 0.61, cr = Math.cos(r) * d, sr = Math.sin(r) * d;
          g.setTransform(cr, sr, -sr, cr, (x + cell * R()) * d, (y + cell * R()) * d);
          g.font = `900 ${(3 + 3 * R() + 2 * f).toFixed(1)}px ${o.family}`;
          g.fillText(letters[Math.floor(R() * letters.length)].toUpperCase(), 0, 0);
        }
      }
      g.setTransform(1, 0, 0, 1, 0, 0);
      const url = `url(${c.toDataURL()})`;
      nameT.style.webkitMaskImage = url;
      nameT.style.maskImage = url;
    };

    const layout = (o) => {
      const R = mulberry32(7);
      const gauss = () => Math.sqrt(-2 * Math.log(1 - R())) * Math.cos(2 * Math.PI * R());
      dpr = Math.min(2, devicePixelRatio || 1);
      const hr = hero.getBoundingClientRect(), nr = nameT.getBoundingClientRect();
      const capH = o.capH, base = o.base - hr.top, capC = base - capH / 2, capR = capH / o.fs;
      const tools = $(".tools", hero);
      const x1 = (tools ? tools.getBoundingClientRect().left : hr.right) - hr.left - 32;
      const rows = [];
      for (let y = Math.ceil(base - capH); y <= base; y++) {
        const e = o.xr[Math.round(y + hr.top - o.top)] - hr.left;
        if (e > 0) rows.push([y, e]);
      }
      W = Math.round(hr.width);
      H = Math.ceil(base + 48);
      storm.width = Math.round(W * dpr);
      storm.height = Math.round(H * dpr);
      storm.style.width = `${W}px`;
      storm.style.height = `${H}px`;
      parts = [];
      if (!rows.length || !letters.length) return;
      const cs = getComputedStyle(root);
      const ink = cs.getPropertyValue("--ink").trim();
      const ink2 = cs.getPropertyValue("--ink-2").trim();
      const rain = cs.getPropertyValue("--rain").trim();
      // the drift scales with the name, and always stops short of the tools
      const L = Math.max(60, Math.min(x1 - Math.max(...rows.map((r) => r[1])), nr.width * 0.75));
      const N = Math.round(Math.min(1300, Math.max(520, L * 2.2)));
      const lam = 3.2, cut = 1 - Math.exp(-lam);
      for (let i = 0; i < N; i++) {
        const u = -Math.log(1 - R() * cut) / lam; // 0 at the letter, 1 at the far end; most letters stay close
        const [y0, e0] = rows[Math.floor(R() * rows.length)];
        let s = Math.max(3, 6.5 - 3 * u + 1.5 * R());
        if (u < 0.5 && R() < 0.07) s += 2 + 1.5 * R();
        s = Math.round(s * 2) / 2;
        const lo = s * 0.75 + 1, hi = H - s * 0.75 - 1, xm = x1 - s;
        const fold = (v) => Math.min(hi, Math.max(lo, v < lo ? 2 * lo - v : v > hi ? 2 * hi - v : v));
        // the first letters start inside the bitten edge, so the drift visibly leaves through it
        const x0 = u < 0.15 ? e0 - o.fs * 0.16 * R() : e0 - 4 * R();
        const x = Math.min(xm, x0 + u * L + gauss() * 1.5);
        const y = fold(capC + (y0 - capC) * (1 - 0.3 * u) - capH * 0.8 * u - Math.abs(gauss()) * capH * 0.08 * u
          + gauss() * capH * (0.015 + 0.11 * u));
        const r = (R() * 2 - 1) * (0.1 + 0.7 * u);
        const raw = letters[Math.floor(R() * letters.length)];
        parts.push({
          ch: R() < 0.55 ? raw.toUpperCase() : raw.toLowerCase(),
          font: `${u < 0.18 ? 900 : u < 0.55 ? 700 : 500} ${s}px ${o.family}`,
          color: u < 0.4 ? ink : u < 0.75 ? ink2 : rain,
          a: 1 - 0.3 * u,
          x, y, r,
          off: (s * capR) / 2,
          // condense: each letter arrives from further out in the drift and settles into place
          sx: Math.min(xm, x + (x1 - x) * (0.2 + 0.5 * R())),
          sy: fold(y + (R() * 2 - 1) * capH * 0.5),
          sr: r * 3 + (R() * 2 - 1) * 0.6,
          delay: R() * 220,
          dur: 760 + 220 * R(),
        });
      }
      // grouped by face and colour so each frame switches fonts a few dozen times, not hundreds
      const key = (p) => `${p.font}|${p.color}`;
      parts.sort((p, q) => (key(p) < key(q) ? -1 : key(p) > key(q) ? 1 : 0));
    };

    const paint = (el) => {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, storm.width, storm.height);
      ctx.textAlign = "center";
      ctx.textBaseline = "alphabetic";
      let font = "", fill = "";
      for (const p of parts) {
        let k = 1;
        if (el != null) {
          const e = (el - p.delay) / p.dur;
          if (e <= 0) continue;
          k = e >= 1 ? 1 : 1 - Math.pow(1 - e, 4);
        }
        if (p.font !== font) ctx.font = font = p.font;
        if (p.color !== fill) ctx.fillStyle = fill = p.color;
        ctx.globalAlpha = p.a * Math.min(1, k * 2);
        const r = p.sr + (p.r - p.sr) * k, c = Math.cos(r) * dpr, s = Math.sin(r) * dpr;
        ctx.setTransform(c, s, -s, c, (p.sx + (p.x - p.sx) * k) * dpr, (p.sy + (p.y - p.sy) * k) * dpr);
        ctx.fillText(p.ch, 0, p.off);
      }
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.globalAlpha = 1;
    };

    const run = () => {
      cancelAnimationFrame(raf);
      if (reduce) { paint(null); return; }
      let t0 = 0;
      const tick = (ts) => {
        if (!t0) t0 = ts;
        const el = ts - t0;
        if (el >= 1200) { paint(null); return; }
        paint(el);
        raf = requestAnimationFrame(tick);
      };
      raf = requestAnimationFrame(tick);
    };

    const draw = (animate) => {
      cancelAnimationFrame(raf);
      const o = outline();
      if (!o) return;
      erode(o);
      layout(o);
      if (animate) run();
      else paint(null);
    };
    const fontsReady = document.fonts
      ? Promise.all(["900", "700", "500"].map((w) => document.fonts.load(`${w} 40px Switzer`))).then(() => document.fonts.ready)
      : Promise.resolve();
    fontsReady.catch(() => {}).then(() => draw(true));
    addEventListener("resize", debounce(() => draw(false), 150));
  }
})();
