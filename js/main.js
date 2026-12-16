(() => {
  // ---- index: sticky preview slot follows the hovered / focused row ----
  const pv = document.querySelector('.pv');
  if (pv) {
    const img = pv.querySelector('img'), cap = pv.querySelector('figcaption');
    let cur = img.getAttribute('src'), t;
    const set = (a) => {
      document.querySelectorAll('.item.on').forEach((x) => x.classList.remove('on'));
      a.classList.add('on');
      const src = a.dataset.preview;
      if (src === cur) return;
      cur = src; clearTimeout(t);
      pv.classList.add('swap');
      t = setTimeout(() => {
        const pre = new Image();
        pre.onload = () => { img.src = src; cap.textContent = a.dataset.label; pv.classList.remove('swap'); };
        pre.src = src;
      }, 120);
    };
    document.querySelectorAll('[data-preview]').forEach((a) => {
      a.addEventListener('mouseenter', () => set(a));
      a.addEventListener('focus', () => set(a));
    });
  }

  // ---- lightbox ----
  const lb = document.querySelector('.lightbox');
  const imgs = [...document.querySelectorAll('[data-zoom]')];
  if (lb && imgs.length) {
    const li = lb.querySelector('img'), cap = lb.querySelector('figcaption'), cnt = lb.querySelector('.lb-count');
    let i = 0, last;
    const show = (n) => {
      i = (n + imgs.length) % imgs.length;
      const s = imgs[i];
      li.src = s.currentSrc || s.src; li.alt = s.alt;
      const fc = s.closest('figure')?.querySelector('figcaption');
      cap.textContent = fc ? fc.textContent : '';
      cnt.textContent = `${i + 1} / ${imgs.length}`;
    };
    const open = (n) => { last = document.activeElement; show(n); lb.hidden = false; document.body.style.overflow = 'hidden'; lb.querySelector('.lb-close').focus(); };
    const close = () => { lb.hidden = true; document.body.style.overflow = ''; last && last.focus && last.focus(); };
    imgs.forEach((im, n) => {
      im.tabIndex = 0; im.setAttribute('role', 'button');
      im.addEventListener('click', () => open(n));
      im.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); open(n); } });
    });
    lb.addEventListener('click', (ev) => { if (ev.target === lb || ev.target === li || ev.target.closest('.lb-close')) close(); });
    addEventListener('keydown', (ev) => {
      if (lb.hidden) return;
      if (ev.key === 'Escape') close();
      if (ev.key === 'ArrowRight') show(i + 1);
      if (ev.key === 'ArrowLeft') show(i - 1);
    });
  }

  // ---- only pin chapter text when it fits the viewport ----
  const pin = () => document.querySelectorAll('.spread-ch .ch-text').forEach((t) => {
    t.classList.toggle('no-pin', t.offsetHeight > innerHeight - 120);
  });
  addEventListener('resize', pin); addEventListener('load', pin); pin();

  // ---- keyboard prev / next between projects ----
  const prevA = document.querySelector('.pn a.prev'), nextA = document.querySelector('.pn a.next');
  if (prevA || nextA) {
    addEventListener('keydown', (ev) => {
      if (ev.target.closest('input, textarea') || (lb && !lb.hidden)) return;
      if (ev.key === '[' && prevA) location.href = prevA.href;
      if (ev.key === ']' && nextA) location.href = nextA.href;
    });
  }
})();
