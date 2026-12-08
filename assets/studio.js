(()=>{
  const root = document.getElementById('yihe-academic-preview');
  if (!root) return;

  const isReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const isFinePointer = window.matchMedia('(pointer: fine)').matches;
  const figures = JSON.parse(root.querySelector('#yp-figure-data').textContent);
  const galleryEl = root.querySelector('#yp-gallery-data');
  const gallery = galleryEl ? JSON.parse(galleryEl.textContent) : {};
  const backdropEl = root.querySelector('#yp-backdrop-data');
  const backdrops = backdropEl ? JSON.parse(backdropEl.textContent) : {};
  const i18n = JSON.parse(root.querySelector('#yp-i18n-data').textContent);
  const galleries = {
    papers: { map: figures, keys: Object.keys(figures), isPhoto: false },
    activities: { map: gallery, keys: Object.keys(gallery), isPhoto: true }
  };

  const clamp = (v, min, max) => Math.max(min, Math.min(max, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const escapeHtml = (s) => String(s ?? '').replace(/[&<>"']/g, ch => (
    ch === '&' ? '&amp;' : ch === '<' ? '&lt;' : ch === '>' ? '&gt;' : ch === '"' ? '&quot;' : '&#39;'
  ));

  /* ------------------------------------------------------------------------
     1. Lazy-load paper thumbnails & Studio Opening Choreography Control
     ------------------------------------------------------------------------ */
  root.querySelectorAll('img[data-paper-image]').forEach(img => {
    const f = figures[img.dataset.paperImage];
    if (!f) return;
    img.loading = 'lazy';
    img.decoding = 'async';
    img.src = f.thumb || f.full;
  });

  let introCanvasGather = document.documentElement.classList.contains('yp-intro-active') ? 1 : 0;
  let introCanvasTarget = introCanvasGather;
  let replayIntro = null;

  if (!document.documentElement.classList.contains('yp-intro-active')) {
    requestAnimationFrame(() => {
      requestAnimationFrame(() => root.classList.add('is-loaded'));
    });
  }

  /* ------------------------------------------------------------------------
     2. Sonner-style Toast & Copy with Morphing SVG Checkmark
     ------------------------------------------------------------------------ */
  const toast = root.querySelector('#yp-toast');
  const toastText = toast ? toast.querySelector('.yp-toast-text') : null;
  let toastTimer = null;

  const showToast = (msg) => {
    if (!toast || !toastText) return;
    toastText.textContent = msg;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 2200);
  };

  const flashCopied = (btn) => {
    if (!btn) return;
    btn.classList.add('is-copied');
    clearTimeout(btn._copyTimer);
    btn._copyTimer = setTimeout(() => btn.classList.remove('is-copied'), 1700);
  };

  const copyText = async (text, label, btn) => {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      document.execCommand('copy');
      ta.remove();
    }
    flashCopied(btn);
    showToast(label);
  };

  /* ------------------------------------------------------------------------
     3. Sliding Segmented Controls & Circular View Transition Theme Switch
     ------------------------------------------------------------------------ */
  const positionThumb = (seg, immediate) => {
    const thumb = seg.querySelector('.yp-seg-thumb');
    const active = seg.querySelector('.is-current, button[aria-pressed="true"]');
    if (!thumb || !active) return;
    if (immediate) thumb.style.transition = 'none';
    thumb.style.width = active.offsetWidth + 'px';
    thumb.style.transform = `translate3d(${active.offsetLeft}px,0,0)`;
    seg.classList.add('has-thumb');
    if (immediate) {
      thumb.getBoundingClientRect();
      thumb.style.transition = '';
    }
  };

  const syncAllThumbs = (immediate) => {
    root.querySelectorAll('.yp-seg').forEach(seg => positionThumb(seg, immediate));
  };

  const applyThemeState = (choice) => {
    root.dataset.theme = choice;
    document.documentElement.dataset.theme = choice;
    try { localStorage.setItem('yihe_theme', choice); } catch {}
    root.querySelectorAll('[data-theme-choice]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(btn.dataset.themeChoice === choice));
    });
    const appearanceSeg = root.querySelector('.yp-appearance');
    if (appearanceSeg) positionThumb(appearanceSeg, false);
  };

  // Restore persisted theme on init
  (() => {
    let initial = 'auto';
    try {
      const saved = localStorage.getItem('yihe_theme');
      if (saved === 'light' || saved === 'dark' || saved === 'auto') initial = saved;
    } catch {}
    root.dataset.theme = initial;
    document.documentElement.dataset.theme = initial;
    root.querySelectorAll('[data-theme-choice]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(btn.dataset.themeChoice === initial));
    });
    syncAllThumbs(true);
  })();

  const isCurrentlyDark = () => (
    root.dataset.theme === 'dark' ||
    (root.dataset.theme === 'auto' && window.matchMedia('(prefers-color-scheme: dark)').matches)
  );

  let cancelPortraitCharge = null;

  const switchThemeWithTransition = (choice, originEl, opts = {}) => {
    if (root.dataset.theme === choice) return;
    const { startRadius = 0, duration = 560, onBeforeCommit } = opts;
    if (!onBeforeCommit && cancelPortraitCharge) cancelPortraitCharge();
    if (isReduced || !document.startViewTransition || !originEl) {
      if (onBeforeCommit) onBeforeCommit();
      applyThemeState(choice);
      return;
    }
    const rect = originEl.getBoundingClientRect();
    const x = rect.left + rect.width / 2;
    const y = rect.top + rect.height / 2;
    const endRadius = Math.hypot(
      Math.max(x, window.innerWidth - x),
      Math.max(y, window.innerHeight - y)
    );
    document.documentElement.classList.add('yp-theme-transition');
    const vt = document.startViewTransition(() => {
      if (onBeforeCommit) onBeforeCommit();
      applyThemeState(choice);
    });
    vt.ready.then(() => {
      document.documentElement.animate(
        {
          clipPath: [
            `circle(${startRadius.toFixed(1)}px at ${x}px ${y}px)`,
            `circle(${endRadius.toFixed(1)}px at ${x}px ${y}px)`
          ]
        },
        {
          duration,
          easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
          pseudoElement: '::view-transition-new(root)'
        }
      );
    }).catch(() => {});
    vt.finished.finally(() => {
      document.documentElement.classList.remove('yp-theme-transition');
    });
  };

  /* ------------------------------------------------------------------------
     4. Inertial Smooth Scroll + Reading Progress + Parallax + Sticky Nav
     ------------------------------------------------------------------------ */
  const navWrap = root.querySelector('.yp-nav-wrap');
  const navLinksWrap = root.querySelector('.yp-nav-links');
  const navIndicator = root.querySelector('.yp-nav-indicator');
  const navLinks = [...root.querySelectorAll('.yp-nav a')];
  const sections = ['yp-spatial', 'yp-networks', 'yp-software', 'yp-tools', 'yp-activities']
    .map(id => root.querySelector('#' + id))
    .filter(Boolean);

  let modalOpenCount = 0;

  const moveNavIndicator = (activeLink, immediate) => {
    if (!navIndicator || !navLinksWrap || !activeLink) return;
    if (immediate) navIndicator.style.transition = 'none';
    navIndicator.style.width = activeLink.offsetWidth + 'px';
    navIndicator.style.height = activeLink.offsetHeight + 'px';
    navIndicator.style.transform = `translate3d(${activeLink.offsetLeft}px,${activeLink.offsetTop}px,0)`;
    navLinksWrap.classList.add('has-indicator');
    if (immediate) {
      navIndicator.getBoundingClientRect();
      navIndicator.style.transition = '';
    }
  };

  const setActiveNav = (id, immediate) => {
    let activeEl = null;
    navLinks.forEach(a => {
      const match = a.getAttribute('href') === id;
      a.classList.toggle('is-active', match);
      if (match) activeEl = a;
    });
    if (id && id.startsWith('#')) {
      root.dataset.activeSection = id.slice(1);
    }
    if (activeEl) moveNavIndicator(activeEl, immediate);
  };

  // Frame-rate independent inertial scroll state (zero layout thrashing & zero root style recalc)
  const progressBar = root.querySelector('.yp-scroll-progress-bar');
  const ambientGlow = root.querySelector('.yp-ambient-glow');
  const portraitWrap = root.querySelector('.yp-portrait-wrap');
  const bttBtn = root.querySelector('#yp-btt');
  const bttArc = root.querySelector('.yp-btt-arc');
  const jumpBackBtn = root.querySelector('#yp-jump-back');
  const jumpBackLabel = jumpBackBtn ? jumpBackBtn.querySelector('.yp-jump-back-label') : null;

  let targetScrollY = window.scrollY;
  let currentScrollY = window.scrollY;
  let lastProgrammaticY = window.scrollY;
  let smoothRaf = null;
  let lastFrameTime = 0;
  let smoothDamping = 12.5; // snappy wheel damping; lower for long anchor glides
  let cachedMaxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
  let cachedStickyThreshold = 9999;
  let cachedDockThreshold = 99999;
  let isNavStuck = false;
  let isNavDock = false;
  let isBttVisible = false;
  let jumpBackState = null;
  let visualsRaf = null;
  const headerEl = root.querySelector('header');
  const activitiesEl = root.querySelector('#yp-activities');

  const getLiveMaxScroll = () => Math.max(0, document.documentElement.scrollHeight - window.innerHeight);

  const syncActiveNavIndicator = () => {
    const activeNav = root.querySelector('.yp-nav a.is-active');
    if (activeNav) moveNavIndicator(activeNav, true);
  };

  let resizeSyncRaf = null;
  const refreshScrollMetrics = () => {
    cachedMaxScroll = Math.max(1, getLiveMaxScroll());
    if (navWrap) {
      // Measure non-sticky <header> bottom so sticky nav threshold is 100% scroll-invariant
      cachedStickyThreshold = headerEl
        ? Math.max(0, headerEl.getBoundingClientRect().bottom + window.scrollY - 6)
        : 520;
      const deepByRatio = cachedMaxScroll * 0.75;
      const deepByActivities = activitiesEl
        ? activitiesEl.getBoundingClientRect().top + window.scrollY - window.innerHeight * 0.45
        : deepByRatio;
      cachedDockThreshold = Math.max(
        cachedStickyThreshold + 320,
        Math.min(cachedMaxScroll * 0.80, Math.min(deepByRatio, deepByActivities))
      );
      const prevDock = isNavDock;
      isNavStuck = window.scrollY >= cachedStickyThreshold;
      isNavDock = window.scrollY >= cachedDockThreshold;
      navWrap.classList.toggle('is-stuck', isNavStuck);
      navWrap.classList.toggle('is-dock', isNavDock);
      if (prevDock !== isNavDock) {
        requestAnimationFrame(syncActiveNavIndicator);
        setTimeout(syncActiveNavIndicator, 450);
      }
    }
  };
  refreshScrollMetrics();
  if ('ResizeObserver' in window) {
    new ResizeObserver(() => {
      if (resizeSyncRaf) return;
      resizeSyncRaf = requestAnimationFrame(() => {
        resizeSyncRaf = null;
        refreshScrollMetrics();
        updateScrollVisuals();
      });
    }).observe(root);
  }

  const updateScrollVisuals = (knownY) => {
    const sy = typeof knownY === 'number' ? knownY : window.scrollY;
    const p = clamp(sy / cachedMaxScroll, 0, 1);
    if (progressBar) {
      progressBar.style.transform = `scaleX(${p.toFixed(4)})`;
    }
    if (bttArc) {
      bttArc.style.strokeDashoffset = (125.66 * (1 - p)).toFixed(1);
    }
    if (bttBtn) {
      const showBtt = sy > 420;
      if (showBtt !== isBttVisible) {
        isBttVisible = showBtt;
        bttBtn.classList.toggle('is-visible', isBttVisible);
      }
    }

    if (!isReduced && sy < 980) {
      if (ambientGlow) {
        const glowShift = clamp(sy * 0.16, 0, 140);
        ambientGlow.style.transform = `translate3d(0,${glowShift.toFixed(1)}px,0)`;
      }
      if (portraitWrap) {
        const portraitShift = clamp(sy * 0.055, 0, 44);
        portraitWrap.style.transform = `translate3d(0,${portraitShift.toFixed(1)}px,0)`;
      }
    }

    if (navWrap) {
      const nextStuck = sy >= cachedStickyThreshold;
      const nextDock = sy >= cachedDockThreshold;
      if (nextStuck !== isNavStuck) {
        isNavStuck = nextStuck;
        navWrap.classList.toggle('is-stuck', isNavStuck);
      }
      if (nextDock !== isNavDock) {
        isNavDock = nextDock;
        navWrap.classList.toggle('is-dock', isNavDock);
        const syncNavPill = () => {
          const activeNav = root.querySelector('.yp-nav a.is-active');
          if (activeNav) moveNavIndicator(activeNav, true);
        };
        requestAnimationFrame(syncNavPill);
        setTimeout(syncNavPill, 440);
      }
    }
  };

  const stopSmoothScroll = () => {
    if (smoothRaf) {
      cancelAnimationFrame(smoothRaf);
      smoothRaf = null;
    }
    lastFrameTime = 0;
    currentScrollY = window.scrollY;
    targetScrollY = currentScrollY;
    lastProgrammaticY = currentScrollY;
  };

  const runSmoothLoop = (now) => {
    const dt = lastFrameTime ? clamp((now - lastFrameTime) / 1000, 0.001, 0.05) : 0.016;
    lastFrameTime = now;

    // Guarantee at least 1 real physical pixel advance per frame in the final tail
    // so deceleration never stutters in sub-pixel 0-0-1-0-0-1 quantization
    const minPhysStep = 1 / Math.min(window.devicePixelRatio || 1, 2);
    const diff = targetScrollY - currentScrollY;

    if (Math.abs(diff) <= minPhysStep * 1.05) {
      currentScrollY = targetScrollY;
      lastProgrammaticY = currentScrollY;
      window.scrollTo({ top: currentScrollY, behavior: 'instant' });
      smoothRaf = null;
      lastFrameTime = 0;
      updateScrollVisuals(currentScrollY);
      return;
    }

    const alpha = 1 - Math.exp(-smoothDamping * dt);
    let step = diff * alpha;
    if (Math.abs(step) < minPhysStep) {
      step = Math.sign(diff) * Math.min(Math.abs(diff), minPhysStep);
    }

    currentScrollY += step;
    lastProgrammaticY = currentScrollY;
    window.scrollTo({ top: currentScrollY, behavior: 'instant' });
    updateScrollVisuals(currentScrollY);
    smoothRaf = requestAnimationFrame(runSmoothLoop);
  };

  const smoothScrollTo = (y, damping = 9.0) => {
    refreshScrollMetrics();
    const clamped = Math.round(clamp(y, 0, getLiveMaxScroll()));
    if (isReduced || !isFinePointer) {
      window.scrollTo({ top: clamped, behavior: isReduced ? 'auto' : 'smooth' });
      return;
    }
    smoothDamping = damping;
    if (!smoothRaf) {
      currentScrollY = window.scrollY;
      lastFrameTime = 0;
    }
    targetScrollY = clamped;
    if (!smoothRaf) smoothRaf = requestAnimationFrame(runSmoothLoop);
  };

  const canScrollSubtree = (el, deltaY) => {
    let cur = el;
    while (cur && cur !== document.body && cur !== document.documentElement) {
      const st = getComputedStyle(cur);
      const oy = st.overflowY;
      if ((oy === 'auto' || oy === 'scroll') && cur.scrollHeight > cur.clientHeight + 2) {
        if ((deltaY < 0 && cur.scrollTop > 0) || (deltaY > 0 && cur.scrollTop + cur.clientHeight < cur.scrollHeight - 1)) {
          return true;
        }
      }
      cur = cur.parentElement;
    }
    return false;
  };

  if (!isReduced && isFinePointer) {
    window.addEventListener('wheel', (e) => {
      if (modalOpenCount > 0 || e.ctrlKey || e.metaKey || e.defaultPrevented) return;
      if (canScrollSubtree(e.target, e.deltaY)) return;

      // Let high-precision touchpad micro-deltas use native OS inertia directly (no double-damping)
      const isTouchpadMicro = e.deltaMode === 0 && Math.abs(e.deltaY) < 32 && !smoothRaf;
      if (isTouchpadMicro) return;

      e.preventDefault();
      const rawDelta = e.deltaMode === 1
        ? e.deltaY * 36
        : e.deltaMode === 2
          ? e.deltaY * window.innerHeight * 0.85
          : e.deltaY;

      smoothDamping = 12.5;
      cachedMaxScroll = Math.max(1, getLiveMaxScroll());
      if (!smoothRaf) {
        currentScrollY = window.scrollY;
        targetScrollY = currentScrollY;
        lastFrameTime = 0;
      }
      targetScrollY = Math.round(clamp(targetScrollY + rawDelta * 1.18, 0, getLiveMaxScroll()));
      if (!smoothRaf) smoothRaf = requestAnimationFrame(runSmoothLoop);
    }, { passive: false });

    // Immediately yield to user scrollbar drag or keyboard navigation
    window.addEventListener('mousedown', (e) => {
      if (e.clientX >= document.documentElement.clientWidth) stopSmoothScroll();
    }, { passive: true });
    window.addEventListener('keydown', (e) => {
      if (['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End', ' '].includes(e.key)) {
        if (!/INPUT|TEXTAREA/.test(document.activeElement?.tagName || '')) stopSmoothScroll();
      }
    }, { passive: true });
  }

  window.addEventListener('scroll', () => {
    const sy = window.scrollY;
    if (smoothRaf) {
      // Only stop programmatic inertia if actual scroll jumped far away from what our rAF just set
      if (Math.abs(sy - lastProgrammaticY) > 64) {
        stopSmoothScroll();
      }
      return; // runSmoothLoop already updates visuals on the exact same frame
    }
    currentScrollY = sy;
    targetScrollY = sy;
    lastProgrammaticY = sy;
    if (!visualsRaf) {
      visualsRaf = requestAnimationFrame(() => {
        visualsRaf = null;
        updateScrollVisuals();
      });
    }
  }, { passive: true });

  updateScrollVisuals();

  // Scroll-spy for sections
  if ('IntersectionObserver' in window && sections.length) {
    setActiveNav('#' + sections[0].id, true);
    const spy = new IntersectionObserver(entries => {
      const vis = entries.filter(e => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
      if (vis.length) setActiveNav('#' + vis[0].target.id, false);
    }, { rootMargin: '-18% 0px -64% 0px', threshold: 0 });
    sections.forEach(s => spy.observe(s));
  }

  // Smooth anchor jump + relation target spotlight pulse
  const revealNearTarget = (targetEl) => {
    if (!targetEl) return;
    if (targetEl.hasAttribute('data-reveal')) targetEl.classList.add('is-revealed');
    targetEl.querySelectorAll('[data-reveal]').forEach(n => n.classList.add('is-revealed'));
    const targetTop = targetEl.getBoundingClientRect().top + window.scrollY;
    const cutoff = targetTop + window.innerHeight * 1.25;
    root.querySelectorAll('[data-reveal]:not(.is-revealed)').forEach(n => {
      const top = n.getBoundingClientRect().top + window.scrollY;
      if (top <= cutoff) n.classList.add('is-revealed');
    });
  };

  const showJumpBack = (fromY, label) => {
    if (!jumpBackBtn || !jumpBackLabel || !label) return;
    jumpBackState = { y: fromY, label };
    jumpBackLabel.textContent = i18n.jumpBackPrefix.replace('{label}', label);
    jumpBackBtn.classList.add('is-visible');
  };

  const hideJumpBack = () => {
    jumpBackState = null;
    if (jumpBackBtn) jumpBackBtn.classList.remove('is-visible');
  };

  const inferOriginLabel = (anchorEl) => {
    if (!anchorEl) return '';
    const conf = anchorEl.closest('.yp-tl-item');
    if (conf) return (conf.querySelector('.yp-conf-acronym')?.textContent || '').trim();
    const pat = anchorEl.closest('.yp-patent-card');
    if (pat) return (pat.querySelector('.yp-patent-num')?.textContent || '').replace('↗', '').trim();
    const pap = anchorEl.closest('.yp-paper');
    if (pap) return (pap.querySelector('.yp-method')?.textContent || '').split('/')[0].trim();
    if (anchorEl.closest('.yp-news')) return i18n.recentUpdatesLabel;
    return '';
  };

  const jumpToElement = (el, pulse, originAnchor) => {
    if (!el) return;
    const prevY = window.scrollY;
    if (el.hidden) {
      applyFilter('all');
    }
    revealNearTarget(el);
    const top = el.getBoundingClientRect().top + window.scrollY - 82;
    if (originAnchor && Math.abs(top - prevY) > 420) {
      const originLabel = inferOriginLabel(originAnchor);
      if (originLabel) showJumpBack(prevY, originLabel);
    }
    smoothScrollTo(top);
    if (pulse) {
      setTimeout(() => {
        el.classList.remove('is-spotlight-pulse');
        void el.offsetWidth;
        el.classList.add('is-spotlight-pulse');
      }, 360);
    }
  };

  /* ------------------------------------------------------------------------
     5. Scroll Reveal Choreography (IntersectionObserver)
     ------------------------------------------------------------------------ */
  const revealEls = [...root.querySelectorAll('[data-reveal]')];
  if (!isReduced && 'IntersectionObserver' in window && revealEls.length) {
    const revObs = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-revealed');
          revObs.unobserve(entry.target);
        }
      });
    }, { rootMargin: '120px 0px -2% 0px', threshold: 0.01 });
    revealEls.forEach(el => revObs.observe(el));
  } else {
    revealEls.forEach(el => el.classList.add('is-revealed'));
  }

  /* ------------------------------------------------------------------------
     6. Dual-Domain Minimalist Architectural Hero Canvas (Direction B)
        Calm wing-distributed spatial graph ↔ precision geometric RDMA grid
     ------------------------------------------------------------------------ */
  const canvas = root.querySelector('.yp-hero-canvas');
  const fieldSeg = root.querySelector('.yp-field-seg');
  let fieldMode = 'spatial';
  let morphFactor = 0; // 0 = spatial, 1 = network
  let targetMorph = 0;

  const setFieldMode = (mode) => {
    fieldMode = mode === 'network' ? 'network' : 'spatial';
    targetMorph = fieldMode === 'network' ? 1 : 0;
    root.dataset.fieldMode = fieldMode;
    root.querySelectorAll('[data-field-choice]').forEach(btn => {
      btn.setAttribute('aria-pressed', String(btn.dataset.fieldChoice === fieldMode));
    });
    if (fieldSeg) positionThumb(fieldSeg, false);
  };
  setFieldMode('spatial');
  if (fieldSeg) positionThumb(fieldSeg, true);

  if (canvas && !isReduced) {
    const ctx = canvas.getContext('2d');
    const COLS = 12, ROWS = 5;
    const NODE_COUNT = COLS * ROWS; // 60 refined architectural nodes
    const nodes = [];
    const pulses = [];
    let cw = 0, ch = 0, dpr = 1;
    let mouse = { x: -999, y: -999, active: false };
    let canvasVisible = true;
    let canvasRaf = null;
    let t = 0;

    let seed = 4219;
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) % 4294967296;
      return seed / 4294967296;
    };

    const buildTargets = () => {
      // Distribute spatial clusters primarily into the left & right wings so center text stays serene
      const wingCenters = [
        { x: cw * 0.14, y: ch * 0.30, rx: cw * 0.13, ry: ch * 0.24 },
        { x: cw * 0.22, y: ch * 0.62, rx: cw * 0.14, ry: ch * 0.20 },
        { x: cw * 0.84, y: ch * 0.32, rx: cw * 0.13, ry: ch * 0.24 },
        { x: cw * 0.78, y: ch * 0.64, rx: cw * 0.14, ry: ch * 0.20 }
      ];
      const padX = Math.max(36, cw * 0.045);
      const padY = ch * 0.12;
      const stepX = (cw - padX * 2) / (COLS - 1);
      const stepY = (ch * 0.68) / (ROWS - 1);

      for (let i = 0; i < NODE_COUNT; i++) {
        const c = wingCenters[i % wingCenters.length];
        if (!nodes[i]) {
          nodes[i] = {
            a: rand() * Math.PI * 2,
            r: Math.sqrt(rand()),
            phase: rand() * Math.PI * 2,
            speed: 0.32 + rand() * 0.48,
            size: 1.7 + rand() * 1.4,
            cluster: i % wingCenters.length,
            col: i % COLS,
            row: Math.floor(i / COLS),
            x: 0, y: 0, sx: 0, sy: 0, nx: 0, ny: 0
          };
        }
        const n = nodes[i];
        n.sx = c.x + Math.cos(n.a) * c.rx * n.r;
        n.sy = c.y + Math.sin(n.a) * c.ry * n.r;
        n.nx = padX + n.col * stepX;
        n.ny = padY + n.row * stepY;
        if (n.x === 0 && n.y === 0) {
          n.x = n.sx;
          n.y = n.sy;
        }
      }
    };

    const resizeCanvas = () => {
      const rect = canvas.getBoundingClientRect();
      cw = Math.max(320, rect.width);
      ch = Math.max(320, rect.height);
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = Math.round(cw * dpr);
      canvas.height = Math.round(ch * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      buildTargets();
    };

    resizeCanvas();
    window.addEventListener('resize', resizeCanvas, { passive: true });

    for (let i = 0; i < 12; i++) {
      const start = Math.floor(rand() * NODE_COUNT);
      pulses.push({
        from: start,
        to: (start + 1) % NODE_COUNT,
        p: rand(),
        speed: 0.009 + rand() * 0.01
      });
    }

    const isDarkNow = () => {
      const th = root.dataset.theme;
      if (th === 'dark') return true;
      if (th === 'light') return false;
      return window.matchMedia('(prefers-color-scheme: dark)').matches;
    };

    const drawCanvas = () => {
      if (!canvasVisible) {
        canvasRaf = null;
        return;
      }
      t += 0.013;
      morphFactor = lerp(morphFactor, targetMorph, 0.065);
      introCanvasGather = lerp(introCanvasGather, introCanvasTarget, 0.085);

      ctx.clearRect(0, 0, cw, ch);
      const dark = isDarkNow();

      // Restrained architectural palette (Teal-Emerald ↔ Cobalt Blue)
      const c1 = dark
        ? [lerp(52, 96, morphFactor), lerp(211, 165, morphFactor), lerp(153, 250, morphFactor)]
        : [lerp(15, 30, morphFactor), lerp(128, 72, morphFactor), lerp(116, 198, morphFactor)];
      const c2 = dark ? [126, 162, 255] : [30, 67, 194];
      const baseAlpha = dark ? 0.38 : 0.34;

      // Strong serene clearing over the center Hero typography so text never feels noisy
      const textMask = (x, y) => {
        if (cw < 1040) return 0.45;
        const dx = (x - cw * 0.48) / (cw * 0.30);
        const dy = (y - ch * 0.46) / (ch * 0.40);
        const d2 = dx * dx + dy * dy;
        if (d2 >= 1.25) return 1;
        return lerp(0.08, 1, clamp(d2 / 1.25, 0, 1));
      };

      for (let i = 0; i < NODE_COUNT; i++) {
        const n = nodes[i];
        const drift = lerp(9, 1.5, morphFactor);
        let tx = lerp(n.sx, n.nx, morphFactor) + Math.cos(t * n.speed + n.phase) * drift;
        let ty = lerp(n.sy, n.ny, morphFactor) + Math.sin(t * n.speed * 0.85 + n.phase) * drift;
        if (introCanvasGather > 0.004) {
          tx = lerp(tx, cw * 0.5, introCanvasGather * 0.56);
          ty = lerp(ty, ch * 0.44, introCanvasGather * 0.52);
        }

        if (mouse.active) {
          const mdx = tx - mouse.x, mdy = ty - mouse.y;
          const dist = Math.hypot(mdx, mdy);
          if (dist < 165 && dist > 1) {
            const force = (1 - dist / 165) * lerp(18, -10, morphFactor);
            tx += (mdx / dist) * force;
            ty += (mdy / dist) * force;
          }
        }
        n.x = lerp(n.x, tx, 0.14);
        n.y = lerp(n.y, ty, 0.14);
      }

      // Draw crisp architectural hairlines
      const maxDist = lerp(148, 178, morphFactor);
      ctx.lineWidth = 0.9;
      for (let i = 0; i < NODE_COUNT; i++) {
        const a = nodes[i];
        for (let j = i + 1; j < NODE_COUNT; j++) {
          const b = nodes[j];
          if (morphFactor > 0.5) {
            const adjH = a.row === b.row && Math.abs(a.col - b.col) === 1;
            const adjV = a.col === b.col && Math.abs(a.row - b.row) === 1;
            if (!adjH && !adjV) continue;
          }
          const d = Math.hypot(a.x - b.x, a.y - b.y);
          if (d < maxDist) {
            const mx = (a.x + b.x) * 0.5, my = (a.y + b.y) * 0.5;
            const att = textMask(mx, my);
            if (att < 0.12) continue;
            let alpha = (1 - d / maxDist) * baseAlpha * 0.65 * att;
            if (mouse.active) {
              const md = Math.hypot(mx - mouse.x, my - mouse.y);
              if (md < 170) alpha += (1 - md / 170) * (dark ? 0.30 : 0.24) * att;
            }
            const col = a.cluster !== b.cluster ? c2 : c1;
            ctx.strokeStyle = `rgba(${col[0] | 0},${col[1] | 0},${col[2] | 0},${alpha.toFixed(3)})`;
            ctx.beginPath();
            ctx.moveTo(a.x, a.y);
            ctx.lineTo(b.x, b.y);
            ctx.stroke();
          }
        }
      }

      // Subtle flowing pulses
      for (let i = 0; i < pulses.length; i++) {
        const p = pulses[i];
        p.p += p.speed * lerp(0.8, 1.35, morphFactor);
        if (p.p >= 1) {
          p.p = 0;
          p.from = p.to;
          const cur = nodes[p.from];
          let best = (p.from + 1) % NODE_COUNT;
          if (morphFactor > 0.5) {
            const opts = [];
            if (cur.col + 1 < COLS) opts.push(p.from + 1);
            if (cur.col - 1 >= 0) opts.push(p.from - 1);
            if (cur.row + 1 < ROWS) opts.push(p.from + COLS);
            if (cur.row - 1 >= 0) opts.push(p.from - COLS);
            if (opts.length) best = opts[Math.floor(Math.random() * opts.length)];
          } else {
            let bestD = 9999;
            for (let tries = 0; tries < 10; tries++) {
              const cand = Math.floor(Math.random() * NODE_COUNT);
              if (cand === p.from) continue;
              const d = Math.hypot(nodes[cand].x - cur.x, nodes[cand].y - cur.y);
              if (d < bestD && d < 200) { bestD = d; best = cand; }
            }
          }
          p.to = best;
        }
        const a = nodes[p.from], b = nodes[p.to];
        const px = lerp(a.x, b.x, p.p);
        const py = lerp(a.y, b.y, p.p);
        const att = textMask(px, py);
        if (att < 0.14) continue;
        const glow = Math.sin(p.p * Math.PI) * att;
        ctx.fillStyle = `rgba(${c2[0] | 0},${c2[1] | 0},${c2[2] | 0},${(glow * (dark ? 0.82 : 0.68)).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(px, py, 2.2, 0, Math.PI * 2);
        ctx.fill();
      }

      // Crisp minimal nodes
      for (let i = 0; i < NODE_COUNT; i++) {
        const n = nodes[i];
        const att = textMask(n.x, n.y);
        if (att < 0.12) continue;
        const col = n.cluster % 2 === 1 ? c2 : c1;
        let boost = 0;
        if (mouse.active) {
          const md = Math.hypot(n.x - mouse.x, n.y - mouse.y);
          if (md < 165) boost = (1 - md / 165) * 0.45;
        }
        ctx.fillStyle = `rgba(${col[0] | 0},${col[1] | 0},${col[2] | 0},${((baseAlpha + 0.18 + boost) * att).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(n.x, n.y, n.size + boost * 1.5, 0, Math.PI * 2);
        ctx.fill();
      }

      canvasRaf = requestAnimationFrame(drawCanvas);
    };

    if (isFinePointer) {
      window.addEventListener('pointermove', (e) => {
        if (!canvasVisible) return;
        const r = canvas.getBoundingClientRect();
        if (e.clientY >= r.top && e.clientY <= r.bottom) {
          mouse.x = e.clientX - r.left;
          mouse.y = e.clientY - r.top;
          mouse.active = true;
        } else {
          mouse.active = false;
        }
      }, { passive: true });
      document.addEventListener('pointerleave', () => { mouse.active = false; });
    }

    if ('IntersectionObserver' in window) {
      const cObs = new IntersectionObserver(entries => {
        canvasVisible = entries[0].isIntersecting;
        if (canvasVisible && !document.hidden && !canvasRaf) {
          canvasRaf = requestAnimationFrame(drawCanvas);
        }
      }, { threshold: 0.01 });
      cObs.observe(canvas);
    }
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        if (canvasRaf) {
          cancelAnimationFrame(canvasRaf);
          canvasRaf = null;
        }
      } else if (canvasVisible && !canvasRaf) {
        canvasRaf = requestAnimationFrame(drawCanvas);
      }
    });
    if (!document.hidden) canvasRaf = requestAnimationFrame(drawCanvas);
  }

  // Hovering the two research track cards morphs the Hero canvas live!
  root.querySelectorAll('[data-track-hover]').forEach(card => {
    card.addEventListener('pointerenter', () => setFieldMode(card.dataset.trackHover));
  });

  /* ------------------------------------------------------------------------
     7. Linear Spotlight Glow, Magnetic CTAs & Studio Cursor
     ------------------------------------------------------------------------ */
  const cursorEl = root.querySelector('.yp-cursor');
  const cursorLabel = cursorEl ? cursorEl.querySelector('.yp-cursor-label') : null;

  if (isFinePointer && !isReduced) {
    // Spotlight coordinate tracking
    root.querySelectorAll('.yp-spotlight, .yp-tool').forEach(el => {
      el.addEventListener('pointermove', (e) => {
        const r = el.getBoundingClientRect();
        const x = e.clientX - r.left;
        const y = e.clientY - r.top;
        el.style.setProperty('--mx', `${x.toFixed(1)}px`);
        el.style.setProperty('--my', `${y.toFixed(1)}px`);
      }, { passive: true });
    });

    // Magnetic pills / CTAs
    root.querySelectorAll('[data-magnetic]').forEach(el => {
      el.addEventListener('pointermove', (e) => {
        const r = el.getBoundingClientRect();
        const dx = (e.clientX - (r.left + r.width / 2)) * 0.22;
        const dy = (e.clientY - (r.top + r.height / 2)) * 0.28;
        el.style.transform = `translate3d(${dx.toFixed(1)}px,${dy.toFixed(1)}px,0)`;
      }, { passive: true });
      el.addEventListener('pointerleave', () => {
        el.style.transform = '';
      });
    });

    // Trailing Studio Cursor Ring
    if (cursorEl && cursorLabel) {
      let cx = -100, cy = -100, tx = -100, ty = -100;
      let cursorRaf = null;

      const tickCursor = () => {
        cx = lerp(cx, tx, 0.2);
        cy = lerp(cy, ty, 0.2);
        cursorEl.style.transform = `translate3d(${cx.toFixed(1)}px,${cy.toFixed(1)}px,0)`;
        if (Math.hypot(tx - cx, ty - cy) > 0.35) {
          cursorRaf = requestAnimationFrame(tickCursor);
        } else {
          cursorRaf = null;
        }
      };

      window.addEventListener('pointermove', (e) => {
        tx = e.clientX;
        ty = e.clientY;
        if (modalOpenCount > 0 || e.target.closest('input, textarea')) {
          cursorEl.classList.remove('is-visible', 'has-label', 'is-hover');
          return;
        }
        cursorEl.classList.add('is-visible');
        if (!cursorRaf) cursorRaf = requestAnimationFrame(tickCursor);

        const labeled = e.target.closest('[data-cursor]');
        if (labeled) {
          cursorLabel.textContent = labeled.dataset.cursor;
          cursorEl.classList.add('has-label');
          cursorEl.classList.remove('is-hover');
        } else {
          cursorEl.classList.remove('has-label');
          const interactive = e.target.closest('a, button, summary');
          cursorEl.classList.toggle('is-hover', Boolean(interactive));
        }
      }, { passive: true });

      document.addEventListener('pointerleave', () => {
        cursorEl.classList.remove('is-visible', 'is-pressed');
      });
      window.addEventListener('pointerdown', () => {
        cursorEl.classList.add('is-pressed');
      }, { passive: true });
      const releaseCursor = () => cursorEl.classList.remove('is-pressed');
      window.addEventListener('pointerup', releaseCursor, { passive: true });
      window.addEventListener('pointercancel', releaseCursor, { passive: true });
    }
  }

  /* ------------------------------------------------------------------------
     7b. Dual-Portrait Sekiro Posture Charge & Underdamped Spring Physics
     ------------------------------------------------------------------------ */
  const portraitFrame = root.querySelector('[data-portrait-toggle]');
  if (portraitFrame) {
    const darkImg = portraitFrame.querySelector('.yp-portrait-dark');
    const rippleEl = portraitFrame.querySelector('.yp-portrait-ripple');
    const flashEl = portraitFrame.querySelector('.yp-portrait-flash');

    // Tuning: 5–6 rapid taps OR ~1.1s continuous hold breaks the posture threshold
    const TAP_IMPULSE = 0.215;
    const GRACE_SECONDS = 0.24;
    const HOLD_DELAY = 0.11;
    const HOLD_RATE_BASE = 0.70;
    const HOLD_RATE_ACCEL = 0.28;
    const CRITICAL_THRESHOLD = 0.72;
    const HIT_STOP_MS = 50;
    const EXEC_COOLDOWN_MS = 480;

    let charge = 0;
    let chargeDir = 'to-dark'; // 'to-dark' | 'to-light'
    let graceTimer = 0;
    let holdElapsed = 0;
    let isHolding = false;
    let activePointerId = null;
    let isHovered = false;
    let isExecuting = false;
    let cooldownUntil = 0;
    let execTimer = null;

    // Underdamped spring states (scale + 3D tilt)
    let scale = 1, vScale = 0;
    let rotX = 0, vRotX = 0;
    let rotY = 0, vRotY = 0;
    let liftY = 0, vLiftY = 0;
    let hoverRotX = 0, hoverRotY = 0;
    let engineRaf = null;
    let lastTs = 0;

    const updatePortraitCursor = () => {
      let label = i18n.portraitCursorIdle || 'TAP / HOLD';
      if (isExecuting || charge >= CRITICAL_THRESHOLD) {
        const pct = Math.min(100, Math.round(charge * 100));
        label = `${pct}% · ${i18n.portraitCursorCrit || 'BREAK!'}`;
      } else if (charge > 0.04) {
        label = `${Math.round(charge * 100)}%`;
      }
      portraitFrame.dataset.cursor = label;
      if (isHovered && cursorEl && cursorLabel && cursorEl.classList.contains('has-label')) {
        cursorLabel.textContent = label;
      }
    };

    const triggerRipple = (px, py) => {
      if (!rippleEl) return;
      portraitFrame.style.setProperty('--cx', `${px.toFixed(1)}px`);
      portraitFrame.style.setProperty('--cy', `${py.toFixed(1)}px`);
      rippleEl.classList.remove('is-pop');
      void rippleEl.offsetWidth;
      rippleEl.classList.add('is-pop');
    };

    const clearChargeVisuals = () => {
      charge = 0;
      graceTimer = 0;
      holdElapsed = 0;
      isHolding = false;
      activePointerId = null;
      portraitFrame.classList.remove('is-charging', 'is-critical', 'is-executing');
      portraitFrame.removeAttribute('data-charge-dir');
      portraitFrame.style.setProperty('--charge', '0');
      portraitFrame.style.setProperty('--veil-op', '0');
      if (darkImg) darkImg.style.opacity = '';
      updatePortraitCursor();
    };

    cancelPortraitCharge = () => {
      clearTimeout(execTimer);
      isExecuting = false;
      clearChargeVisuals();
    };

    const syncChargeVisuals = () => {
      const c = clamp(charge, 0, 1);
      const active = c > 0.004 || isExecuting;
      portraitFrame.classList.toggle('is-charging', active);
      portraitFrame.classList.toggle('is-critical', c >= CRITICAL_THRESHOLD);
      portraitFrame.style.setProperty('--charge', c.toFixed(4));

      if (active) {
        portraitFrame.dataset.chargeDir = chargeDir;
        // Progressive morph between aligned Light & Dark portraits
        const eased = Math.pow(c, 0.88);
        if (darkImg) {
          darkImg.style.opacity = (chargeDir === 'to-dark' ? eased : 1 - eased).toFixed(4);
        }
        // Eclipse / radiance erosion peaks smoothly mid-charge, then clears crisply at 1.0
        const veil = Math.sin(c * Math.PI) * (chargeDir === 'to-dark' ? 0.62 : 0.56);
        portraitFrame.style.setProperty('--veil-op', veil.toFixed(4));
      } else {
        portraitFrame.removeAttribute('data-charge-dir');
        portraitFrame.style.setProperty('--veil-op', '0');
        if (darkImg) darkImg.style.opacity = '';
      }
      updatePortraitCursor();
    };

    const executeThemeBreak = () => {
      if (isExecuting) return;
      isExecuting = true;
      isHolding = false;
      charge = 1;
      const targetTheme = chargeDir === 'to-dark' ? 'dark' : 'light';
      portraitFrame.classList.add('is-executing', 'is-critical');
      syncChargeVisuals();

      // Hit-stop compression & burst flash
      scale = 0.942;
      vScale = 0;
      if (flashEl) {
        flashEl.classList.remove('is-burst');
        void flashEl.offsetWidth;
        flashEl.classList.add('is-burst');
      }

      execTimer = setTimeout(() => {
        const rect = portraitFrame.getBoundingClientRect();
        // Juicy elastic release bounce
        vScale = 4.65;
        vRotX = 0;
        vRotY = 0;
        cooldownUntil = performance.now() + EXEC_COOLDOWN_MS;
        isExecuting = false;

        switchThemeWithTransition(targetTheme, portraitFrame, {
          startRadius: Math.max(24, rect.width * 0.42),
          duration: 640,
          onBeforeCommit: () => clearChargeVisuals()
        });
        showToast(targetTheme === 'dark'
          ? (i18n.portraitToastDark || 'Switched to Dark Studio mode')
          : (i18n.portraitToastLight || 'Switched to Light Editorial mode'));
        ensureEngineLoop();
      }, HIT_STOP_MS);
    };

    const tickEngine = (now) => {
      const dt = lastTs ? Math.min(0.032, (now - lastTs) / 1000) : 0.016;
      lastTs = now;

      // 1. Sekiro posture accumulation / decay
      if (!isExecuting) {
        if (isHolding) {
          holdElapsed += dt;
          if (holdElapsed >= HOLD_DELAY) {
            charge = Math.min(1, charge + (HOLD_RATE_BASE + HOLD_RATE_ACCEL * charge) * dt);
          }
          if (charge >= 1) {
            executeThemeBreak();
          }
        } else if (charge > 0) {
          if (graceTimer > 0) {
            graceTimer = Math.max(0, graceTimer - dt);
          } else {
            const decay = (0.56 + 0.34 * (1 - charge)) * dt;
            charge = Math.max(0, charge - decay);
          }
        }
        syncChargeVisuals();
      }

      // 2. Underdamped spring physics (scale, 3D tilt, hover lift)
      const targetScale = isExecuting
        ? 0.942
        : isHolding
          ? (0.962 - charge * 0.024)
          : 1.0;
      const targetRotX = isHovered ? hoverRotX : 0;
      const targetRotY = isHovered ? hoverRotY : 0;
      const targetLift = (isHovered && !isHolding && !isExecuting) ? -2 : 0;

      const aScale = (targetScale - scale) * 440 - vScale * 19.5;
      vScale += aScale * dt;
      scale += vScale * dt;

      const aRotX = (targetRotX - rotX) * 280 - vRotX * 20;
      vRotX += aRotX * dt;
      rotX += vRotX * dt;

      const aRotY = (targetRotY - rotY) * 280 - vRotY * 20;
      vRotY += aRotY * dt;
      rotY += vRotY * dt;

      const aLift = (targetLift - liftY) * 260 - vLiftY * 20;
      vLiftY += aLift * dt;
      liftY += vLiftY * dt;

      // 3. Critical-zone micro tension shake (72% -> 100%)
      let shakeX = 0, shakeY = 0;
      if (charge >= CRITICAL_THRESHOLD && !isExecuting) {
        const crit = (charge - CRITICAL_THRESHOLD) / (1 - CRITICAL_THRESHOLD);
        const amp = 0.65 + crit * 2.1;
        shakeX = (Math.random() - 0.5) * 2 * amp;
        shakeY = (Math.random() - 0.5) * 2 * amp;
      }

      portraitFrame.classList.add('is-spring-active');
      portraitFrame.style.transform =
        `translate3d(${shakeX.toFixed(2)}px,${(liftY + shakeY).toFixed(2)}px,0) ` +
        `rotateX(${rotX.toFixed(2)}deg) rotateY(${rotY.toFixed(2)}deg) ` +
        `scale(${scale.toFixed(4)})`;

      const settled = (
        !isHolding &&
        !isExecuting &&
        charge <= 0.0005 &&
        Math.abs(scale - 1) < 0.0008 && Math.abs(vScale) < 0.005 &&
        Math.abs(rotX - targetRotX) < 0.04 && Math.abs(vRotX) < 0.08 &&
        Math.abs(rotY - targetRotY) < 0.04 && Math.abs(vRotY) < 0.08 &&
        Math.abs(liftY - targetLift) < 0.05 && Math.abs(vLiftY) < 0.1
      );

      if (settled) {
        engineRaf = null;
        lastTs = 0;
        if (!isHovered) {
          portraitFrame.classList.remove('is-spring-active');
          portraitFrame.style.transform = '';
        }
      } else {
        engineRaf = requestAnimationFrame(tickEngine);
      }
    };

    const ensureEngineLoop = () => {
      if (!engineRaf) {
        lastTs = 0;
        engineRaf = requestAnimationFrame(tickEngine);
      }
    };

    const applyStrike = (px, py, nx, ny, startHold) => {
      if (isExecuting || performance.now() < cooldownUntil) return;
      if (isReduced) {
        const targetTheme = isCurrentlyDark() ? 'light' : 'dark';
        switchThemeWithTransition(targetTheme, portraitFrame);
        return;
      }
      if (charge <= 0.004) {
        chargeDir = isCurrentlyDark() ? 'to-light' : 'to-dark';
      }
      charge = Math.min(1, charge + TAP_IMPULSE);
      graceTimer = GRACE_SECONDS;
      holdElapsed = 0;
      if (startHold) isHolding = true;

      // Tactile spring strike + eccentric 3D tilt impulse
      vScale -= 2.35;
      vRotX += ny * 110;
      vRotY -= nx * 110;

      triggerRipple(px, py);
      syncChargeVisuals();

      if (charge >= 1) {
        executeThemeBreak();
      }
      ensureEngineLoop();
    };

    const releaseHold = () => {
      if (!isHolding) return;
      isHolding = false;
      activePointerId = null;
      if (!isExecuting) {
        vScale += 1.35;
        ensureEngineLoop();
      }
    };

    portraitFrame.addEventListener('pointerenter', () => {
      isHovered = true;
      updatePortraitCursor();
    });

    portraitFrame.addEventListener('pointermove', (e) => {
      if (!isFinePointer || isReduced) return;
      const r = portraitFrame.getBoundingClientRect();
      const x = e.clientX - r.left;
      const y = e.clientY - r.top;
      portraitFrame.style.setProperty('--mx', `${x.toFixed(1)}px`);
      portraitFrame.style.setProperty('--my', `${y.toFixed(1)}px`);
      hoverRotX = ((y / r.height) - 0.5) * -9;
      hoverRotY = ((x / r.width) - 0.5) * 9;
      ensureEngineLoop();
    }, { passive: true });

    portraitFrame.addEventListener('pointerleave', () => {
      isHovered = false;
      hoverRotX = 0;
      hoverRotY = 0;
      ensureEngineLoop();
    });

    portraitFrame.addEventListener('pointerdown', (e) => {
      if (e.button !== 0 && e.pointerType === 'mouse') return;
      e.preventDefault();
      if (document.activeElement === portraitFrame) portraitFrame.blur();
      const r = portraitFrame.getBoundingClientRect();
      const px = clamp(e.clientX - r.left, 0, r.width);
      const py = clamp(e.clientY - r.top, 0, r.height);
      const nx = clamp((px / r.width - 0.5) * 2, -1, 1);
      const ny = clamp((py / r.height - 0.5) * 2, -1, 1);
      activePointerId = e.pointerId;
      try { portraitFrame.setPointerCapture(e.pointerId); } catch {}
      applyStrike(px, py, nx, ny, true);
    });

    portraitFrame.addEventListener('pointerup', (e) => {
      if (activePointerId !== null && e.pointerId !== activePointerId) return;
      try { portraitFrame.releasePointerCapture(e.pointerId); } catch {}
      releaseHold();
    });

    portraitFrame.addEventListener('pointercancel', releaseHold);
    window.addEventListener('blur', releaseHold);

    // Keyboard accessibility (Enter / Space tap or hold)
    portraitFrame.addEventListener('keydown', (e) => {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      e.preventDefault();
      if (e.repeat) return;
      const r = portraitFrame.getBoundingClientRect();
      applyStrike(r.width * 0.5, r.height * 0.5, 0, 0, true);
    });
    portraitFrame.addEventListener('keyup', (e) => {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      releaseHold();
    });
  }

  if (isFinePointer && !isReduced) {

    // Desktop Hover Peek Preview Card for internal paper links
    const peekEl = root.querySelector('#yp-peek');
    const peekImg = peekEl ? peekEl.querySelector('.yp-peek-thumb img') : null;
    const peekMethod = peekEl ? peekEl.querySelector('.yp-peek-method') : null;
    const peekStatus = peekEl ? peekEl.querySelector('.yp-peek-status') : null;
    const peekTitle = peekEl ? peekEl.querySelector('.yp-peek-title') : null;
    const peekDesc = peekEl ? peekEl.querySelector('.yp-peek-desc') : null;
    let peekTimer = null;
    let peekAnchor = null;

    const hidePeek = () => {
      clearTimeout(peekTimer);
      peekTimer = null;
      peekAnchor = null;
      if (peekEl) peekEl.classList.remove('is-open');
    };

    const showPeekFor = (anchor) => {
      if (!peekEl || modalOpenCount > 0) return;
      const href = anchor.getAttribute('href') || '';
      if (!href.startsWith('#yp-paper-')) return;
      const paperEl = root.querySelector(href);
      if (!paperEl) return;
      const key = paperEl.dataset.paper;
      const fig = figures[key];
      if (peekImg && fig) {
        peekImg.src = fig.thumb || fig.full;
        peekImg.alt = fig.alt || '';
      }
      if (peekMethod) peekMethod.textContent = (paperEl.querySelector('.yp-method')?.textContent || '').trim();
      if (peekStatus) peekStatus.textContent = (paperEl.querySelector('.yp-status')?.textContent || '').trim();
      if (peekTitle) peekTitle.textContent = (paperEl.querySelector('h3')?.textContent || '').trim();
      if (peekDesc) peekDesc.textContent = (paperEl.querySelector('.yp-summary')?.textContent || '').trim();

      const r = anchor.getBoundingClientRect();
      const pw = 320;
      const ph = 248;
      let left = r.left + r.width / 2 - pw / 2;
      left = clamp(left, 16, window.innerWidth - pw - 16);
      let top = r.top - ph - 12;
      if (top < 16) top = Math.min(window.innerHeight - ph - 16, r.bottom + 12);
      peekEl.style.left = `${left.toFixed(0)}px`;
      peekEl.style.top = `${top.toFixed(0)}px`;
      peekEl.classList.add('is-open');
    };

    if (peekEl) {
      root.addEventListener('pointerover', (e) => {
        const a = e.target.closest('a[href^="#yp-paper-"]');
        if (!a || a === peekAnchor) return;
        peekAnchor = a;
        clearTimeout(peekTimer);
        peekTimer = setTimeout(() => showPeekFor(a), 170);
      });
      root.addEventListener('pointerout', (e) => {
        if (!peekAnchor) return;
        const related = e.relatedTarget;
        if (!related || !peekAnchor.contains(related)) hidePeek();
      });
      window.addEventListener('wheel', hidePeek, { passive: true });
      root.addEventListener('click', hidePeek, { capture: true });
    }

    // Paper Hover Atmospheric Backdrop (Left Venue/Watermark × Right Cross-Stacked Manuscript Fan)
    const stageEl = root.querySelector('#yp-paper-stage');
    if (stageEl && Object.keys(backdrops).length) {
      const confImg = stageEl.querySelector('.yp-stage-conf-img');
      const wmEl = stageEl.querySelector('.yp-stage-watermark');
      const subEl = stageEl.querySelector('.yp-stage-submark');
      const sheets = [...stageEl.querySelectorAll('.yp-sheet')];
      const depthFactors = [0.55, 0.95, 1.35, 0.85, 0.65];
      const decodedCache = new Set();

      let activePaperId = null;
      let hoveredPaperId = null;
      let enterTimer = null;
      let leaveTimer = null;
      let renderToken = 0;

      const clearPaperStage = () => {
        clearTimeout(enterTimer);
        clearTimeout(leaveTimer);
        hoveredPaperId = null;
        activePaperId = null;
        renderToken++;
        stageEl.classList.remove('is-active', 'has-conf');
        sheets.forEach(s => {
          s.classList.remove('is-ready');
          s.style.setProperty('--px', '0px');
          s.style.setProperty('--py', '0px');
        });
      };

      const preloadUrl = (url) => {
        if (!url || decodedCache.has(url)) return Promise.resolve();
        return new Promise(resolve => {
          const im = new Image();
          im.decoding = 'async';
          im.onload = () => { decodedCache.add(url); resolve(); };
          im.onerror = () => resolve();
          im.src = url;
        });
      };

      const activatePaperStage = (paperId) => {
        if (modalOpenCount > 0 || window.innerWidth <= 1240) return;
        const cfg = backdrops[paperId];
        if (!cfg) { clearPaperStage(); return; }
        if (activePaperId === paperId && stageEl.classList.contains('is-active')) return;

        const token = ++renderToken;
        activePaperId = paperId;

        // Brief reset when switching between two papers so new stack fans in cleanly
        const wasActive = stageEl.classList.contains('is-active');
        if (wasActive) {
          stageEl.classList.remove('is-active');
          sheets.forEach(s => s.classList.remove('is-ready'));
        }

        // Order pages so Page 1 (title page) sits in center hero slot 2
        const pages = cfg.pages || [];
        const ordered = pages.length >= 5
          ? [pages[2], pages[1], pages[0], pages[3], pages[4]]
          : pages;

        const urlsToLoad = [...ordered];
        if (cfg.conf_banner) urlsToLoad.push(cfg.conf_banner);

        Promise.all(urlsToLoad.map(preloadUrl)).then(() => {
          if (token !== renderToken || activePaperId !== paperId || modalOpenCount > 0) return;

          if (wmEl) wmEl.textContent = cfg.watermark || '';
          if (subEl) subEl.textContent = cfg.submark || '';

          if (cfg.conf_banner && confImg) {
            confImg.src = cfg.conf_banner;
            stageEl.classList.add('has-conf');
          } else {
            stageEl.classList.remove('has-conf');
          }

          sheets.forEach((s, i) => {
            const img = s.querySelector('img');
            const src = ordered[i];
            if (img && src) {
              img.src = src;
              s.hidden = false;
              s.classList.add('is-ready');
            } else {
              s.hidden = true;
              s.classList.remove('is-ready');
            }
          });

          requestAnimationFrame(() => {
            if (token === renderToken && activePaperId === paperId) {
              stageEl.classList.add('is-active');
            }
          });
        });
      };

      root.addEventListener('pointerover', (e) => {
        if (modalOpenCount > 0 || window.innerWidth <= 1240) return;
        const paper = e.target.closest('.yp-paper');
        if (!paper) return;
        const pid = paper.dataset.paper;
        if (!pid || pid === hoveredPaperId) return;
        hoveredPaperId = pid;
        clearTimeout(leaveTimer);
        clearTimeout(enterTimer);
        const delay = stageEl.classList.contains('is-active') ? 90 : 165;
        enterTimer = setTimeout(() => activatePaperStage(pid), delay);
      });

      root.addEventListener('pointerout', (e) => {
        if (!hoveredPaperId) return;
        const fromPaper = e.target.closest('.yp-paper');
        if (!fromPaper) return;
        const toPaper = e.relatedTarget ? e.relatedTarget.closest('.yp-paper') : null;
        if (toPaper === fromPaper) return;
        if (!toPaper) {
          clearTimeout(enterTimer);
          hoveredPaperId = null;
          clearTimeout(leaveTimer);
          leaveTimer = setTimeout(clearPaperStage, 180);
        }
      });

      // Subtle layered parallax on the cross-stacked manuscript sheets
      window.addEventListener('pointermove', (e) => {
        if (!stageEl.classList.contains('is-active')) return;
        const nx = (e.clientX / window.innerWidth - 0.5) * 2;
        const ny = (e.clientY / window.innerHeight - 0.5) * 2;
        for (let i = 0; i < sheets.length; i++) {
          const d = depthFactors[i];
          sheets[i].style.setProperty('--px', `${(-nx * 10 * d).toFixed(1)}px`);
          sheets[i].style.setProperty('--py', `${(-ny * 12 * d).toFixed(1)}px`);
        }
      }, { passive: true });

      // Dismiss cleanly while scrolling or opening modals
      window.addEventListener('wheel', () => {
        if (activePaperId || hoveredPaperId) clearPaperStage();
      }, { passive: true });
      root.addEventListener('click', (e) => {
        if (e.target.closest('[data-open-figure],[data-open-cmd],[data-filter]')) clearPaperStage();
      }, { capture: true });
    }
  }

  /* ------------------------------------------------------------------------
     8. FLIP Paper Filtering + Sliding Underline
     ------------------------------------------------------------------------ */
  const filterBar = root.querySelector('.yp-filter-bar');
  const filterUnderline = root.querySelector('.yp-filter-underline');
  const filterCountEl = root.querySelector('.yp-filter-count');

  const moveFilterUnderline = (btn, immediate) => {
    if (!filterBar || !filterUnderline || !btn) return;
    if (immediate) filterUnderline.style.transition = 'none';
    filterUnderline.style.width = btn.offsetWidth + 'px';
    filterUnderline.style.transform = `translate3d(${btn.offsetLeft}px,0,0)`;
    filterBar.classList.add('has-underline');
    if (immediate) {
      filterUnderline.getBoundingClientRect();
      filterUnderline.style.transition = '';
    }
  };

  (() => {
    const activeFilter = root.querySelector('.yp-filter-btn[aria-pressed="true"]');
    if (activeFilter) moveFilterUnderline(activeFilter, true);
  })();

  const applyFilter = (mode) => {
    const papers = [...root.querySelectorAll('.yp-paper')];
    const firstRects = new Map();
    if (!isReduced) {
      papers.forEach(p => {
        if (!p.hidden) firstRects.set(p, p.getBoundingClientRect());
      });
    }

    let visibleCount = 0;
    const newlyShown = [];

    papers.forEach(el => {
      const g = el.dataset.statusGroup || 'inprogress';
      const shouldHide = mode !== 'all' && g !== mode;
      const wasHidden = el.hidden;
      el.hidden = shouldHide;
      if (!shouldHide) {
        visibleCount++;
        el.classList.add('is-revealed');
        if (wasHidden) newlyShown.push(el);
      }
    });

    root.querySelectorAll('.yp-subgroup-wrap').forEach(wrap => {
      const anyVis = [...wrap.querySelectorAll('.yp-paper')].some(p => !p.hidden);
      wrap.hidden = !anyVis;
    });

    if (filterCountEl) {
      filterCountEl.textContent = i18n.showingCount.replace('{n}', String(visibleCount));
    }

    root.querySelectorAll('[data-section-count]').forEach(badge => {
      const sec = root.querySelector('#' + badge.dataset.sectionCount);
      if (!sec) return;
      const cnt = [...sec.querySelectorAll('.yp-paper')].filter(p => !p.hidden).length;
      badge.textContent = i18n.sectionCount.replace('{n}', String(cnt).padStart(2, '0'));
    });

    root.querySelectorAll('[data-filter]').forEach(b => {
      const match = b.dataset.filter === mode;
      b.setAttribute('aria-pressed', String(match));
      if (match) moveFilterUnderline(b, false);
    });

    if (!isReduced) {
      // FLIP animate cards that stayed visible and shifted positions
      papers.forEach(p => {
        if (p.hidden || !firstRects.has(p)) return;
        const first = firstRects.get(p);
        const last = p.getBoundingClientRect();
        const dy = first.top - last.top;
        if (Math.abs(dy) > 1) {
          p.style.transition = 'none';
          p.style.transform = `translate3d(0,${dy}px,0)`;
          p.getBoundingClientRect();
          p.style.transition = 'transform .52s cubic-bezier(.16,1,.3,1)';
          p.style.transform = '';
          setTimeout(() => { p.style.transition = ''; }, 540);
        }
      });

      // Stagger entrance for newly revealed cards
      newlyShown.forEach((p, idx) => {
        p.classList.remove('is-filter-enter');
        p.style.animationDelay = `${Math.min(idx * 45, 240)}ms`;
        void p.offsetWidth;
        p.classList.add('is-filter-enter');
      });
    }

    refreshScrollMetrics();
    updateScrollVisuals();
  };

  /* ------------------------------------------------------------------------
     9. Studio Shared-Element Zoom/Pan Lightbox
     ------------------------------------------------------------------------ */
  const lb = root.querySelector('#yp-lightbox');
  const lbImg = lb ? lb.querySelector('.yp-lb-img') : null;
  const lbCanvas = lb ? lb.querySelector('.yp-lb-canvas') : null;
  const lbCounter = lb ? lb.querySelector('.yp-lb-counter') : null;
  const lbTitle = lb ? lb.querySelector('.yp-lb-title') : null;
  const lbCaption = lb ? lb.querySelector('.yp-lb-caption') : null;
  const lbZoomLabel = lb ? lb.querySelector('[data-lb-zoom-reset]') : null;

  let lbOpen = false;
  let lbGalleryName = 'papers';
  let lbIndex = 0;
  let lbTriggerEl = null;
  let zoom = 1, panX = 0, panY = 0;
  let dragging = false, dragStartX = 0, dragStartY = 0, basePanX = 0, basePanY = 0;

  const renderZoom = (smooth) => {
    if (!lbCanvas) return;
    lbCanvas.style.transition = smooth ? 'transform .32s cubic-bezier(.16,1,.3,1)' : 'none';
    lbCanvas.style.transform = `translate3d(${panX}px,${panY}px,0) scale(${zoom})`;
    lbCanvas.classList.toggle('is-zoomed', zoom > 1.02);
    if (lbZoomLabel) lbZoomLabel.textContent = `${Math.round(zoom * 100)}%`;
  };

  const resetZoom = (smooth = true) => {
    zoom = 1;
    panX = 0;
    panY = 0;
    renderZoom(smooth);
  };

  const loadLightboxIndex = (idx, animateFromRect) => {
    const g = galleries[lbGalleryName] || galleries.papers;
    if (!g.keys.length) return;
    lbIndex = (idx + g.keys.length) % g.keys.length;
    const key = g.keys[lbIndex];
    const f = g.map[key];
    if (!f || !lbImg) return;
    resetZoom(false);
    lbImg.classList.toggle('is-photo', g.isPhoto);
    lbImg.src = f.full;
    lbImg.alt = f.alt;
    if (lbCounter) lbCounter.textContent = `${String(lbIndex + 1).padStart(2, '0')} / ${String(g.keys.length).padStart(2, '0')}`;
    if (lbTitle) lbTitle.textContent = f.label;
    if (lbCaption) lbCaption.textContent = f.caption;

    if (animateFromRect && !isReduced && lbCanvas) {
      requestAnimationFrame(() => {
        const target = lbCanvas.getBoundingClientRect();
        if (target.width > 0 && target.height > 0) {
          const sx = animateFromRect.width / target.width;
          const sy = animateFromRect.height / target.height;
          const dx = (animateFromRect.left + animateFromRect.width / 2) - (target.left + target.width / 2);
          const dy = (animateFromRect.top + animateFromRect.height / 2) - (target.top + target.height / 2);
          lbCanvas.style.transition = 'none';
          lbCanvas.style.transform = `translate3d(${dx}px,${dy}px,0) scale(${Math.min(sx, sy)})`;
          lbCanvas.getBoundingClientRect();
          lbCanvas.style.transition = 'transform .46s cubic-bezier(.16,1,.3,1)';
          lbCanvas.style.transform = 'translate3d(0,0,0) scale(1)';
        }
      });
    }
  };

  const openLightbox = (key, triggerEl, galleryName = 'papers') => {
    if (!lb) return;
    const g = galleries[galleryName] || galleries.papers;
    const idx = g.keys.indexOf(key);
    if (idx === -1) return;
    lbGalleryName = galleryName;
    lbTriggerEl = triggerEl || root.querySelector(galleryName === 'papers' ? `[data-open-figure="${key}"]` : `[data-open-gallery="${key}"]`);
    const thumbImg = galleryName === 'papers'
      ? root.querySelector(`img[data-paper-image="${key}"]`)
      : (triggerEl ? triggerEl.querySelector('img') : null);
    const fromRect = thumbImg ? thumbImg.getBoundingClientRect() : null;

    if (!lbOpen) {
      lbOpen = true;
      modalOpenCount++;
      const cur = root.querySelector('.yp-cursor');
      if (cur) cur.classList.remove('is-visible', 'has-label', 'is-hover');
      lb.hidden = false;
      requestAnimationFrame(() => lb.classList.add('is-open'));
      document.documentElement.style.overflow = 'hidden';
    }
    loadLightboxIndex(idx, fromRect);
    const closeBtn = lb.querySelector('[data-lb-close]');
    if (closeBtn) closeBtn.focus({ preventScroll: true });
  };

  const closeLightbox = () => {
    if (!lb || !lbOpen) return;
    lbOpen = false;
    modalOpenCount = Math.max(0, modalOpenCount - 1);

    // Reverse FLIP back to the exact currently viewed thumbnail if visible in viewport
    const g = galleries[lbGalleryName] || galleries.papers;
    const activeKey = g.keys[lbIndex];
    let targetThumb = null;
    if (activeKey) {
      if (lbGalleryName === 'papers') {
        targetThumb = root.querySelector(`img[data-paper-image="${activeKey}"]`);
      } else {
        const btn = root.querySelector(`[data-open-gallery="${activeKey}"]`);
        targetThumb = btn ? btn.querySelector('img') : null;
      }
    }

    if (!isReduced && lbCanvas) {
      const toRect = targetThumb ? targetThumb.getBoundingClientRect() : null;
      const inView = toRect && toRect.width > 0 && toRect.height > 0 && toRect.bottom > 0 && toRect.top < window.innerHeight;
      if (inView) {
        // Compute destination transform relative to current unzoomed stage center
        resetZoom(false);
        const stageRect = lbCanvas.getBoundingClientRect();
        if (stageRect.width > 0 && stageRect.height > 0) {
          const sx = toRect.width / stageRect.width;
          const sy = toRect.height / stageRect.height;
          const dx = (toRect.left + toRect.width / 2) - (stageRect.left + stageRect.width / 2);
          const dy = (toRect.top + toRect.height / 2) - (stageRect.top + stageRect.height / 2);
          lbCanvas.style.transition = 'transform .34s cubic-bezier(.16,1,.3,1)';
          lbCanvas.style.transform = `translate3d(${dx.toFixed(1)}px,${dy.toFixed(1)}px,0) scale(${Math.min(sx, sy).toFixed(4)})`;
        }
      } else {
        lbCanvas.style.transition = 'transform .28s cubic-bezier(.16,1,.3,1)';
        lbCanvas.style.transform = `translate3d(${panX}px,${panY}px,0) scale(${(zoom * 0.92).toFixed(3)})`;
      }
    }

    lb.classList.remove('is-open');
    document.documentElement.style.overflow = '';
    setTimeout(() => {
      if (!lbOpen) {
        lb.hidden = true;
        if (lbCanvas) {
          lbCanvas.style.transition = 'none';
          lbCanvas.style.transform = '';
        }
      }
    }, 340);

    const focusBack = activeKey
      ? root.querySelector(lbGalleryName === 'papers' ? `[data-open-figure="${activeKey}"]` : `[data-open-gallery="${activeKey}"]`)
      : lbTriggerEl;
    if (focusBack) focusBack.focus({ preventScroll: true });
  };

  if (lb && lbCanvas) {
    lb.addEventListener('wheel', (e) => {
      if (!lbOpen) return;
      e.preventDefault();
      const step = e.deltaY < 0 ? 0.28 : -0.28;
      zoom = clamp(zoom + step, 1, 4);
      if (zoom <= 1.02) { zoom = 1; panX = 0; panY = 0; }
      renderZoom(true);
    }, { passive: false });

    lbCanvas.addEventListener('dblclick', (e) => {
      e.preventDefault();
      if (zoom > 1.2) {
        resetZoom(true);
      } else {
        zoom = 2.2;
        renderZoom(true);
      }
    });

    lbCanvas.addEventListener('pointerdown', (e) => {
      if (zoom <= 1.02) return;
      dragging = true;
      dragStartX = e.clientX;
      dragStartY = e.clientY;
      basePanX = panX;
      basePanY = panY;
      lbCanvas.classList.add('is-dragging');
      lbCanvas.setPointerCapture(e.pointerId);
    });

    lbCanvas.addEventListener('pointermove', (e) => {
      if (!dragging) return;
      panX = basePanX + (e.clientX - dragStartX);
      panY = basePanY + (e.clientY - dragStartY);
      renderZoom(false);
    });

    const endDrag = () => {
      if (!dragging) return;
      dragging = false;
      lbCanvas.classList.remove('is-dragging');
    };
    lbCanvas.addEventListener('pointerup', endDrag);
    lbCanvas.addEventListener('pointercancel', endDrag);

    lb.addEventListener('click', (e) => {
      if (e.target === lb || e.target.classList.contains('yp-lb-stage')) {
        closeLightbox();
      }
    });
  }

  /* ------------------------------------------------------------------------
     10. Global Command Palette (⌘K / Ctrl+K)
     ------------------------------------------------------------------------ */
  const cmdBackdrop = root.querySelector('#yp-cmd');
  const cmdInput = cmdBackdrop ? cmdBackdrop.querySelector('.yp-cmd-input') : null;
  const cmdList = cmdBackdrop ? cmdBackdrop.querySelector('.yp-cmd-list') : null;
  let cmdOpen = false;
  let cmdSelected = 0;
  let cmdFiltered = [];

  const buildCommandItems = () => {
    const items = [];
    // Papers
    root.querySelectorAll('.yp-paper').forEach(p => {
      const id = p.id;
      const method = (p.querySelector('.yp-method')?.textContent || '').trim();
      const title = (p.querySelector('h3')?.textContent || '').trim();
      const venue = (p.querySelector('.yp-venue')?.textContent || '').trim();
      const topics = (p.querySelector('.yp-topicline')?.textContent || '').trim();
      const status = (p.querySelector('.yp-status')?.textContent || '').trim();
      items.push({
        group: i18n.cmdGroupPapers,
        title: `${method} — ${title}`,
        sub: `${venue} · ${topics}`,
        tag: status,
        search: `${method} ${title} ${venue} ${topics} ${status}`.toLowerCase(),
        run: () => jumpToElement(p, true)
      });
    });

    // Software & Tools
    root.querySelectorAll('.yp-software-row').forEach(row => {
      const name = (row.querySelector('.yp-software-name')?.textContent || '').trim();
      const desc = (row.querySelector('.yp-software-desc')?.textContent || '').trim();
      const stack = (row.querySelector('.yp-stack-tag')?.textContent || '').trim();
      const href = row.querySelector('.yp-software-name')?.getAttribute('href');
      items.push({
        group: i18n.cmdGroupSoftware,
        title: name,
        sub: `${desc} · ${stack}`,
        tag: i18n.cmdTagCode,
        search: `${name} ${desc} ${stack} software`.toLowerCase(),
        run: () => { if (href) window.open(href, '_blank', 'noopener,noreferrer'); }
      });
    });

    root.querySelectorAll('.yp-tool').forEach(tool => {
      const name = (tool.querySelector('h3')?.textContent || '').trim();
      const desc = (tool.querySelector('p:not(.yp-tool-label)')?.textContent || '').trim();
      const href = tool.querySelector('.yp-tool-links a')?.getAttribute('href');
      items.push({
        group: i18n.cmdGroupSoftware,
        title: name,
        sub: desc,
        tag: i18n.cmdTagTool,
        search: `${name} ${desc} windows hud tool`.toLowerCase(),
        run: () => { if (href) window.open(href, '_blank', 'noopener,noreferrer'); }
      });
    });

    // Academic Activities & Patents
    root.querySelectorAll('.yp-tl-item').forEach(item => {
      const acronym = (item.querySelector('.yp-conf-acronym')?.textContent || '').trim();
      const loc = (item.querySelector('.yp-conf-loc')?.textContent || '').trim();
      const role = (item.querySelector('.yp-role-pill')?.textContent || '').trim();
      const date = (item.querySelector('.yp-tl-date')?.textContent || '').trim();
      const work = (item.querySelector('.yp-work-chip')?.textContent || '').trim();
      const card = item.querySelector('.yp-conf-card');
      items.push({
        group: i18n.cmdGroupActivities,
        title: `${acronym} — ${loc}`,
        sub: `${date} · ${role}${work ? ' · ' + work : ''}`,
        tag: role,
        search: `${acronym} ${loc} ${role} ${date} ${work} conference activity 会议`.toLowerCase(),
        run: () => jumpToElement(card || item, true)
      });
    });

    root.querySelectorAll('.yp-patent-card').forEach(card => {
      const num = (card.querySelector('.yp-patent-num')?.textContent || '').replace('↗', '').trim();
      const title = (card.querySelector('.yp-patent-title')?.textContent || '').trim();
      const status = (card.querySelector('.yp-status')?.textContent || '').trim();
      items.push({
        group: i18n.cmdGroupPatents,
        title: `${num} — ${title}`,
        sub: status,
        tag: status,
        search: `${num} ${title} ${status} patent 专利`.toLowerCase(),
        run: () => jumpToElement(card, true)
      });
    });

    // Quick Actions
    items.push(
      {
        group: i18n.cmdGroupActions,
        title: i18n.cmdCopyEmail,
        sub: 'yihe_csu@csu.edu.cn',
        tag: 'Copy',
        search: 'email copy mail contact 邮箱 复制'.toLowerCase(),
        run: () => copyText('yihe_csu@csu.edu.cn', i18n.copiedEmail.replace('{addr}', 'yihe_csu@csu.edu.cn'))
      },
      {
        group: i18n.cmdGroupActions,
        title: i18n.cmdThemeDark,
        sub: 'Dark / Light / Auto',
        tag: 'Theme',
        search: 'dark theme night mode 深色 暗黑 主题'.toLowerCase(),
        run: () => switchThemeWithTransition('dark', root.querySelector('[data-theme-choice="dark"]'))
      },
      {
        group: i18n.cmdGroupActions,
        title: i18n.cmdThemeLight,
        sub: 'Light / Ivory Swiss Gallery',
        tag: 'Theme',
        search: 'light theme day mode 浅色 亮色 主题'.toLowerCase(),
        run: () => switchThemeWithTransition('light', root.querySelector('[data-theme-choice="light"]'))
      },
      {
        group: i18n.cmdGroupActions,
        title: i18n.cmdMorphField,
        sub: i18n.fieldSpatial + ' ↔ ' + i18n.fieldNetwork,
        tag: 'Canvas',
        search: 'canvas field morph spatial network topology 背景 拓扑'.toLowerCase(),
        run: () => {
          const next = fieldMode === 'spatial' ? 'network' : 'spatial';
          setFieldMode(next);
          smoothScrollTo(0);
          showToast(next === 'network' ? i18n.fieldNetwork : i18n.fieldSpatial);
        }
      },
      {
        group: i18n.cmdGroupActions,
        title: i18n.cmdReplayIntro || 'Replay opening choreography',
        sub: 'FLIP Dock × Swiss Axis',
        tag: 'Intro',
        search: 'intro opening choreography replay animation preloader 开场 动画 重播'.toLowerCase(),
        run: () => { if (replayIntro) replayIntro(); }
      },
      {
        group: i18n.cmdGroupActions,
        title: i18n.cmdSwitchLang,
        sub: i18n.switchLangHref,
        tag: 'Lang',
        search: 'language chinese english 中文 英文 语言'.toLowerCase(),
        run: () => { window.location.href = i18n.switchLangHref; }
      }
    );

    return items;
  };

  const allCmdItems = buildCommandItems();

  const renderCmdList = (query) => {
    if (!cmdList) return;
    const q = (query || '').trim().toLowerCase();
    cmdFiltered = q
      ? allCmdItems.filter(it => it.search.includes(q))
      : allCmdItems;
    cmdSelected = 0;

    if (!cmdFiltered.length) {
      cmdList.innerHTML = `<div class="yp-cmd-empty">${escapeHtml(i18n.cmdEmpty)}</div>`;
      return;
    }

    let html = '';
    let lastGroup = '';
    cmdFiltered.forEach((it, idx) => {
      if (it.group !== lastGroup) {
        lastGroup = it.group;
        html += `<div class="yp-cmd-group">${escapeHtml(it.group)}</div>`;
      }
      html += `<button type="button" class="yp-cmd-item${idx === 0 ? ' is-selected' : ''}" data-cmd-idx="${idx}">
        <span class="yp-cmd-item-main">
          <span class="yp-cmd-item-title">${escapeHtml(it.title)}</span>
          <span class="yp-cmd-item-sub">${escapeHtml(it.sub)}</span>
        </span>
        <span class="yp-cmd-tag">${escapeHtml(it.tag)}</span>
      </button>`;
    });
    cmdList.innerHTML = html;
  };

  const highlightCmd = (idx) => {
    if (!cmdList || !cmdFiltered.length) return;
    cmdSelected = (idx + cmdFiltered.length) % cmdFiltered.length;
    const els = cmdList.querySelectorAll('.yp-cmd-item');
    els.forEach((el, i) => {
      el.classList.toggle('is-selected', i === cmdSelected);
      if (i === cmdSelected) el.scrollIntoView({ block: 'nearest' });
    });
  };

  const openCmd = () => {
    if (!cmdBackdrop || cmdOpen) return;
    cmdOpen = true;
    modalOpenCount++;
    const cur = root.querySelector('.yp-cursor');
    if (cur) cur.classList.remove('is-visible', 'has-label', 'is-hover');
    cmdBackdrop.hidden = false;
    if (cmdInput) cmdInput.value = '';
    renderCmdList('');
    requestAnimationFrame(() => {
      cmdBackdrop.classList.add('is-open');
      if (cmdInput) cmdInput.focus();
    });
  };

  const closeCmd = () => {
    if (!cmdBackdrop || !cmdOpen) return;
    cmdOpen = false;
    modalOpenCount = Math.max(0, modalOpenCount - 1);
    cmdBackdrop.classList.remove('is-open');
    setTimeout(() => {
      if (!cmdOpen) cmdBackdrop.hidden = true;
    }, 260);
  };

  if (cmdInput) {
    cmdInput.addEventListener('input', () => renderCmdList(cmdInput.value));
    cmdInput.addEventListener('keydown', (e) => {
      if (e.key === 'ArrowDown') { e.preventDefault(); highlightCmd(cmdSelected + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); highlightCmd(cmdSelected - 1); }
      else if (e.key === 'Enter') {
        e.preventDefault();
        const item = cmdFiltered[cmdSelected];
        if (item) { closeCmd(); setTimeout(() => item.run(), 90); }
      }
    });
  }
  if (cmdBackdrop) {
    cmdBackdrop.addEventListener('click', (e) => {
      if (e.target === cmdBackdrop) closeCmd();
    });
  }

  /* ------------------------------------------------------------------------
     11. Global Click & Keyboard Event Delegation
     ------------------------------------------------------------------------ */
  root.addEventListener('click', (event) => {
    const theme = event.target.closest('[data-theme-choice]');
    if (theme) {
      switchThemeWithTransition(theme.dataset.themeChoice, theme);
      return;
    }

    const fieldChoice = event.target.closest('[data-field-choice]');
    if (fieldChoice) {
      setFieldMode(fieldChoice.dataset.fieldChoice);
      return;
    }

    const openCmdBtn = event.target.closest('[data-open-cmd]');
    if (openCmdBtn) {
      openCmd();
      return;
    }

    const replayBtn = event.target.closest('[data-replay-intro]');
    if (replayBtn) {
      if (replayIntro) replayIntro();
      return;
    }

    const cmdItem = event.target.closest('[data-cmd-idx]');
    if (cmdItem) {
      const idx = Number(cmdItem.dataset.cmdIdx);
      const item = cmdFiltered[idx];
      if (item) { closeCmd(); setTimeout(() => item.run(), 90); }
      return;
    }

    const filt = event.target.closest('[data-filter]');
    if (filt) {
      applyFilter(filt.dataset.filter);
      return;
    }

    const emailBtn = event.target.closest('[data-copy-email]');
    if (emailBtn) {
      const addr = emailBtn.dataset.copyEmail;
      copyText(addr, i18n.copiedEmail.replace('{addr}', addr), emailBtn);
      return;
    }

    const bibToggle = event.target.closest('[data-toggle-bib]');
    if (bibToggle) {
      const wrap = root.querySelector('#yp-bib-' + bibToggle.dataset.toggleBib);
      if (wrap) {
        const nextOpen = !wrap.classList.contains('is-open');
        wrap.classList.toggle('is-open', nextOpen);
        wrap.setAttribute('aria-hidden', String(!nextOpen));
        bibToggle.setAttribute('aria-expanded', String(nextOpen));
        setTimeout(refreshScrollMetrics, 440);
      }
      return;
    }

    const bibCopy = event.target.closest('[data-copy-bib]');
    if (bibCopy) {
      const wrap = root.querySelector('#yp-bib-' + bibCopy.dataset.copyBib);
      if (wrap) {
        const pre = wrap.querySelector('pre');
        if (pre) copyText(pre.textContent, i18n.copiedBib, bibCopy);
      }
      return;
    }

    const patCopy = event.target.closest('[data-copy-patent]');
    if (patCopy) {
      const num = patCopy.dataset.copyPatent;
      copyText(num, i18n.copiedPatent.replace('{num}', num), patCopy);
      return;
    }

    const openFig = event.target.closest('[data-open-figure]');
    if (openFig) {
      openLightbox(openFig.dataset.openFigure, openFig, 'papers');
      return;
    }

    const openGal = event.target.closest('[data-open-gallery]');
    if (openGal) {
      openLightbox(openGal.dataset.openGallery, openGal, 'activities');
      return;
    }

    if (event.target.closest('[data-lb-close]')) { closeLightbox(); return; }
    if (event.target.closest('[data-lb-prev]')) { loadLightboxIndex(lbIndex - 1); return; }
    if (event.target.closest('[data-lb-next]')) { loadLightboxIndex(lbIndex + 1); return; }
    if (event.target.closest('[data-lb-zoom-in]')) { zoom = clamp(zoom + 0.45, 1, 4); renderZoom(true); return; }
    if (event.target.closest('[data-lb-zoom-out]')) { zoom = clamp(zoom - 0.45, 1, 4); if (zoom <= 1.02) { zoom = 1; panX = 0; panY = 0; } renderZoom(true); return; }
    if (event.target.closest('[data-lb-zoom-reset]')) { resetZoom(true); return; }

    if (event.target.closest('[data-btt]')) {
      hideJumpBack();
      smoothScrollTo(0, 9.5);
      return;
    }

    if (event.target.closest('[data-jump-back]')) {
      if (jumpBackState) {
        const backY = jumpBackState.y;
        hideJumpBack();
        smoothScrollTo(backY, 9.5);
      }
      return;
    }

    // Smooth internal anchor navigation
    const anchor = event.target.closest('a[href^="#"]');
    if (anchor) {
      const href = anchor.getAttribute('href');
      if (href && href.length > 1) {
        const targetEl = root.querySelector(href);
        if (targetEl) {
          event.preventDefault();
          const shouldPulse = targetEl.classList.contains('yp-paper') || targetEl.classList.contains('yp-conf-card') || targetEl.classList.contains('yp-patent-card') || targetEl.classList.contains('yp-tool');
          jumpToElement(targetEl, shouldPulse, anchor);
        }
      }
    }
  });

  window.addEventListener('keydown', (e) => {
    if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
      e.preventDefault();
      if (lbOpen) closeLightbox();
      cmdOpen ? closeCmd() : openCmd();
      return;
    }
    if (e.key === '/' && !cmdOpen && !lbOpen && !/INPUT|TEXTAREA/.test(document.activeElement?.tagName || '')) {
      e.preventDefault();
      openCmd();
      return;
    }
    if (e.key === 'Escape') {
      if (cmdOpen) { e.preventDefault(); closeCmd(); return; }
      if (lbOpen) { e.preventDefault(); closeLightbox(); return; }
    }
    if (lbOpen) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); loadLightboxIndex(lbIndex - 1); }
      else if (e.key === 'ArrowRight') { e.preventDefault(); loadLightboxIndex(lbIndex + 1); }
      else if (e.key === '+' || e.key === '=') { e.preventDefault(); zoom = clamp(zoom + 0.45, 1, 4); renderZoom(true); }
      else if (e.key === '-') { e.preventDefault(); zoom = clamp(zoom - 0.45, 1, 4); if (zoom <= 1.02) { zoom = 1; panX = 0; panY = 0; } renderZoom(true); }
      else if (e.key === '0') { e.preventDefault(); resetZoom(true); }
    }
  });

  window.addEventListener('resize', () => {
    syncAllThumbs(true);
    const activeNav = root.querySelector('.yp-nav a.is-active');
    if (activeNav) moveNavIndicator(activeNav, true);
    const activeFilt = root.querySelector('.yp-filter-btn[aria-pressed="true"]');
    if (activeFilt) moveFilterUnderline(activeFilt, true);
    refreshScrollMetrics();
    updateScrollVisuals();
  }, { passive: true });

  window.addEventListener('load', () => {
    refreshScrollMetrics();
    updateScrollVisuals();
  }, { passive: true });

  /* ------------------------------------------------------------------------
     12. Studio Opening Choreography (FLIP Entity Dock × Swiss 1px Drafting Axis)
     ------------------------------------------------------------------------ */
  (() => {
    const introEl = root.querySelector('#yp-intro');
    if (!introEl || isReduced) {
      document.documentElement.classList.remove('yp-intro-active', 'yp-intro-docking');
      root.classList.add('is-loaded');
      return;
    }

    const curtain = introEl.querySelector('.yp-intro-curtain');
    const axis = introEl.querySelector('.yp-intro-axis');
    const mark = introEl.querySelector('.yp-intro-mark');
    const portraitBox = introEl.querySelector('.yp-intro-portrait');
    const darkLayer = introEl.querySelector('.yp-intro-img-dark');
    const lightLayer = introEl.querySelector('.yp-intro-img-light');
    const shutter = introEl.querySelector('.yp-intro-shutter');
    const meta = introEl.querySelector('.yp-intro-meta');
    const skipHint = introEl.querySelector('.yp-intro-skip');

    const targetPortrait = root.querySelector('.yp-portrait-frame');
    const targetMark = root.querySelector('.yp-wordmark .yp-mark');
    const targetTopline = root.querySelector('.yp-topline');

    let introRunning = false;
    let introRunId = 0;
    let activeAnims = [];
    let activeTimers = [];

    const clearIntroTimers = () => {
      activeTimers.forEach(id => clearTimeout(id));
      activeTimers = [];
    };

    const cancelIntroAnims = () => {
      activeAnims.forEach(a => { try { a.cancel(); } catch {} });
      activeAnims = [];
    };

    const trackAnim = (anim) => {
      if (anim) activeAnims.push(anim);
      return anim;
    };

    const waitMs = (ms) => new Promise(resolve => {
      const id = setTimeout(resolve, ms);
      activeTimers.push(id);
    });

    const decodeImg = (img) => {
      if (!img) return Promise.resolve();
      if (img.complete && img.naturalWidth > 0) {
        return typeof img.decode === 'function' ? img.decode().catch(() => {}) : Promise.resolve();
      }
      return new Promise(resolve => {
        const done = () => resolve();
        img.addEventListener('load', done, { once: true });
        img.addEventListener('error', done, { once: true });
      });
    };

    const restoreTargets = () => {
      if (targetPortrait) targetPortrait.style.visibility = '';
      if (targetMark) targetMark.style.visibility = '';
    };

    const finishIntro = (skipped) => {
      if (!introRunning && !document.documentElement.classList.contains('yp-intro-active')) return;
      introRunId++;
      introRunning = false;
      clearIntroTimers();
      cancelIntroAnims();
      restoreTargets();

      introCanvasTarget = 0;
      if (skipped) introCanvasGather = 0;

      modalOpenCount = Math.max(0, modalOpenCount - 1);
      document.documentElement.classList.remove('yp-intro-active');
      root.classList.add('is-loaded');

      // Keep docking stabilization briefly if skipped mid-flight, then clear cleanly
      const clearDockId = setTimeout(() => {
        document.documentElement.classList.remove('yp-intro-docking');
        syncAllThumbs(true);
        const activeNav = root.querySelector('.yp-nav a.is-active');
        if (activeNav) moveNavIndicator(activeNav, true);
        const activeFilt = root.querySelector('.yp-filter-btn[aria-pressed="true"]');
        if (activeFilt) moveFilterUnderline(activeFilt, true);
        refreshScrollMetrics();
        updateScrollVisuals();
      }, skipped ? 30 : 420);
      activeTimers.push(clearDockId);

      try { sessionStorage.setItem('yihe_intro_seen', '1'); } catch {}
    };

    const handleSkip = (e) => {
      if (!introRunning) return;
      if (e.type === 'keydown' && !['Escape', ' ', 'Enter'].includes(e.key)) return;
      e.preventDefault();
      finishIntro(true);
    };

    introEl.addEventListener('pointerdown', handleSkip);
    window.addEventListener('wheel', (e) => {
      if (introRunning) { e.preventDefault(); finishIntro(true); }
    }, { passive: false });
    window.addEventListener('keydown', handleSkip);

    const runIntroSequence = async (isReplay) => {
      if (introRunning) return;
      const runId = ++introRunId;
      introRunning = true;
      clearIntroTimers();
      cancelIntroAnims();

      // Ensure top-of-page coordinates for pixel-exact FLIP docking
      if (isReplay) {
        stopSmoothScroll();
        window.scrollTo({ top: 0, behavior: 'instant' });
        updateScrollVisuals(0);
        root.classList.remove('is-loaded');
      }

      modalOpenCount++;
      introCanvasGather = 1;
      introCanvasTarget = 1;

      document.documentElement.classList.add('yp-intro-active', 'yp-intro-docking');
      if (targetPortrait) targetPortrait.style.visibility = 'hidden';
      if (targetMark) targetMark.style.visibility = 'hidden';

      // Reset intro layer base styles cleanly before animating
      if (curtain) { curtain.style.opacity = '1'; curtain.style.clipPath = 'inset(0 0 0% 0)'; }
      if (axis) { axis.style.opacity = '1'; axis.style.transform = 'scaleX(0)'; }
      if (mark) { mark.style.opacity = '0'; mark.style.transform = 'scale(0.4)'; }
      if (portraitBox) {
        portraitBox.style.opacity = '0';
        portraitBox.style.transform = 'translate3d(0,0,0) scale(1.06)';
        portraitBox.style.clipPath = 'inset(14% 0 14% 0 round 14px)';
      }
      if (darkLayer) darkLayer.style.opacity = '';
      if (meta) { meta.style.opacity = '0'; meta.style.transform = 'translate3d(-50%,10px,0)'; }
      if (skipHint) skipHint.style.opacity = '0';

      // Force synchronous layout so Web Animations start from clean state
      introEl.getBoundingClientRect();

      const EXPO_IO = 'cubic-bezier(0.76, 0, 0.24, 1)';
      const EXPO_OUT = 'cubic-bezier(0.16, 1, 0.3, 1)';

      // BEAT 1 (0ms – 420ms): Swiss 1px Drafting Axis + Viewfinder Portrait + Optical Dual-Theme Glimpse
      if (axis) {
        trackAnim(axis.animate(
          [{ transform: 'scaleX(0)' }, { transform: 'scaleX(1)' }],
          { duration: 360, easing: EXPO_IO, fill: 'forwards' }
        ));
      }
      if (portraitBox) {
        trackAnim(portraitBox.animate(
          [
            { opacity: 0, clipPath: 'inset(16% 0 16% 0 round 14px)', transform: 'translate3d(0,0,0) scale(1.07)' },
            { opacity: 1, clipPath: 'inset(0% 0 0% 0 round 14px)', transform: 'translate3d(0,0,0) scale(1)' }
          ],
          { duration: 340, delay: 40, easing: EXPO_OUT, fill: 'forwards' }
        ));
      }
      if (mark) {
        trackAnim(mark.animate(
          [
            { opacity: 0, transform: 'scale(0.35)' },
            { opacity: 1, transform: 'scale(1)' }
          ],
          { duration: 280, delay: 110, easing: EXPO_OUT, fill: 'forwards' }
        ));
      }
      if (meta) {
        trackAnim(meta.animate(
          [
            { opacity: 0, transform: 'translate3d(-50%,10px,0)' },
            { opacity: 1, transform: 'translate3d(-50%,0,0)' }
          ],
          { duration: 320, delay: 120, easing: EXPO_OUT, fill: 'forwards' }
        ));
      }
      if (skipHint) {
        trackAnim(skipHint.animate(
          [{ opacity: 0 }, { opacity: 0.58 }],
          { duration: 300, delay: 220, easing: 'ease-out', fill: 'forwards' }
        ));
      }

      // Signature 110ms Dual-Portrait Optical Glimpse (foreshadows the Sekiro Light/Dark portrait easter egg)
      const darkNow = isCurrentlyDark();
      if (darkLayer) {
        const baseOp = darkNow ? 1 : 0;
        const flashOp = darkNow ? 0.14 : 0.86;
        trackAnim(darkLayer.animate(
          [
            { opacity: baseOp },
            { opacity: flashOp, offset: 0.36 },
            { opacity: flashOp, offset: 0.62 },
            { opacity: baseOp }
          ],
          { duration: 150, delay: 220, easing: 'ease-in-out', fill: 'none' }
        ));
      }
      if (shutter) {
        trackAnim(shutter.animate(
          [
            { opacity: 0, transform: 'translate3d(-115%,0,0)' },
            { opacity: 0.85, transform: 'translate3d(0%,0,0)', offset: 0.5 },
            { opacity: 0, transform: 'translate3d(115%,0,0)' }
          ],
          { duration: 220, delay: 195, easing: 'ease-in-out', fill: 'none' }
        ));
      }

      // Gate Beat 2 on real font + dual-portrait decode (min 410ms, max 950ms so never stalls)
      const assetsReady = Promise.all([
        document.fonts ? document.fonts.ready.catch(() => {}) : Promise.resolve(),
        decodeImg(lightLayer),
        decodeImg(darkLayer)
      ]);
      await Promise.all([
        waitMs(410),
        Promise.race([assetsReady, waitMs(950)])
      ]);

      if (runId !== introRunId || !introRunning) return;

      // BEAT 2 (~410ms – 990ms): True Dual-Entity FLIP Dock + Axis-to-Header Dock + Canvas Bloom
      const pStart = portraitBox ? portraitBox.getBoundingClientRect() : null;
      const pEnd = targetPortrait ? targetPortrait.getBoundingClientRect() : null;
      const mStart = mark ? mark.getBoundingClientRect() : null;
      const mEnd = targetMark ? targetMark.getBoundingClientRect() : null;
      const aStart = axis ? axis.getBoundingClientRect() : null;
      const tEnd = targetTopline ? targetTopline.getBoundingClientRect() : null;

      const FLIP_DUR = 580;

      // 1. Portrait FLIP flight to real .yp-portrait-frame slot
      if (portraitBox && pStart && pEnd && pStart.width > 0 && pEnd.width > 0) {
        const dx = (pEnd.left + pEnd.width / 2) - (pStart.left + pStart.width / 2);
        const dy = (pEnd.top + pEnd.height / 2) - (pStart.top + pStart.height / 2);
        const sx = pEnd.width / pStart.width;
        const sy = pEnd.height / pStart.height;
        trackAnim(portraitBox.animate(
          [
            { transform: 'translate3d(0,0,0) scale(1)', boxShadow: '0 24px 64px rgba(16,24,38,0.16)' },
            { transform: `translate3d(${dx.toFixed(2)}px,${dy.toFixed(2)}px,0) scale(${sx.toFixed(4)},${sy.toFixed(4)})`, boxShadow: '0 10px 28px rgba(16,24,38,0.10)' }
          ],
          { duration: FLIP_DUR, easing: EXPO_IO, fill: 'forwards' }
        ));
      }

      // 2. Brand Cobalt Mark FLIP flight to real .yp-wordmark .yp-mark slot
      if (mark && mStart && mEnd && mStart.width > 0) {
        const mdx = (mEnd.left + mEnd.width / 2) - (mStart.left + mStart.width / 2);
        const mdy = (mEnd.top + mEnd.height / 2) - (mStart.top + mStart.height / 2);
        trackAnim(mark.animate(
          [
            { transform: 'translate3d(0,0,0) scale(1)' },
            { transform: `translate3d(${mdx.toFixed(2)}px,${mdy.toFixed(2)}px,0) scale(1)` }
          ],
          { duration: FLIP_DUR, easing: EXPO_IO, fill: 'forwards' }
        ));
      }

      // 3. Swiss 1px Drafting Axis glides upward to dock flush with .yp-topline bottom hairline
      if (axis && aStart && tEnd && aStart.width > 0) {
        const ady = tEnd.bottom - aStart.top;
        const asx = tEnd.width / aStart.width;
        trackAnim(axis.animate(
          [
            { transform: 'translate3d(0,0,0) scaleX(1)', opacity: 1 },
            { transform: `translate3d(0,${ady.toFixed(2)}px,0) scaleX(${asx.toFixed(4)})`, opacity: 0.9 }
          ],
          { duration: FLIP_DUR, easing: EXPO_IO, fill: 'forwards' }
        ));
      }

      // 4. Dismiss metadata & skip hint crisply, lift Swiss curtain upward
      if (meta) {
        trackAnim(meta.animate(
          [
            { opacity: 1, transform: 'translate3d(-50%,0,0)' },
            { opacity: 0, transform: 'translate3d(-50%,-8px,0)' }
          ],
          { duration: 200, easing: 'ease-in', fill: 'forwards' }
        ));
      }
      if (skipHint) {
        trackAnim(skipHint.animate(
          [{ opacity: 0.58 }, { opacity: 0 }],
          { duration: 160, easing: 'ease-in', fill: 'forwards' }
        ));
      }
      if (curtain) {
        trackAnim(curtain.animate(
          [
            { clipPath: 'inset(0 0 0% 0)' },
            { clipPath: 'inset(0 0 100% 0)' }
          ],
          { duration: 540, delay: 30, easing: EXPO_IO, fill: 'forwards' }
        ));
      }

      // 5. Release Hero Canvas nodes to bloom outward into left/right architectural wings
      const bloomId = setTimeout(() => {
        if (runId !== introRunId) return;
        introCanvasTarget = 0;
      }, 120);
      activeTimers.push(bloomId);

      // BEAT 3: Stagger in Hero editorial typography while portrait sweeps into top-right slot
      const revealId = setTimeout(() => {
        if (runId !== introRunId) return;
        root.classList.add('is-loaded');
      }, 240);
      activeTimers.push(revealId);

      // Exact landing frame handoff (580ms): swap visibility cleanly & unlock inertial scroll
      await waitMs(FLIP_DUR);
      if (runId !== introRunId || !introRunning) return;

      restoreTargets();
      if (targetPortrait) {
        targetPortrait.animate(
          [{ transform: 'scale(1.012)' }, { transform: 'scale(1)' }],
          { duration: 260, easing: EXPO_OUT }
        );
      }
      finishIntro(false);
    };

    replayIntro = () => {
      if (isReduced) return;
      runIntroSequence(true);
    };

    if (document.documentElement.classList.contains('yp-intro-active')) {
      runIntroSequence(false);
    }
  })();

  /* ------------------------------------------------------------------------
     13. Studio Colophon Live Clock (Changsha, CN · Asia/Shanghai · UTC+8)
     ------------------------------------------------------------------------ */
  (() => {
    const clockEl = root.querySelector('[data-live-clock]');
    if (!clockEl) return;
    let clockVisible = false;
    let clockTimer = null;

    const fmt = (() => {
      try {
        return new Intl.DateTimeFormat('en-GB', {
          timeZone: 'Asia/Shanghai',
          hour: '2-digit',
          minute: '2-digit',
          second: '2-digit',
          hour12: false
        });
      } catch {
        return null;
      }
    })();

    const renderClock = () => {
      const now = new Date();
      if (fmt) {
        clockEl.textContent = fmt.format(now);
      } else {
        const utcMs = now.getTime() + now.getTimezoneOffset() * 60000;
        const cst = new Date(utcMs + 8 * 3600000);
        const pad = (n) => String(n).padStart(2, '0');
        clockEl.textContent = `${pad(cst.getHours())}:${pad(cst.getMinutes())}:${pad(cst.getSeconds())}`;
      }
    };

    const scheduleClock = () => {
      clearTimeout(clockTimer);
      clockTimer = null;
      if (!clockVisible || document.hidden) return;
      renderClock();
      const delay = 1000 - (Date.now() % 1000) + 15;
      clockTimer = setTimeout(scheduleClock, delay);
    };

    renderClock();
    if ('IntersectionObserver' in window) {
      const obs = new IntersectionObserver(entries => {
        clockVisible = entries[0].isIntersecting;
        if (clockVisible && !document.hidden) scheduleClock();
        else { clearTimeout(clockTimer); clockTimer = null; }
      }, { threshold: 0.01 });
      obs.observe(clockEl);
    } else {
      clockVisible = true;
      scheduleClock();
    }
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        clearTimeout(clockTimer);
        clockTimer = null;
      } else if (clockVisible) {
        scheduleClock();
      }
    });
  })();
})();
