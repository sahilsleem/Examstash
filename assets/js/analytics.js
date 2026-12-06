/**
 * ExamStash Analytics, Scroll Reveals, Spotlight Search & Pro Paper Reader
 */
(function () {
  const GA_MEASUREMENT_ID = 'G-TXYTNH3J3L';
  if (GA_MEASUREMENT_ID) {
    const s = document.createElement('script');
    s.async = true;
    s.src = `https://www.googletagmanager.com/gtag/js?id=${GA_MEASUREMENT_ID}`;
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    function gtag() { dataLayer.push(arguments); }
    window.gtag = gtag;
    gtag('js', new Date());
    gtag('config', GA_MEASUREMENT_ID);
  }
  function trackEvent(name, params = {}) {
    if (window.gtag) window.gtag('event', name, params);
  }
  window.ExamStashAnalytics = { track: trackEvent };

  function escHtml(str) {
    return String(str).replace(/[&<>"']/g, c => ({
      '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
    })[c]);
  }

  const reducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function initScrollReveals() {
    const reveals = document.querySelectorAll('.reveal');
    if (reveals.length && 'IntersectionObserver' in window && !reducedMotion) {
      const obs = new IntersectionObserver(entries => {
        entries.forEach(e => {
          if (e.isIntersecting) {
            e.target.classList.add('on');
            obs.unobserve(e.target);
          }
        });
      }, { threshold: 0.1 });
      reveals.forEach(el => obs.observe(el));
    } else {
      reveals.forEach(el => el.classList.add('on'));
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    if ('serviceWorker' in navigator) {
      window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js').catch(() => {});
      });
    }

    initScrollReveals();

    // Clean Scan Toggle
    const cleanBtn = document.getElementById('clean-scan-btn');
    const paperView = document.getElementById('viewer-box');
    if (cleanBtn && paperView) {
      cleanBtn.addEventListener('click', () => {
        const on = paperView.classList.toggle('clean-scan');
        cleanBtn.textContent = on ? 'Original Photo' : 'Clean Scan';
        trackEvent('toggle_clean_scan', { enabled: on });
      });
    }

    // Fullscreen Toggle
    const fsBtn = document.getElementById('fs-btn');
    const fsClose = document.getElementById('fs-close');
    function setFullscreen(on) {
      if (!paperView) return;
      paperView.classList.toggle('viewer-fs', on);
      document.body.classList.toggle('has-fs', on);
      if (on) trackEvent('viewer_fullscreen', { path: window.location.pathname });
    }
    if (fsBtn && paperView) {
      fsBtn.addEventListener('click', () => setFullscreen(!paperView.classList.contains('viewer-fs')));
    }
    if (fsClose) {
      fsClose.addEventListener('click', () => setFullscreen(false));
    }

    // Copy Transcript
    const copyBtn = document.getElementById('copy-tr-btn');
    const trContent = document.getElementById('tr-content');
    if (copyBtn && trContent) {
      copyBtn.addEventListener('click', () => {
        const text = trContent.innerText.trim();
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(() => {
            copyBtn.textContent = 'Copied';
            setTimeout(() => { copyBtn.textContent = 'Copy All'; }, 1600);
          }).catch(() => {});
        }
        trackEvent('copy_transcript', { path: window.location.pathname });
      });
    }

    // Spotlight Search Modal
    let spotIndex = null, spotOverlay = null, spotInput = null, spotList = null;
    let activeIdx = 0, currentHits = [];

    function ensureSpotlightDOM() {
      if (spotOverlay) return;
      spotOverlay = document.createElement('div');
      spotOverlay.className = 'spot-overlay';
      spotOverlay.hidden = true;
      spotOverlay.innerHTML = `
        <div class="spot-box" role="dialog" aria-modal="true" aria-label="Search archive">
          <div class="spot-head">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
            <input class="spot-in" type="text" placeholder="Search subject, semester, or course" autocomplete="off" spellcheck="false">
            <button type="button" class="spot-close">Close</button>
          </div>
          <div class="spot-list"></div>
        </div>`;
      document.body.appendChild(spotOverlay);
      spotInput = spotOverlay.querySelector('.spot-in');
      spotList = spotOverlay.querySelector('.spot-list');
      spotOverlay.querySelector('.spot-close').addEventListener('click', closeSpotlight);
      spotOverlay.addEventListener('click', e => {
        if (e.target === spotOverlay) closeSpotlight();
      });
      spotInput.addEventListener('input', () => {
        activeIdx = 0;
        renderResults(spotInput.value);
      });
    }

    function loadIndex() {
      if (spotIndex) return Promise.resolve(spotIndex);
      return fetch('/assets/js/search-index.json')
        .then(r => r.json())
        .then(data => { spotIndex = data; return data; })
        .catch(() => []);
    }

    function renderResults(query) {
      if (!spotList) return;
      if (!spotIndex) {
        spotList.innerHTML = '<div class="spot-empty">Loading archive...</div>';
        return;
      }
      const q = query.trim().toLowerCase();
      const tokens = q ? q.split(/\s+/).filter(Boolean) : [];
      const matches = tokens.length === 0
        ? spotIndex.filter(x => x.t !== 'course').slice(0, 10)
        : spotIndex.filter(x => {
            const hay = `${x.n} ${x.c || ''} ${x.s || ''} ${x.t}`.toLowerCase();
            return tokens.every(tok => hay.includes(tok));
          }).slice(0, 14);

      currentHits = matches;
      if (matches.length === 0) {
        spotList.innerHTML = '<div class="spot-empty">No matching papers or courses found.</div>';
        return;
      }
      if (activeIdx >= matches.length) activeIdx = 0;
      const prefix = window.location.pathname.startsWith('/islamia-college/') ? '/islamia-college' : '';
      spotList.innerHTML = matches.map((item, i) => {
        const href = prefix && !item.u.startsWith('/islamia-college') ? prefix + item.u : item.u;
        const sub = item.c ? `${escHtml(item.c)}${item.s ? ', ' + escHtml(item.s) : ''}` : 'Course';
        return `<a class="spot-item${i === activeIdx ? ' active' : ''}" href="${escHtml(href)}">
          <div>
            <div class="spot-title">${escHtml(item.n)}</div>
            <div class="spot-sub">${sub}</div>
          </div>
          <span class="spot-tag">${escHtml(item.t)}</span>
        </a>`;
      }).join('');
    }

    function openSpotlight() {
      ensureSpotlightDOM();
      spotOverlay.hidden = false;
      spotInput.value = '';
      activeIdx = 0;
      renderResults('');
      setTimeout(() => spotInput.focus(), 10);
      loadIndex().then(() => renderResults(spotInput.value));
      trackEvent('open_spotlight');
    }

    function closeSpotlight() {
      if (spotOverlay) spotOverlay.hidden = true;
    }

    document.querySelectorAll('[data-open-search]').forEach(btn => {
      btn.addEventListener('click', e => {
        e.preventDefault();
        openSpotlight();
      });
    });

    document.addEventListener('keydown', e => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        if (spotOverlay && !spotOverlay.hidden) closeSpotlight();
        else openSpotlight();
        return;
      }
      if (e.key === '/' && !['INPUT', 'TEXTAREA'].includes(document.activeElement?.tagName || '')) {
        e.preventDefault();
        openSpotlight();
        return;
      }
      if (e.key === 'Escape') {
        if (upiOverlay && !upiOverlay.hidden) closeUpi();
        else if (spotOverlay && !spotOverlay.hidden) closeSpotlight();
        else if (paperView && paperView.classList.contains('viewer-fs')) setFullscreen(false);
        return;
      }
      if (spotOverlay && !spotOverlay.hidden && currentHits.length > 0) {
        if (e.key === 'ArrowDown') {
          e.preventDefault();
          activeIdx = (activeIdx + 1) % currentHits.length;
          renderResults(spotInput.value);
        } else if (e.key === 'ArrowUp') {
          e.preventDefault();
          activeIdx = (activeIdx - 1 + currentHits.length) % currentHits.length;
          renderResults(spotInput.value);
        } else if (e.key === 'Enter') {
          const active = spotList.querySelector('.spot-item.active');
          if (active) {
            e.preventDefault();
            window.location.href = active.getAttribute('href');
          }
        }
      }
    });

    // UPI Support QR Modal
    const UPI_PA = 'sahilsleem@ybl';
    const UPI_PN = 'ExamStash';
    let upiOverlay = null, upiAmount = '50', upiCustomMode = false;

    const QR_EXP = new Uint8Array(512), QR_LOG = new Uint8Array(256);
    for (let i = 0, x = 1; i < 255; i++) {
      QR_EXP[i] = QR_EXP[i + 255] = x;
      QR_LOG[x] = i;
      x = (x << 1) ^ (x & 128 ? 0x11d : 0);
    }
    function qrMul(a, b) { return a && b ? QR_EXP[QR_LOG[a] + QR_LOG[b]] : 0; }
    function makeUpiQrSvg(text) {
      const bytes = new TextEncoder().encode(text);
      const N = 33, DATA_CW = 80, EC_CW = 20;
      const bits = [];
      const push = (v, n) => { for (let i = n - 1; i >= 0; i--) bits.push((v >> i) & 1); };
      push(4, 4); push(bytes.length, 8);
      for (const b of bytes) push(b, 8);
      push(0, Math.min(4, DATA_CW * 8 - bits.length));
      while (bits.length % 8) bits.push(0);
      const data = new Uint8Array(DATA_CW);
      for (let i = 0; i < bits.length / 8; i++) {
        let v = 0;
        for (let j = 0; j < 8; j++) v = (v << 1) | bits[i * 8 + j];
        data[i] = v;
      }
      for (let i = bits.length / 8, k = 0; i < DATA_CW; i++, k++) data[i] = k & 1 ? 0x11 : 0xec;

      let gen = [1];
      for (let i = 0; i < EC_CW; i++) {
        const next = new Uint8Array(gen.length + 1);
        for (let j = 0; j < gen.length; j++) {
          next[j] ^= gen[j];
          next[j + 1] ^= qrMul(gen[j], QR_EXP[i]);
        }
        gen = next;
      }
      const all = new Uint8Array(DATA_CW + EC_CW);
      all.set(data);
      for (let i = 0; i < DATA_CW; i++) {
        const f = all[i];
        if (f) for (let j = 0; j < gen.length; j++) all[i + j] ^= qrMul(gen[j], f);
      }
      all.set(data);

      const m = Array.from({ length: N }, () => new Int8Array(N));
      const fx = Array.from({ length: N }, () => new Uint8Array(N));
      const put = (r, c, v) => { m[r][c] = v ? 1 : 0; fx[r][c] = 1; };
      const finder = (r0, c0) => {
        for (let r = -1; r <= 7; r++)
          for (let c = -1; c <= 7; c++) {
            const rr = r0 + r, cc = c0 + c;
            if (rr < 0 || rr >= N || cc < 0 || cc >= N) continue;
            put(rr, cc, r >= 0 && r <= 6 && c >= 0 && c <= 6 &&
              (r === 0 || r === 6 || c === 0 || c === 6 || (r >= 2 && r <= 4 && c >= 2 && c <= 4)));
          }
      };
      finder(0, 0); finder(0, N - 7); finder(N - 7, 0);
      for (let r = -2; r <= 2; r++)
        for (let c = -2; c <= 2; c++)
          put(26 + r, 26 + c, Math.max(Math.abs(r), Math.abs(c)) !== 1);
      for (let i = 8; i < N - 8; i++) { put(6, i, i % 2 === 0); put(i, 6, i % 2 === 0); }
      put(N - 8, 8, 1);
      for (let i = 0; i < 9; i++) if (i !== 6) { fx[8][i] = 1; fx[i][8] = 1; }
      for (let i = 0; i < 8; i++) { fx[8][N - 1 - i] = 1; if (i < 7) fx[N - 1 - i][8] = 1; }

      let bitIdx = 0, up = true;
      for (let right = N - 1; right >= 1; right -= 2, up = !up) {
        if (right === 6) right = 5;
        for (let step = 0; step < N; step++) {
          const r = up ? N - 1 - step : step;
          for (let dx = 0; dx < 2; dx++) {
            const c = right - dx;
            if (fx[r][c]) continue;
            m[r][c] = bitIdx < all.length * 8 ? (all[bitIdx >> 3] >> (7 - (bitIdx & 7))) & 1 : 0;
            bitIdx++;
          }
        }
      }

      const maskFn = [
        (r, c) => (r + c) % 2 === 0, (r, c) => r % 2 === 0,
        (r, c) => c % 3 === 0, (r, c) => (r + c) % 3 === 0,
        (r, c) => ((r >> 1) + Math.floor(c / 3)) % 2 === 0,
        (r, c) => ((r * c) % 2) + ((r * c) % 3) === 0,
        (r, c) => (((r * c) % 2) + ((r * c) % 3)) % 2 === 0,
        (r, c) => (((r + c) % 2) + ((r * c) % 3)) % 2 === 0,
      ];
      const fmtBits = mk => {
        let d = (1 << 3) | mk, rem = d << 10;
        for (let i = 14; i >= 10; i--) if ((rem >> i) & 1) rem ^= 0x537 << (i - 10);
        return ((d << 10) | rem) ^ 0x5412;
      };
      let bestPen = 1e9, bestGrid = null;
      for (let mk = 0; mk < 8; mk++) {
        const g = m.map((row, r) => row.map((v, c) => (fx[r][c] ? v : v ^ (maskFn[mk](r, c) ? 1 : 0))));
        const fmt = fmtBits(mk);
        for (let i = 0; i < 6; i++) { g[8][i] = (fmt >> (14 - i)) & 1; g[N - 1 - i][8] = (fmt >> (14 - i)) & 1; }
        g[8][7] = (fmt >> 8) & 1; g[N - 7][8] = (fmt >> 8) & 1;
        g[8][8] = (fmt >> 7) & 1; g[8][N - 8] = (fmt >> 7) & 1;
        g[7][8] = (fmt >> 6) & 1; g[8][N - 7] = (fmt >> 6) & 1;
        for (let i = 0; i < 6; i++) { g[5 - i][8] = (fmt >> (5 - i)) & 1; g[8][N - 6 + i] = (fmt >> (5 - i)) & 1; }
        let pen = 0, dark = 0;
        for (let r = 0; r < N; r++) {
          let rc = 1, cc = 1;
          for (let c = 0; c < N; c++) {
            dark += g[r][c];
            if (c > 0) rc = g[r][c] === g[r][c - 1] ? rc + 1 : 1;
            if (rc === 5) pen += 3; else if (rc > 5) pen += 1;
            if (c > 0) cc = g[c][r] === g[c - 1][r] ? cc + 1 : 1;
            if (cc === 5) pen += 3; else if (cc > 5) pen += 1;
            if (r < N - 1 && c < N - 1 && g[r][c] === g[r][c + 1] && g[r][c] === g[r + 1][c] && g[r][c] === g[r + 1][c + 1]) pen += 3;
          }
        }
        pen += Math.abs(Math.round((dark * 100) / (N * N)) - 50) * 2;
        if (pen < bestPen) { bestPen = pen; bestGrid = g; }
      }
      let d = '';
      for (let r = 0; r < N; r++)
        for (let c = 0; c < N; c++)
          if (bestGrid[r][c]) d += `M${c} ${r}h1v1h-1z`;
      return `<svg viewBox="-4 -4 ${N + 8} ${N + 8}" shape-rendering="crispEdges" role="img" aria-label="UPI QR Code"><rect x="-4" y="-4" width="${N + 8}" height="${N + 8}" fill="#fff"/><path fill="#000" d="${d}"/></svg>`;
    }

    function buildUpiUri(amt) {
      const clean = String(amt || '').replace(/[^0-9]/g, '');
      const num = clean ? Math.min(100000, parseInt(clean, 10)) : 0;
      return num > 0
        ? `upi://pay?pa=${UPI_PA}&pn=${UPI_PN}&am=${num}&cu=INR`
        : `upi://pay?pa=${UPI_PA}&pn=${UPI_PN}&cu=INR`;
    }

    function ensureUpiDOM() {
      if (upiOverlay) return;
      upiOverlay = document.createElement('div');
      upiOverlay.className = 'spot-overlay upi-overlay';
      upiOverlay.hidden = true;
      upiOverlay.innerHTML = `
        <div class="spot-box upi-box" role="dialog" aria-modal="true" aria-label="Keep ExamStash active via UPI">
          <div class="spot-head">
            <span class="upi-title">Keep ExamStash active</span>
            <button type="button" class="spot-close" id="upi-close-btn">Close</button>
          </div>
          <div class="upi-body">
            <div class="upi-amts">
              <button type="button" class="upi-chip" data-amt="10">₹10</button>
              <button type="button" class="upi-chip active" data-amt="50">₹50</button>
              <button type="button" class="upi-chip" data-amt="100">₹100</button>
              <button type="button" class="upi-chip" data-amt="">Custom</button>
            </div>
            <input id="upi-custom-in" class="upi-custom" type="number" inputmode="numeric" min="1" max="100000" placeholder="Enter any ₹ amount (optional)" hidden>
            <div class="upi-qr" id="upi-qr-box"></div>
            <p class="upi-cap" id="upi-cap-txt"></p>
            <div class="upi-id-row">
              <span class="upi-id">${UPI_PA}</span>
              <button type="button" class="spot-close" id="upi-copy-btn">Copy ID</button>
            </div>
            <a class="btn-pill upi-open-btn" id="upi-app-lnk" href="#">Open UPI App</a>
            <p class="upi-note">Scan QR or copy UPI ID into GPay, PhonePe, Paytm, or BHIM.</p>
          </div>
        </div>`;
      document.body.appendChild(upiOverlay);

      const customIn = upiOverlay.querySelector('#upi-custom-in');
      const qrBox = upiOverlay.querySelector('#upi-qr-box');
      const capTxt = upiOverlay.querySelector('#upi-cap-txt');
      const appLnk = upiOverlay.querySelector('#upi-app-lnk');
      const copyBtn = upiOverlay.querySelector('#upi-copy-btn');

      function refreshUpi() {
        const val = upiCustomMode ? customIn.value : upiAmount;
        const clean = String(val || '').replace(/[^0-9]/g, '');
        const num = clean ? Math.min(100000, parseInt(clean, 10)) : 0;
        const uri = buildUpiUri(val);
        qrBox.innerHTML = makeUpiQrSvg(uri);
        appLnk.setAttribute('href', uri);
        capTxt.textContent = num > 0 ? `₹${num} toward domain & hosting` : 'Any amount toward domain & hosting';
      }

      upiOverlay.querySelectorAll('.upi-chip').forEach(btn => {
        btn.addEventListener('click', () => {
          upiOverlay.querySelectorAll('.upi-chip').forEach(b => b.classList.remove('active'));
          btn.classList.add('active');
          const a = btn.getAttribute('data-amt');
          upiCustomMode = a === '';
          customIn.hidden = !upiCustomMode;
          if (!upiCustomMode) upiAmount = a;
          else setTimeout(() => customIn.focus(), 10);
          refreshUpi();
        });
      });

      customIn.addEventListener('input', refreshUpi);
      copyBtn.addEventListener('click', () => {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(UPI_PA).then(() => {
            copyBtn.textContent = 'Copied';
            setTimeout(() => { copyBtn.textContent = 'Copy ID'; }, 1600);
          }).catch(() => {});
        }
        trackEvent('copy_upi_id');
      });

      upiOverlay.querySelector('#upi-close-btn').addEventListener('click', closeUpi);
      upiOverlay.addEventListener('click', e => { if (e.target === upiOverlay) closeUpi(); });
      refreshUpi();
    }

    function openUpi() {
      ensureUpiDOM();
      upiOverlay.hidden = false;
      trackEvent('open_upi_modal');
    }

    function closeUpi() {
      if (upiOverlay) upiOverlay.hidden = true;
    }

    document.querySelectorAll('[data-open-upi]').forEach(btn => {
      btn.addEventListener('click', e => {
        e.preventDefault();
        closeMenu();
        openUpi();
      });
    });

    // Liquid Glass Hamburger Menu
    const menuToggle = document.getElementById('menu-toggle');
    const glassMenu = document.getElementById('glass-menu');
    function closeMenu() {
      if (!glassMenu || !menuToggle) return;
      glassMenu.hidden = true;
      menuToggle.setAttribute('aria-expanded', 'false');
    }
    if (menuToggle && glassMenu) {
      menuToggle.addEventListener('click', e => {
        e.stopPropagation();
        const open = glassMenu.hidden;
        glassMenu.hidden = !open;
        menuToggle.setAttribute('aria-expanded', String(open));
      });
      glassMenu.addEventListener('click', e => {
        if (e.target.closest('a,button')) closeMenu();
      });
      document.addEventListener('pointerdown', e => {
        if (!glassMenu.hidden && !glassMenu.contains(e.target) && !menuToggle.contains(e.target)) closeMenu();
      });
      ['scroll', 'wheel', 'touchmove', 'resize', 'hashchange', 'popstate'].forEach(ev => {
        window.addEventListener(ev, () => { if (!glassMenu.hidden) closeMenu(); }, { passive: true });
      });
      document.addEventListener('keydown', e => {
        if (e.key === 'Escape' && !glassMenu.hidden) closeMenu();
      });
    }
  });
})();
