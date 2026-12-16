/* Grid editor for the Original. Local preview only: python3 serve.py adds this file to pages as it serves
   them, so the built site never loads it. Press E (or "Edit grid"), then drag a block along the 12 columns
   or up and down, drag its edges to resize it, or nudge it with the arrow keys. Blocks in a row sit side by
   side whenever their columns don't overlap. Drag a block on up past where it stops and, if the row above has
   room in its columns, letting go joins that row ("Own row" takes it back out). Every change is written to
   layout.json and the Original is rebuilt, so the pages on disk always match what you see. */
(() => {
  const page = document.body.dataset.page;
  const run = document.querySelector('.run');
  const sheet = document.querySelector('.sheet');
  if (!page || !run || !sheet) return;

  const MIN_W = 901;                          // overrides apply from 901px; narrower windows keep the stacked layout
  const STEP = 8;                             // vertical offsets snap to 8px
  const GAP = 20;                             // a block stays at least one gutter below whatever sits above it
  const JOIN = 40;                            // drag this far past that limit, into the row above, to join it
  const FREE = '.ed-ui, .run, .vswitch, .pn'; // still clickable while editing: the editor and the page navigation
  const NAMES = {
    name: 'Name', statement: 'Statement', portrait: 'Portrait', 'index-label': 'Index label',
    'index-list': 'Index list', preview: 'Preview', 'about-label': 'About label', 'about-body': 'About',
    'about-contact': 'Contact', title: 'Title', lede: 'Lede', facts: 'Facts',
  };

  let L = {};                                 // this page's overrides: {key: {col: '3 / 11', mt: 24, role: 'below', join: true}}
  let on = false, sel = null, drag = null, raf = 0, msgTimer = 0, chain = Promise.resolve(), capBy = null, joinEl = null;
  const bursts = {};

  const make = (tag, cls, parent, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    if (parent) parent.appendChild(n);
    return n;
  };
  const px = (v) => parseFloat(v) || 0;
  const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
  const keyed = () => [...document.querySelectorAll('[data-k]')];
  const find = (k) => document.querySelector(`[data-k="${k}"]`);
  const cur = (k) => ({ col: (L[k] && L[k].col) || null, mt: (L[k] && L[k].mt) || 0 });
  const remember = (k, v) => { try { if (v) sessionStorage.setItem(k, v); else sessionStorage.removeItem(k); } catch (_) { /* storage off */ } };
  const recall = (k) => { try { return sessionStorage.getItem(k); } catch (_) { return null; } };
  // undo lasts through reloads in this tab, since joining a row reloads the page
  const UNDO = `ed-undo:${page}`;
  let undo = [];
  try { const u = JSON.parse(recall(UNDO) || '[]'); if (Array.isArray(u)) undo = u; } catch (_) { /* start fresh */ }
  const keep = () => { undo = undo.slice(-40); remember(UNDO, undo.length ? JSON.stringify(undo) : ''); };

  // ---------- what the editor draws ----------
  const ui = make('div', 'ed-ui', document.body);
  const cols = make('div', 'ed-cols', ui);
  for (let i = 1; i <= 12; i++) make('i', '', cols, String(i));
  const frame = make('div', 'ed-frame', ui);
  make('b', 'ed-h ed-hl', frame).title = 'Drag to move the left edge';
  make('b', 'ed-h ed-hr', frame).title = 'Drag to move the right edge';
  const tag = make('div', 'ed-tag', ui);
  const tagName = make('b', '', tag);
  const tagPos = make('span', '', tag);
  const tagNote = make('span', 'ed-note', tag);
  const roleBtn = make('button', '', tag);
  const ownBtn = make('button', '', tag, 'Own row');
  ownBtn.title = 'Take this back out of the row above it joined';
  const resetBtn = make('button', '', tag, 'Reset');
  resetBtn.title = 'Put this block back where the build places it';
  const bar = make('div', 'ed-bar', ui);
  const info = make('span', 'ed-info', bar);
  const msg = make('span', 'ed-msg', bar);
  const resetPage = make('button', '', bar, 'Reset page');
  const toggle = make('button', 'ed-toggle', bar);
  const toggleLabel = make('span', '', toggle);
  make('kbd', '', toggle, 'E');
  [roleBtn, ownBtn, resetBtn, resetPage, toggle].forEach((b) => { b.type = 'button'; });

  // ---------- overrides: drawn live here, baked into the pages by build.py ----------
  const baked = document.getElementById('layout');
  const live = make('style', '', document.head);
  live.id = 'layout-live';
  const render = () => {
    const rules = Object.keys(L).sort().map((k) => {
      const o = L[k], d = [];
      if (o.col) d.push(`grid-column:${o.col}!important`, 'max-width:none!important');
      if (o.mt) d.push(`margin-top:${o.mt}px!important`);
      return d.length ? `[data-k="${k}"]{${d.join(';')}}` : '';
    }).join('');
    live.textContent = rules ? `@media (min-width:${MIN_W}px){${rules}}` : '';
    if (baked) baked.media = 'not all';
  };

  // ---------- the 12 columns ----------
  // lines of the grid a block sits in; .u is a subgrid, so its gutter comes from the chapter around it
  const grid = (b) => {
    const p = b.parentElement, r = p.getBoundingClientRect(), cs = getComputedStyle(p);
    const left = r.left + px(cs.borderLeftWidth) + px(cs.paddingLeft);
    const width = r.width - px(cs.borderLeftWidth) - px(cs.borderRightWidth) - px(cs.paddingLeft) - px(cs.paddingRight);
    let gap = NaN;
    for (let n = p; n && Number.isNaN(gap); n = n.parentElement) gap = parseFloat(getComputedStyle(n).columnGap);
    gap = gap || 0;
    const pitch = (width - 11 * gap) / 12 + gap;
    return {
      pitch,
      xs: (i) => left + (i - 1) * pitch,                                  // left edge of column i
      xe: (j) => left + (j - 1) * pitch - gap,                            // grid line j, the right edge of column j - 1
      ns: (x) => clamp(Math.round((x - left) / pitch) + 1, 1, 12),        // nearest left edge
      ne: (x) => clamp(Math.round((x - left + gap) / pitch) + 1, 2, 13),  // nearest right edge
    };
  };
  // the block's grid lines [start, end)
  const span = (b) => {
    const cs = getComputedStyle(b);
    const line = (v) => { const n = parseInt(v, 10); return n < 0 ? 14 + n : n; };
    let s = line(cs.gridColumnStart), e = cs.gridColumnEnd;
    const m = /^span (\d+)$/.exec(e);
    e = m ? s + Number(m[1]) : line(e);
    if (!(s >= 1 && e > s && e <= 13)) {
      const g = grid(b), r = b.getBoundingClientRect();
      s = g.ns(r.left);
      e = Math.max(g.ne(r.right), s + 1);
    }
    return [s, e];
  };
  // where the build puts it, before any override
  const natural = (b) => {
    const o = L[b.dataset.k];
    if (!o || !o.col) return span(b);
    const c = o.col;
    delete o.col; render();
    const r = span(b);
    o.col = c; render();
    return r;
  };
  // the highest a block may go: one gutter under everything wholly above its own spot, so blocks never overlap.
  // Also returns the block that sets that limit.
  const ceiling = (b, top0) => {
    let y = sheet.getBoundingClientRect().top + run.offsetHeight, by = null;
    for (const o of keyed()) {
      if (o === b || o.contains(b) || b.contains(o) || getComputedStyle(o).position === 'sticky') continue;
      const r = o.getBoundingClientRect();
      if (r.height && r.bottom <= top0 + 1 && r.bottom > y) { y = r.bottom; by = o; }
    }
    return [y + GAP, by];
  };
  // set columns and offset, keep the block clear of what's above it, redraw; returns the offset used.
  // If the limit above held it back, capBy is the block that did.
  const apply = (b, s, e, mt, nat) => {
    const k = b.dataset.k, o = (L[k] = L[k] || {});
    if (s === nat[0] && e === nat[1]) delete o.col; else o.col = `${s} / ${e}`;
    o.mt = mt;
    render();
    capBy = null;
    if (getComputedStyle(b).position !== 'sticky') {
      const top0 = b.getBoundingClientRect().top - px(getComputedStyle(b).marginTop);
      const [y, by] = ceiling(b, top0), lim = Math.min(0, Math.ceil((y - top0) / STEP) * STEP);
      if (mt < lim) { mt = lim; capBy = by; }
    }
    o.mt = clamp(mt, -800, 1600);
    if (!o.mt) delete o.mt;
    if (!Object.keys(o).length) delete L[k];
    render();
    schedule();
    return o.mt || 0;
  };

  // ---------- saving ----------
  const say = (text, err) => {
    msg.textContent = text;
    msg.hidden = !on || !text;
    msg.classList.toggle('err', !!err);
    clearTimeout(msgTimer);
    if (text && !err && text !== 'Saving…') msgTimer = setTimeout(() => say(''), 2400);
  };
  const load = () => fetch('/layout.json', { cache: 'no-store' })
    .then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then((all) => { L = (all && all[page]) || {}; render(); schedule(); return true; })
    .catch(() => { say('Could not read layout.json', true); return false; });
  // one save at a time, in order, so the last change always wins
  const save = (body) => (chain = chain.then(() => {
    say('Saving…');
    return fetch('/__edit/save', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(Object.assign({ page }, body)),
    })
      .then((r) => r.json().then((j) => {
        if (!r.ok || !j.ok) throw new Error(j.error || r.status);
        say('Saved');
        return true;
      }))
      .catch((err) => load().then((read) => {
        say(read ? `Not saved (${err.message}). Is python3 serve.py still running?`
          : `Not saved: nothing answers at ${location.host}. Run python3 serve.py, then open http://127.0.0.1:8765`, true);
        return false;
      }));
  }));
  const saveAll = (steps) => steps.reduce((p, x) => p.then((ok) => ok && save(x)), Promise.resolve(true));
  const commit = (b, prev) => {
    const k = b.dataset.k, now = cur(k);
    if (now.col === prev.col && now.mt === prev.mt) return;
    undo.push({ k, prev });
    keep();
    save({ key: k, col: now.col, mt: now.mt });
  };
  const flush = (k) => {
    const t = bursts[k];
    if (!t) return;
    clearTimeout(t.timer);
    delete bursts[k];
    commit(t.b, t.prev);
  };
  const flushAll = () => Object.keys(bursts).forEach(flush);
  const undoLast = () => {
    flushAll();
    const u = undo.pop();
    keep();
    if (!u) { say('Nothing to undo'); return; }
    if (u.join) {
      // a join or an "Own row": the block goes back to where it was and the rows to how they were, then the page rebuilds
      const steps = u.k ? [{ key: u.k, col: u.prev.col, mt: u.prev.mt }] : [];
      if (u.k === u.join) steps[0].join = u.to; else steps.push({ key: u.join, join: u.to });
      saveAll(steps).then((ok) => { if (ok) { remember('ed-sel', u.k || u.sel || u.join); location.reload(); } });
      return;
    }
    const o = (L[u.k] = L[u.k] || {});
    if (u.prev.col) o.col = u.prev.col; else delete o.col;
    if (u.prev.mt) o.mt = u.prev.mt; else delete o.mt;
    if (!Object.keys(o).length) delete L[u.k];
    render();
    sel = find(u.k) || sel;
    schedule();
    save({ key: u.k, col: u.prev.col, mt: u.prev.mt });
  };

  // ---------- the selected block: frame, handles, label ----------
  const label = (b) => {
    const k = b.dataset.k, n = b.querySelectorAll('img:not(.ic)').length;
    if (k.startsWith('t:')) return 'Text';
    if (k.startsWith('h:')) return 'Heading';
    if (k.startsWith('c:')) return 'Card';
    if (k.startsWith('sp:')) return k.endsWith(':text') ? 'Project text' : 'Project images';
    if (k.startsWith('b:')) return n > 1 ? 'Images beside text' : 'Image beside text';
    if (k.startsWith('i:legend')) return 'Legend';
    if (k.startsWith('i:')) return b.closest('.gallery') ? 'Photo row' : n > 1 ? 'Images' : 'Image';
    return NAMES[k] || k;
  };
  const ctx = document.createElement('canvas').getContext('2d');
  const SAMPLE = 'The thread between perception, light, language and making runs through these projects.';
  const perLine = (b) => {
    const t = b.querySelector('p, li, dd') || b, cs = getComputedStyle(t);
    ctx.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    return Math.round(t.getBoundingClientRect().width / (ctx.measureText(SAMPLE).width / SAMPLE.length));
  };
  // what the columns can't show by themselves: line length for text, and images that won't grow any bigger
  const note = (b, areaW) => {
    if (/^t:|^(lede|statement)$/.test(b.dataset.k)) {
      const n = perLine(b);
      return n ? `~${n} characters a line${n > 80 ? ', long' : n < 36 ? ', short' : ''}` : '';
    }
    const ims = b.querySelectorAll('img:not(.ic)');
    if (ims.length !== 1) return '';
    const r = ims[0].getBoundingClientRect();
    if (!r.width || r.width >= areaW - 2) return '';
    const mh = px(getComputedStyle(ims[0]).maxHeight);
    return mh && r.height >= mh - 2 ? 'image at its height limit' : 'image at full size, never enlarged';
  };
  const place = () => {
    raf = 0;
    const wide = innerWidth >= MIN_W;
    cols.hidden = !(on && wide);
    [...cols.children].forEach((c) => c.classList.remove('on'));
    if (on) {
      if (wide) {
        const r = run.getBoundingClientRect(), gap = px(getComputedStyle(run).columnGap);
        Object.assign(cols.style, { left: `${r.left}px`, width: `${r.width}px`, columnGap: `${gap}px` });
        info.textContent = `12 columns of ${Math.round((r.width - 11 * gap) / 12)}px · ${gap}px gutters · ${Math.round(px(getComputedStyle(sheet).paddingLeft))}px margins`;
      } else {
        info.textContent = 'Grid edits are for desktop: widen the window past 900px';
      }
    }
    const show = on && wide && !!sel && sel.isConnected;
    frame.hidden = tag.hidden = !show;
    if (!show) return;
    const g = grid(sel), [s, e] = span(sel), r = sel.getBoundingClientRect(), x0 = g.xs(s), x1 = g.xe(e);
    Object.assign(frame.style, { left: `${x0}px`, top: `${r.top}px`, width: `${x1 - x0}px`, height: `${Math.max(r.height, 8)}px` });
    const vt = Math.max(r.top, 0), vb = Math.min(r.bottom, innerHeight);
    frame.style.setProperty('--grip', `${vb > vt ? (vt + vb) / 2 - r.top : r.height / 2}px`);
    for (let i = s; i < e; i++) cols.children[i - 1].classList.add('on');
    const k = sel.dataset.k, mt = cur(k).mt, items = (sel.dataset.items || '').split(' ').filter(Boolean);
    tagName.textContent = label(sel);
    tagPos.textContent = `columns ${s}–${e - 1} · ${e - s} wide${mt ? ` · ${mt > 0 ? '↓' : '↑'} ${Math.abs(mt)}px` : ''}`;
    tagNote.textContent = drag && drag.b === sel && drag.hint ? drag.hint : note(sel, x1 - x0);
    roleBtn.hidden = !sel.dataset.role;
    roleBtn.textContent = sel.dataset.role === 'beside' ? 'Under text' : 'Beside text';
    roleBtn.title = sel.dataset.role === 'beside' ? 'Stack these images under their text' : 'Put this beside its text';
    ownBtn.hidden = !sel.dataset.joined;
    resetBtn.disabled = ![k, ...items].some((x) => L[x]);
    const tw = tag.offsetWidth, th = tag.offsetHeight, head = run.getBoundingClientRect().bottom;
    let top = r.top - th - 8;
    if (top < head + 4) top = Math.min(Math.max(r.top, head) + 8, innerHeight - th - 76);
    Object.assign(tag.style, { left: `${clamp(x0, 8, innerWidth - tw - 8)}px`, top: `${top}px` });
  };
  const schedule = () => { if (!raf) raf = requestAnimationFrame(place); };

  const setOn = (v) => {
    on = v;
    remember('ed', v ? '1' : '');
    document.documentElement.classList.toggle('ed-on', v);
    toggleLabel.textContent = v ? 'Done' : 'Edit grid';
    toggle.title = v ? 'Leave the grid editor' : 'Move and resize blocks on the grid';
    toggle.classList.toggle('on', v);
    info.hidden = resetPage.hidden = !v;
    msg.hidden = !v || !msg.textContent;
    if (!v) { flushAll(); sel = null; }
    schedule();
  };

  // ---------- dragging ----------
  const begin = (ev, b, mode) => {
    flushAll();
    const [s, e] = span(b), k = b.dataset.k;
    drag = { b, mode, s, e, nat: natural(b), mt: cur(k).mt, prev: cur(k), x: ev.clientX, y: ev.pageY, moved: false, hint: '', join: null };
    document.documentElement.classList.add(mode === 'move' ? 'ed-drag' : 'ed-resize');
  };
  const mark = (P) => {
    if (joinEl === P) return;
    if (joinEl) joinEl.classList.remove('ed-join');
    joinEl = P;
    if (P) P.classList.add('ed-join');
  };
  // dragged on up past where it stops: if the row above stopped it and has room in these columns, letting go joins it
  const offer = (d, s, e, over) => {
    const U = d.b.parentElement, P = U.previousElementSibling;
    let hint = '', target = null;
    if (over > STEP && capBy && U.matches('.u[data-head]') && P && P.matches('.u') && P.contains(capBy)) {
      const room = [...P.children].every((o) => { if (!o.dataset.k) return true; const [a, b] = span(o); return b <= s || a >= e; });
      if (!room) hint = 'The row above is full in these columns';
      else if (over < JOIN) hint = 'Keep dragging to join the row above';
      else { hint = 'Let go to join the row above'; target = P; }
    }
    d.hint = hint;
    d.join = target;
    mark(target);
  };
  // the block's row merges into the row above (build.py rows()), so it sits beside the blocks there
  const joinRow = (d) => {
    const b = d.b, k = b.dataset.k, head = b.parentElement.dataset.head, [s, e] = span(b);
    apply(b, s, e, 0, d.nat);
    const now = cur(k), steps = [{ key: k, col: now.col, mt: now.mt }];
    if (k === head) steps[0].join = true; else steps.push({ key: head, join: true });
    undo.push({ k, prev: d.prev, join: head, to: false });
    keep();
    saveAll(steps).then((ok) => { if (ok) { remember('ed-sel', k); location.reload(); } });
  };
  const end = (ev) => {
    const d = drag;
    if (!d) return;
    drag = null;
    mark(null);
    document.documentElement.classList.remove('ed-drag', 'ed-resize');
    if (!d.moved) return;
    if (d.join && ev && ev.type === 'pointerup') joinRow(d); else commit(d.b, d.prev);
    schedule();
  };
  addEventListener('pointerdown', (ev) => {
    if (!on || ev.button !== 0 || innerWidth < MIN_W) return;
    const h = ev.target.closest('.ed-h');
    if (h && sel) { ev.preventDefault(); begin(ev, sel, h.classList.contains('ed-hl') ? 'l' : 'r'); return; }
    if (ev.target.closest(FREE)) return;
    ev.preventDefault();
    sel = ev.target.closest('[data-k]');
    schedule();
    if (sel) begin(ev, sel, 'move');
  }, true);
  addEventListener('pointermove', (ev) => {
    const d = drag;
    if (!d) return;
    if (!ev.buttons) { end(); return; }
    const dx = ev.clientX - d.x, dy = ev.pageY - d.y;
    if (!d.moved && Math.abs(dx) < 4 && Math.abs(dy) < 4) return;
    d.moved = true;
    const g = grid(d.b), w = d.e - d.s;
    let s = d.s, e = d.e, mt = d.mt;
    if (d.mode === 'move') {
      // columns change at half a column; height needs 12px of travel first, so a sideways drag stays level.
      // Shift keeps to whichever direction the drag is mostly going.
      const lockY = ev.shiftKey && Math.abs(dx) > Math.abs(dy), lockX = ev.shiftKey && !lockY;
      if (!lockX) { s = clamp(d.s + Math.round(dx / g.pitch), 1, 13 - w); e = s + w; }
      const vy = Math.abs(dy) < 12 ? 0 : dy - Math.sign(dy) * 12;
      if (!lockY) mt = d.mt + Math.round(vy / STEP) * STEP;
    } else if (d.mode === 'l') {
      s = Math.min(g.ns(ev.clientX), d.e - 1);
    } else {
      e = Math.max(g.ne(ev.clientX), d.s + 1);
    }
    const used = apply(d.b, s, e, mt, d.nat);
    if (d.mode === 'move') offer(d, s, e, used - mt);
  }, true);
  addEventListener('pointerup', end, true);
  addEventListener('pointercancel', end, true);
  addEventListener('blur', end);
  // while editing, a click selects: no lightbox, no following links (the running head and switch still work)
  addEventListener('click', (ev) => {
    if (on && !ev.target.closest(FREE)) { ev.preventDefault(); ev.stopPropagation(); }
  }, true);
  addEventListener('dragstart', (ev) => { if (on) ev.preventDefault(); }, true);

  // ---------- keys ----------
  const nudge = (ds, de, dmt) => {
    const b = sel, k = b.dataset.k, [s, e] = span(b), w = e - s;
    let ns, ne;
    if (ds && de) { ns = clamp(s + ds, 1, 13 - w); ne = ns + w; } else { ns = clamp(s + ds, 1, e - 1); ne = clamp(e + de, ns + 1, 13); }
    const t = bursts[k] || (bursts[k] = { b, prev: cur(k) });
    apply(b, ns, ne, cur(k).mt + dmt, natural(b));
    clearTimeout(t.timer);
    t.timer = setTimeout(() => flush(k), 450);
  };
  addEventListener('keydown', (ev) => {
    if (ev.target.closest && ev.target.closest('input, textarea, select, [contenteditable]')) return;
    const lb = document.querySelector('.lightbox');
    if (lb && !lb.hidden) return;
    const key = ev.key, mod = ev.metaKey || ev.ctrlKey;
    if ((key === 'e' || key === 'E') && !mod && !ev.altKey) { ev.preventDefault(); setOn(!on); return; }
    if (!on) return;
    if (key === 'Escape') { ev.preventDefault(); if (sel) { sel = null; schedule(); } else setOn(false); return; }
    if (mod && (key === 'z' || key === 'Z') && !ev.shiftKey) { ev.preventDefault(); undoLast(); return; }
    if (!sel || innerWidth < MIN_W || !key.startsWith('Arrow')) return;
    ev.preventDefault();
    ev.stopPropagation();
    const h = key === 'ArrowLeft' ? -1 : key === 'ArrowRight' ? 1 : 0, v = key === 'ArrowUp' ? -1 : key === 'ArrowDown' ? 1 : 0;
    if (v) nudge(0, 0, v * (ev.shiftKey ? 40 : STEP));
    else if (ev.shiftKey) nudge(0, h, 0);   // right edge
    else if (ev.altKey) nudge(h, 0, 0);     // left edge
    else nudge(h, h, 0);                    // the whole block
  }, true);

  // ---------- buttons ----------
  toggle.addEventListener('click', () => setOn(!on));
  roleBtn.addEventListener('click', () => {
    const b = sel;
    if (!b || !b.dataset.items) return;
    flushAll();
    const keys = b.dataset.items.split(' ');
    save({ role: b.dataset.role === 'beside' ? 'below' : 'beside', keys }).then((ok) => {
      if (ok) { remember('ed-sel', keys[0]); location.reload(); }
    });
  });
  ownBtn.addEventListener('click', () => {
    const b = sel, head = b && b.dataset.joined;
    if (!head) return;
    flushAll();
    save({ key: head, join: false }).then((ok) => {
      if (!ok) return;
      undo.push({ join: head, to: true, sel: b.dataset.k });
      keep();
      remember('ed-sel', b.dataset.k);
      location.reload();
    });
  });
  resetBtn.addEventListener('click', () => {
    const b = sel;
    if (!b) return;
    flushAll();
    const keys = [b.dataset.k, ...(b.dataset.items || '').split(' ').filter(Boolean)];
    const rebuilt = keys.some((x) => L[x] && (L[x].role || L[x].join));   // a role change or a join moves blocks between units: reload
    keys.forEach((x) => delete L[x]);
    render();
    schedule();
    save({ reset: keys }).then((ok) => {
      if (ok && rebuilt) { remember('ed-sel', b.dataset.k); location.reload(); }
    });
  });
  resetPage.addEventListener('click', () => {
    if (!confirm('Put every block on this page back where the build places it?')) return;
    flushAll();
    save({ resetPage: true }).then((ok) => { if (ok) { undo = []; keep(); location.reload(); } });
  });

  addEventListener('scroll', schedule, { passive: true });
  addEventListener('resize', schedule);
  new ResizeObserver(schedule).observe(document.body);
  document.addEventListener('load', schedule, true);

  const was = recall('ed');
  setOn(false);
  load().then(() => {
    if (!was) return;
    setOn(true);
    const k = recall('ed-sel');
    remember('ed-sel', '');
    sel = k ? find(k) || document.querySelector(`[data-items~="${k}"]`) : null;
    if (sel) {
      const r = sel.getBoundingClientRect();
      if (r.bottom < 0 || r.top > innerHeight) sel.scrollIntoView({ block: 'center', behavior: 'instant' });
    }
    schedule();
  });
})();
