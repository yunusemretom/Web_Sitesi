(() => {
  document.documentElement.classList.add('js');
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* Nav: border on scroll, mobile menu */
  const nav = document.querySelector('.v3-nav');
  const menu = document.getElementById('v3-menu');
  const menuBtn = document.querySelector('.menu-btn');
  let lastY = window.scrollY;
  const onScroll = () => {
    if (!nav) return;
    const y = window.scrollY;
    nav.classList.toggle('is-scrolled', y > 8);
    // Hide while reading down, reveal on any upward scroll or near the top
    const menuOpen = menu && menu.classList.contains('is-open');
    if (Math.abs(y - lastY) < 6) return;
    if (!menuOpen && y > 160 && y > lastY) nav.classList.add('is-hidden');
    else nav.classList.remove('is-hidden');
    lastY = y;
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  const setMenu = (open) => {
    if (!menu || !menuBtn) return;
    menuBtn.setAttribute('aria-expanded', String(open));
    menu.classList.toggle('is-open', open);
    document.body.classList.toggle('menu-open', open);
  };
  if (menuBtn) {
    menuBtn.addEventListener('click', () => setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'));
    menu.querySelectorAll('a').forEach(a => a.addEventListener('click', () => setMenu(false)));
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && menu.classList.contains('is-open')) { setMenu(false); menuBtn.focus(); }
    });
    window.matchMedia('(min-width: 861px)').addEventListener('change', e => e.matches && setMenu(false));
  }

  /* Field map: hover previews a field, click / Enter pins it */
  const map = document.getElementById('field-map');
  if (map) {
    const nodes = [...map.querySelectorAll('.node')];
    const edges = [...map.querySelectorAll('.edge')];
    const groups = [...document.querySelectorAll('.map-detail-group')];
    let pinned = nodes[0] ? nodes[0].dataset.domain : null;
    const show = (id) => {
      nodes.forEach(n => { const on = n.dataset.domain === id; n.classList.toggle('is-on', on); n.setAttribute('aria-pressed', String(on)); });
      edges.forEach(e => e.classList.toggle('is-on', e.dataset.domain === id));
      groups.forEach(g => { g.hidden = g.dataset.domain !== id; });
    };
    show(pinned);
    nodes.forEach(n => {
      const id = n.dataset.domain;
      n.addEventListener('pointerenter', () => show(id));
      n.addEventListener('click', () => { pinned = id; show(id); });
      n.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); pinned = id; show(id); } });
      n.addEventListener('focus', () => show(id));
    });
    map.addEventListener('pointerleave', () => show(pinned));

    const pauseBtn = document.querySelector('.map-pause');
    const setPaused = (paused) => {
      if (paused) map.pauseAnimations(); else map.unpauseAnimations();
      pauseBtn.setAttribute('aria-pressed', String(paused));
      pauseBtn.setAttribute('aria-label', paused ? pauseBtn.dataset.labelPlay : pauseBtn.dataset.labelPause);
      pauseBtn.querySelector('.ic-pause').style.display = paused ? 'none' : '';
      pauseBtn.querySelector('.ic-play').style.display = paused ? '' : 'none';
    };
    if (pauseBtn) {
      pauseBtn.addEventListener('click', () => setPaused(pauseBtn.getAttribute('aria-pressed') !== 'true'));
      if (reduce) setPaused(true);
    }
  }

  /* Build path: active step drives the stage, rail fills with progress */
  const path = document.querySelector('.path');
  if (path) {
    const steps = [...path.querySelectorAll('.path-step')];
    const screens = [...path.querySelectorAll('.path-stage .screen')];
    const rail = path.querySelector('.path-steps');
    const activate = (i) => {
      steps.forEach((s, k) => {
        s.classList.toggle('is-active', k === i);
        const inline = s.querySelector('.screen-inline');
        if (inline && k === i) inline.classList.add('is-active');
      });
      screens.forEach((s, k) => s.classList.toggle('is-active', k === i));
    };
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => { if (en.isIntersecting) activate(Number(en.target.dataset.step)); });
    }, { rootMargin: '-45% 0px -45% 0px' });
    steps.forEach(s => io.observe(s));

    if (!reduce && rail) {
      let ticking = false;
      const update = () => {
        const r = rail.getBoundingClientRect();
        const mid = window.innerHeight * 0.5;
        const p = Math.min(1, Math.max(0, (mid - r.top) / r.height));
        rail.style.setProperty('--p', p.toFixed(3));
        ticking = false;
      };
      window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
      update();
    }
  }

  /* Filters (projects by field, posts by category) */
  const filterBtns = [...document.querySelectorAll('.filter[data-filter]')];
  const filterList = document.querySelector('[data-filter-list]');
  if ((filterBtns.length || document.querySelector('[data-post-search]')) && filterList) {
    const scoped = filterList.querySelectorAll('[data-filter-item]');
    const items = scoped.length ? [...scoped] : [...filterList.children];
    const empty = document.querySelector('[data-filter-empty]');
    const searchInput = document.querySelector('[data-post-search]');
    let currentFilter = (filterBtns.find(b => b.getAttribute('aria-pressed') === 'true') || {}).dataset?.filter || 'all';
    const apply = (f) => {
      currentFilter = f;
      filterBtns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.filter === f)));
      const q = searchInput ? searchInput.value.trim().toLocaleLowerCase(document.documentElement.lang) : '';
      let shown = 0;
      items.forEach(el => {
        const ids = (el.dataset.domains || '').split(' ');
        const inFilter = f === 'all' || ids.includes(f) || el.dataset.cat === f;
        const inSearch = !q || (el.dataset.search || el.textContent.toLocaleLowerCase()).includes(q);
        el.hidden = !(inFilter && inSearch);
        if (!el.hidden) shown++;
      });
      if (empty) empty.hidden = shown > 0;
      // keep the URL shareable without reloading
      if (document.querySelector('.arch-rows')) {
        const url = new URL(window.location.href);
        if (f === 'all') url.searchParams.delete('alan'); else url.searchParams.set('alan', f);
        history.replaceState(null, '', url);
      }
    };
    if (searchInput) searchInput.addEventListener('input', () => apply(currentFilter));
    filterBtns.forEach(b => b.addEventListener('click', () => {
      const f = b.dataset.filter;
      if (document.startViewTransition && !reduce) document.startViewTransition(() => apply(f));
      else apply(f);
    }));
  }

  /* Article: reading progress and current heading in the contents list */
  const article = document.querySelector('[data-article]');
  const bar = document.querySelector('.read-progress');
  if (article && bar) {
    let ticking = false;
    const update = () => {
      const r = article.getBoundingClientRect();
      const total = r.height - window.innerHeight * 0.6;
      const p = Math.min(1, Math.max(0, -r.top / (total || 1)));
      bar.style.setProperty('--read', p.toFixed(3));
      ticking = false;
    };
    window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  }
  const tocLinks = [...document.querySelectorAll('.toc a')];
  if (tocLinks.length) {
    const byId = new Map(tocLinks.map(a => [a.getAttribute('href').slice(1), a]));
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (en.isIntersecting) {
          tocLinks.forEach(a => a.classList.remove('is-current'));
          const a = byId.get(en.target.id);
          if (a) a.classList.add('is-current');
        }
      });
    }, { rootMargin: '0px 0px -70% 0px' });
    byId.forEach((a, id) => { const el = document.getElementById(id); if (el) io.observe(el); });
  }

  /* Copy e-mail */
  document.querySelectorAll('[data-copy]').forEach(btn => {
    const label = btn.textContent;
    btn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(btn.dataset.copy);
        btn.textContent = btn.dataset.done;
        setTimeout(() => { btn.textContent = label; }, 1800);
      } catch (e) { window.location.href = 'mailto:' + btn.dataset.copy; }
    });
  });

  /* Portrait fallback: Sanity image -> local image */
  document.querySelectorAll('img[data-fallback-src]').forEach(img => {
    const swap = () => { if (!img.dataset.tried) { img.dataset.tried = '1'; img.src = img.dataset.fallbackSrc; } };
    img.addEventListener('error', swap);
    if (img.complete && img.naturalWidth === 0) swap();
  });

  /* One-time reveals for section heads and image masks */
  const revealEls = document.querySelectorAll('.reveal, .reveal-mask');
  if (revealEls.length && 'IntersectionObserver' in window && !reduce) {
    const rio = new IntersectionObserver(entries => {
      entries.forEach(en => { if (en.isIntersecting) { en.target.classList.add('is-in'); rio.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -10% 0px' });
    revealEls.forEach(el => rio.observe(el));
  } else {
    revealEls.forEach(el => el.classList.add('is-in'));
  }

  /* Gallery lightbox */
  const lb = document.querySelector('.lightbox');
  if (lb && typeof lb.showModal === 'function') {
    const lbImg = lb.querySelector('img');
    document.querySelectorAll('[data-lightbox]').forEach(btn => btn.addEventListener('click', () => {
      lbImg.src = btn.dataset.lightbox;
      lbImg.alt = (btn.querySelector('img') || {}).alt || '';
      lb.showModal();
    }));
    lb.querySelector('.lb-close').addEventListener('click', () => lb.close());
    lb.addEventListener('click', e => { if (e.target === lb) lb.close(); });
  } else {
    document.querySelectorAll('[data-lightbox]').forEach(btn => btn.addEventListener('click', () => window.open(btn.dataset.lightbox, '_blank', 'noopener')));
  }

  /* Copy code blocks */
  document.querySelectorAll('[data-copy-code]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const code = btn.closest('.code-block').querySelector('code').innerText;
      try {
        await navigator.clipboard.writeText(code);
        btn.textContent = btn.dataset.done;
        setTimeout(() => { btn.textContent = btn.dataset.label; }, 1600);
      } catch (e) { /* clipboard blocked: leave label unchanged */ }
    });
  });
})();
