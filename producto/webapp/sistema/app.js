(() => {
  const STORAGE_KEY = 'vida_en_orden_sistema30_v1';
  const TEST_STORAGE_KEY = 'vida_en_orden_test_v1';
  const CONTENT_URL = '../../sistema-30-dias/contenido.json';

  // Claves activas no adivinables (puedes rotarlas cuando quieras y pegarlas en Hotmart / Mercado Pago)
  const ACCESS_KEYS = {
    esencial: ['VOE-7492-MX', 'VOE-3185-MX'],
    completa: ['VOC-8641-MX', 'VOC-5297-MX']
  };

  // Enlaces de cobro reales (pega aquí tus links de Hotmart o Mercado Pago en cuanto los tengas)
  const CHECKOUT_LINKS = {
    esencial: 'https://pay.hotmart.com/G108768742V',
    completa: 'https://pay.hotmart.com/G108796310U'
  };

  function isInAppBrowser() {
    const ua = navigator.userAgent || '';
    return /Instagram|FBAN|FBAV|TikTok|Bytedance|musical_ly|Line\/|WhatsApp/i.test(ua);
  }

  const DIMS = [
    { id: 'mente', name: 'Mente', color: '#4A5D4E' },
    { id: 'tiempo', name: 'Tiempo', color: '#C67D5B' },
    { id: 'energia', name: 'Energía', color: '#6E8572' },
    { id: 'dinero', name: 'Dinero', color: '#9B7B54' },
    { id: 'habitos', name: 'Hábitos', color: '#5F6F7E' }
  ];

  function todayIso() {
    const d = new Date();
    const p = n => (n < 10 ? '0' + n : '' + n);
    return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
  }

  function importDay1FromTest() {
    const fallback = { mente: 2.5, tiempo: 2.5, energia: 2.5, dinero: 2.5, habitos: 2.5 };
    try {
      const raw = localStorage.getItem(TEST_STORAGE_KEY);
      if (!raw) return fallback;
      const parsed = JSON.parse(raw);
      if (!parsed || !parsed.answers) return fallback;
      const prefixMap = { mente: 'm', tiempo: 't', energia: 'e', dinero: 'd', habitos: 'h' };
      const out = {};
      DIMS.forEach(dim => {
        const pre = prefixMap[dim.id];
        const vals = [1, 2, 3, 4].map(i => Number(parsed.answers[pre + i]) || 0).filter(v => v > 0);
        out[dim.id] = vals.length ? Number((vals.reduce((a, b) => a + b, 0) / vals.length).toFixed(1)) : 2.5;
      });
      return out;
    } catch (e) {
      return fallback;
    }
  }

  function defaultState() {
    const d1 = importDay1FromTest();
    return {
      tier: 'demo', // 'demo' | 'esencial' | 'completa'
      lastKey: '',
      seenWelcome: false,
      seenBuyerGuide: false,
      activeWeek: 1,
      selectedDay: 1,
      days: {}, // { "1": { done, microDone, expenseDone, tpuText, tpuDone, notes, completedAt } }
      sos: {
        goodThing: '',
        rescues: 0,
        lastRescueDate: null
      },
      dump: {
        text: '',
        top1: '',
        top2: ''
      },
      tripleAncla: {
        a1: '',
        a2: '',
        a3: '',
        checksByDate: {} // { "2026-11-27": [false, false, false] }
      },
      diaBase: {
        tpu: '',
        care: '',
        center: '',
        budget: '',
        vida: ''
      },
      expenses: [], // [{ id, date, desc, amount, cat: 'N'|'U'|'I' }]
      compare: {
        day1: d1,
        day30: { ...d1 }
      }
    };
  }

  function loadState() {
    const def = defaultState();
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return def;
      const parsed = JSON.parse(raw);
      return {
        ...def,
        ...parsed,
        days: parsed.days || {},
        sos: { ...def.sos, ...(parsed.sos || {}) },
        dump: { ...def.dump, ...(parsed.dump || {}) },
        tripleAncla: {
          ...def.tripleAncla,
          ...(parsed.tripleAncla || {}),
          checksByDate: (parsed.tripleAncla && parsed.tripleAncla.checksByDate) || {}
        },
        diaBase: { ...def.diaBase, ...(parsed.diaBase || {}) },
        expenses: Array.isArray(parsed.expenses) ? parsed.expenses : [],
        compare: {
          day1: { ...def.compare.day1, ...((parsed.compare && parsed.compare.day1) || {}) },
          day30: { ...def.compare.day30, ...((parsed.compare && parsed.compare.day30) || {}) }
        }
      };
    } catch (e) {
      return def;
    }
  }

  let state = loadState();
  let contentData = null;
  let allDays = [];
  let selectedExpCat = 'N';

  function saveState() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch (e) {
      // Ignorar si almacenamiento privado está bloqueado
    }
  }

  function esc(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  // Toast
  const toastEl = document.getElementById('toast');
  let toastTimer = null;
  function showToast(msg) {
    toastEl.textContent = msg;
    toastEl.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { toastEl.hidden = true; }, 2800);
  }

  // Permisos según nivel
  function canAccessDay(dayNum) {
    if (state.tier === 'completa') return true;
    if (state.tier === 'esencial') return dayNum <= 7;
    return dayNum === 1;
  }

  function canAccessSos() {
    return state.tier === 'esencial' || state.tier === 'completa';
  }

  function canAccessFullTools() {
    return state.tier === 'completa';
  }

  function resolveKey(rawKey) {
    const clean = String(rawKey || '').trim().toUpperCase().replace(/\s+/g, '');
    if (ACCESS_KEYS.completa.includes(clean)) return 'completa';
    if (ACCESS_KEYS.esencial.includes(clean)) return 'esencial';
    return null;
  }

  function checkUrlKey() {
    try {
      const params = new URLSearchParams(window.location.search);
      const urlKey = params.get('clave') || params.get('key');
      if (urlKey) {
        const clean = String(urlKey).trim().toUpperCase().replace(/\s+/g, '');
        const tier = resolveKey(clean);
        if (tier) {
          state.tier = tier;
          state.lastKey = clean;
          state.seenWelcome = true;
          saveState();
          // En navegador interno (Instagram/TikTok) NO borramos ?clave= para que "Abrir en Safari" conserve el acceso
          if (!isInAppBrowser()) {
            params.delete('clave');
            params.delete('key');
            const cleanUrl = window.location.pathname + (params.toString() ? '?' + params.toString() : '');
            history.replaceState(null, '', cleanUrl);
          }
          showToast(tier === 'completa' ? '✓ Edición Completa (30 Días) activada' : '✓ Edición Esencial (Semana 1 + SOS) activada');
        }
      }
    } catch (e) {
      // Ignorar
    }
  }

  function handleCheckout(tier) {
    const url = CHECKOUT_LINKS[tier];
    if (url) {
      window.open(url, '_blank', 'noopener,noreferrer');
      return;
    }
    renderWelcome();
    setWelcomeVisible(true);
    setTimeout(() => {
      const card = document.getElementById('welcome-invest-card');
      if (card) card.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 80);
    showToast(
      tier === 'esencial'
        ? 'Enlace de pago Esencial ($99) pendiente de conectar — escríbenos a contacto.vidaenorden@gmail.com'
        : 'Enlace de pago Completa ($199) pendiente de conectar — escríbenos a contacto.vidaenorden@gmail.com'
    );
  }

  // Lock card reusable
  function buildLockHtml(title, desc, requiredTier) {
    const badge = requiredTier === 'esencial'
      ? 'Disponible desde Edición Esencial ($99 MXN · Pago único)'
      : 'Exclusivo de Edición Completa ($199 MXN · Pago único)';
    const buyClass = requiredTier === 'esencial' ? 'js-buy-esencial' : 'js-buy-completa';
    const buyLabel = requiredTier === 'esencial' ? 'Obtener Esencial ($99)' : 'Obtener Completa ($199)';
    return `
      <div class="lock-card">
        <div class="lock-icon">🔒</div>
        <p class="eyebrow" style="color: var(--accent);">${badge}</p>
        <h3>${esc(title)}</h3>
        <p>${esc(desc)}</p>
        <div class="btn-row" style="justify-content: center;">
          <button type="button" class="btn btn-accent ${buyClass}">${buyLabel}</button>
          <button type="button" class="btn btn-primary js-open-modal">Ya compré (tengo clave)</button>
          <button type="button" class="btn btn-secondary js-open-welcome">Ver guía y conceptos</button>
        </div>
        <p class="copy-sm" style="margin-top:10px; opacity:0.85;">Al comprar en Hotmart recibes tu enlace directo (se abre solo) + clave de respaldo.</p>
      </div>
    `;
  }

  // Modal de acceso
  const modal = document.getElementById('access-modal');
  const keyInput = document.getElementById('access-key-input');
  const keyError = document.getElementById('access-key-error');

  function openAccessModal() {
    keyInput.value = '';
    keyError.hidden = true;
    modal.hidden = false;
    setTimeout(() => keyInput.focus(), 60);
  }

  function closeAccessModal() {
    modal.hidden = true;
  }

  document.getElementById('btn-open-access').addEventListener('click', openAccessModal);
  document.getElementById('btn-banner-unlock').addEventListener('click', openAccessModal);
  document.getElementById('btn-manage-key').addEventListener('click', openAccessModal);
  document.getElementById('btn-close-modal').addEventListener('click', closeAccessModal);
  modal.addEventListener('click', e => {
    if (e.target === modal) closeAccessModal();
  });

  function submitAccessKey() {
    const clean = String(keyInput.value || '').trim().toUpperCase().replace(/\s+/g, '');
    const tier = resolveKey(clean);
    if (!tier) {
      keyError.textContent = 'Clave no reconocida. Revisa el correo o comprobante de tu compra.';
      keyError.hidden = false;
      return;
    }
    state.tier = tier;
    state.lastKey = clean;
    state.seenWelcome = true;
    saveState();
    closeAccessModal();
    renderAll();
    if (!state.seenBuyerGuide) {
      setWelcomeVisible(true);
    }
    showToast(tier === 'completa' ? '🎉 Edición Completa activada (30 días)' : '✓ Edición Esencial activada (Semana 1 + SOS)');
  }

  document.getElementById('btn-submit-key').addEventListener('click', submitAccessKey);
  keyInput.addEventListener('keydown', e => {
    if (e.key === 'Enter') {
      e.preventDefault();
      submitAccessKey();
    }
  });

  document.addEventListener('click', e => {
    if (e.target.closest('.js-open-modal')) {
      openAccessModal();
    } else if (e.target.closest('.js-open-welcome')) {
      renderWelcome();
      setWelcomeVisible(true);
    } else if (e.target.closest('.js-buy-esencial')) {
      handleCheckout('esencial');
    } else if (e.target.closest('.js-buy-completa')) {
      handleCheckout('completa');
    }
  });

  // Navegación inferior + Pantalla inicial de 4 Fases
  const welcomeEl = document.getElementById('view-welcome');
  const appViewsEl = document.getElementById('app-views');
  let welcomeVisible = false;

  function setWelcomeVisible(show) {
    welcomeVisible = Boolean(show);
    welcomeEl.hidden = !welcomeVisible;
    appViewsEl.hidden = welcomeVisible;
    const banner = document.getElementById('access-banner');
    if (welcomeVisible) {
      banner.hidden = true;
    } else {
      renderAccessUI();
    }
    try { window.scrollTo({ top: 0, behavior: 'smooth' }); } catch (e) { window.scrollTo(0, 0); }
  }

  function renderWelcome() {
    if (!contentData) return;
    const isBuyer = state.tier === 'esencial' || state.tier === 'completa';
    const buyerBlock = document.getElementById('welcome-buyer-block');
    const salesBlock = document.getElementById('welcome-sales-block');
    const buyerBadge = document.getElementById('buyer-welcome-badge');
    const buyerUpgradeNote = document.getElementById('buyer-upgrade-note');
    const topGuideBtn = document.getElementById('btn-open-welcome');

    if (buyerBlock) buyerBlock.hidden = !isBuyer;
    if (salesBlock) salesBlock.hidden = isBuyer;
    if (topGuideBtn) topGuideBtn.textContent = 'Guía';

    if (isBuyer) {
      const totalDays = state.tier === 'completa' ? 30 : 7;
      const doneCount = Object.entries(state.days).filter(([k, d]) => Number(k) <= totalDays && d && d.done).length;
      const pct = Math.round((doneCount / totalDays) * 100);
      const st = computeStreak();
      let nextDay = 1;
      for (let i = 1; i <= totalDays; i++) {
        if (!state.days[String(i)] || !state.days[String(i)].done) {
          nextDay = i;
          break;
        }
        nextDay = i;
      }

      if (buyerBadge) {
        buyerBadge.textContent = state.tier === 'completa'
          ? '✓ Acceso activado · Edición Completa (30 Días)'
          : '✓ Acceso activado · Edición Esencial (Semana 1 + SOS)';
      }
      const dLabel = document.getElementById('dash-progress-label');
      const dFill = document.getElementById('dash-progress-fill');
      const dStreak = document.getElementById('dash-streak-pill');
      if (dLabel) dLabel.textContent = `${doneCount} de ${totalDays} días completados (${pct}%)`;
      if (dFill) dFill.style.width = `${pct}%`;
      if (dStreak) dStreak.textContent = `Racha: ${st} ${st === 1 ? 'día' : 'días'}`;

      const full = canAccessFullTools();
      const baseTile = document.querySelector('.js-dash-tab[data-tab="base"]');
      const dineroTile = document.querySelector('.js-dash-tab[data-tab="dinero"]');
      const avanceTile = document.querySelector('.js-dash-tab[data-tab="avance"]');
      const baseSub = document.getElementById('dash-base-sub');
      const dineroSub = document.getElementById('dash-dinero-sub');
      const avanceSub = document.getElementById('dash-avance-sub');
      if (baseTile) baseTile.classList.toggle('is-locked', !full);
      if (dineroTile) dineroTile.classList.toggle('is-locked', !full);
      if (avanceTile) avanceTile.classList.toggle('is-locked', !full);
      if (baseSub) baseSub.textContent = full ? 'Tu estructura' : '🔒 Solo Completa ($199)';
      if (dineroSub) dineroSub.textContent = full ? 'Control gastos' : '🔒 1 muestra · Completa';
      if (avanceSub) avanceSub.textContent = full ? 'Día 1 vs. 30' : '🔒 Comparativa en $199';

      if (buyerUpgradeNote) {
        buyerUpgradeNote.hidden = state.tier === 'completa';
      }
      const startLabel = doneCount === 0
        ? (state.tier === 'completa' ? 'Entendido, empezar mi Día 1 →' : 'Entendido, empezar mi Semana 1 (Día 1) →')
        : `Continuar con mi Día ${nextDay} →`;
      const bTop = document.getElementById('btn-buyer-start-top');
      const bBot = document.getElementById('btn-buyer-start-bottom');
      if (bTop) bTop.textContent = startLabel;
      if (bBot) bBot.textContent = startLabel;
    } else {
      if (buyerUpgradeNote) buyerUpgradeNote.hidden = true;
      const bBot = document.getElementById('btn-buyer-start-bottom');
      if (bBot) bBot.textContent = 'Entendido, probar el Día 1 gratis →';
    }

    const list = document.getElementById('welcome-phases-list');
    list.innerHTML = '';
    const colors = { 1: '#4A5D4E', 2: '#C67D5B', 3: '#9B7B54', 4: '#5F6F7E' };

    contentData.weeks.forEach(w => {
      const accent = colors[w.number] || '#4A5D4E';
      const isEsencial = w.number === 1;
      const planLabel = state.tier === 'completa'
        ? 'Incluida en tu acceso ✓'
        : (isEsencial ? (state.tier === 'esencial' ? 'Incluida ✓' : 'Desde Esencial ($99)') : '🔒 Completa ($199)');
      const gains = (w.expectedOutcome || []).slice(0, 2).join(' ');
      const card = document.createElement('div');
      card.className = 'phase-card';
      card.style.borderLeft = `5px solid ${accent}`;
      card.innerHTML = `
        <div class="phase-head">
          <span class="phase-num" style="color:${accent};">Fase ${w.number} · ${esc(w.daysRange)}</span>
          <span class="phase-plan-tag ${isEsencial || state.tier === 'completa' ? 'tag-esencial' : ''}">${planLabel}</span>
        </div>
        <h3>${esc(w.title)}</h3>
        <p class="phase-why"><strong>Para qué sirve:</strong> ${esc(w.focus)}</p>
        <p class="phase-gain"><strong>Qué te llevas:</strong> ${esc(gains)}</p>
      `;
      list.appendChild(card);
    });

    const startBtn = document.getElementById('btn-welcome-start');
    const keyBtn = document.getElementById('btn-welcome-key');
    if (startBtn && keyBtn) {
      startBtn.textContent = 'Probar el Día 1 gratis ahora →';
      keyBtn.hidden = false;
      keyBtn.textContent = 'Ya compré (tengo clave de Hotmart)';
    }
  }

  document.getElementById('btn-open-welcome').addEventListener('click', () => {
    renderWelcome();
    setWelcomeVisible(!welcomeVisible);
  });

  const btnBrandHome = document.getElementById('btn-brand-home');
  if (btnBrandHome) {
    btnBrandHome.addEventListener('click', () => {
      renderWelcome();
      setWelcomeVisible(true);
    });
  }

  document.querySelectorAll('.js-dash-tab').forEach(btn => {
    btn.addEventListener('click', () => {
      switchTab(btn.dataset.tab);
    });
  });

  document.getElementById('btn-banner-phases').addEventListener('click', () => {
    renderWelcome();
    setWelcomeVisible(true);
  });

  function enterAppFromWelcome() {
    state.seenWelcome = true;
    if (state.tier !== 'demo') {
      state.seenBuyerGuide = true;
    }
    saveState();
    setWelcomeVisible(false);
    switchTab('dias');
  }

  document.getElementById('btn-welcome-start').addEventListener('click', enterAppFromWelcome);
  const btnBuyerTop = document.getElementById('btn-buyer-start-top');
  const btnBuyerBot = document.getElementById('btn-buyer-start-bottom');
  if (btnBuyerTop) btnBuyerTop.addEventListener('click', enterAppFromWelcome);
  if (btnBuyerBot) btnBuyerBot.addEventListener('click', enterAppFromWelcome);

  document.getElementById('btn-welcome-key').addEventListener('click', openAccessModal);

  function switchTab(tabId) {
    if (welcomeVisible) {
      state.seenWelcome = true;
      if (state.tier !== 'demo') state.seenBuyerGuide = true;
      saveState();
      setWelcomeVisible(false);
    }
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.toggle('active', b.dataset.tab === tabId));
    document.querySelectorAll('.tab-panel').forEach(p => { p.hidden = p.id !== `tab-${tabId}`; });
    try { window.scrollTo({ top: 0, behavior: 'smooth' }); } catch (e) { window.scrollTo(0, 0); }
  }

  document.querySelectorAll('.nav-btn').forEach(btn => {
    btn.addEventListener('click', () => switchTab(btn.dataset.tab));
  });

  // Cabecera y banner de plan
  function renderAccessUI() {
    const badge = document.getElementById('btn-open-access');
    const banner = document.getElementById('access-banner');
    const bTitle = document.getElementById('access-banner-title');
    const bBody = document.getElementById('access-banner-body');
    const planH = document.getElementById('plan-heading');
    const planD = document.getElementById('plan-desc');

    badge.classList.remove('tier-completa', 'tier-esencial');

    if (state.tier === 'completa') {
      badge.textContent = 'Completa · 30 Días ✓';
      badge.classList.add('tier-completa');
      banner.hidden = true;
      planH.textContent = 'Edición Completa (30 Días) ✓';
      planD.textContent = 'Tienes acceso ilimitado a las 4 semanas, Hoja SOS, Descarga Mental, Triple Ancla, Día Base, Dinero 3–2–1 y Comparativa Día 1 vs. Día 30.';
    } else if (state.tier === 'esencial') {
      badge.textContent = 'Esencial · Sem. 1';
      badge.classList.add('tier-esencial');
      banner.hidden = welcomeVisible;
      bTitle.textContent = 'Edición Esencial activa (Fase 1 · Semana 1 + Hoja SOS)';
      bBody.textContent = 'Ya tienes los Días 1 al 7, la Descarga Mental y tu Hoja SOS listos. Cuando quieras desbloquear las Fases 2, 3 y 4 (Días 8–30 + Día Base + Dinero 3–2–1), activa tu clave Completa.';
      planH.textContent = 'Edición Esencial ($99) ✓';
      planD.textContent = 'Incluye Fase 1 (Días 1–7), Descarga Mental y Hoja SOS interactiva. Puedes subir a Edición Completa ($199) cuando gustes ingresando tu nueva clave.';
    } else {
      badge.textContent = 'Desbloquear';
      banner.hidden = welcomeVisible;
      bTitle.textContent = 'Estás en la prueba gratis (Día 1)';
      bBody.textContent = 'Puedes usar gratis el Día 1, la Descarga Mental (3 min) y 1 gasto en Dinero 3–2–1. Los demás días se desbloquean al instante al adquirir tu edición en Hotmart.';
      planH.textContent = 'Modo Muestra (Día 1 gratis)';
      planD.textContent = 'Estás explorando el Día 1, Descarga Mental y 1 gasto de ejemplo en Dinero 3–2–1. Al comprar en Hotmart recibes tu enlace directo (se abre solo) + tu clave de respaldo.';
    }

    const copyAccessBtn = document.getElementById('btn-copy-access-link');
    if (copyAccessBtn) {
      copyAccessBtn.hidden = state.tier === 'demo';
    }

    // Mostrar candado visual en pestañas bloqueadas para Demo y Esencial ($99)
    const full = canAccessFullTools();
    const navBase = document.querySelector('.nav-btn[data-tab="base"] span:last-child');
    const navDinero = document.querySelector('.nav-btn[data-tab="dinero"] span:last-child');
    if (navBase) navBase.textContent = full ? 'Base' : 'Base 🔒';
    if (navDinero) navDinero.textContent = full ? 'Dinero' : 'Dinero 🔒';
  }

  // TAB 1: 30 DÍAS
  function getDayState(dayNum) {
    const key = String(dayNum);
    if (!state.days[key]) {
      state.days[key] = {
        done: false,
        microDone: false,
        expenseDone: false,
        tpuText: '',
        tpuDone: false,
        notes: '',
        completedAt: null
      };
    }
    return state.days[key];
  }

  function computeStreak() {
    let lastDone = 0;
    for (let i = 30; i >= 1; i--) {
      if (state.days[String(i)] && state.days[String(i)].done) {
        lastDone = i;
        break;
      }
    }
    if (!lastDone) return 0;
    let streak = 0;
    for (let i = lastDone; i >= 1; i--) {
      if (state.days[String(i)] && state.days[String(i)].done) {
        streak++;
      } else {
        break;
      }
    }
    return streak;
  }

  function renderDaysTab() {
    if (!contentData) return;

    const doneCount = Object.values(state.days).filter(d => d && d.done).length;
    const pct = Math.round((doneCount / 30) * 100);
    document.getElementById('progress-label').textContent = `${doneCount} de 30 días completados (${pct}%)`;
    document.getElementById('overall-progress-fill').style.width = `${pct}%`;
    const st = computeStreak();
    document.getElementById('streak-pill').textContent = `Racha: ${st} ${st === 1 ? 'día' : 'días'}`;

    // Tabs de semanas
    const wWrap = document.getElementById('week-tabs');
    wWrap.innerHTML = '';
    contentData.weeks.forEach(w => {
      const isLockedWeek = (w.number > 1 && state.tier !== 'completa');
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'week-tab' + (state.activeWeek === w.number ? ' active' : '') + (isLockedWeek ? ' locked' : '');
      btn.innerHTML = `Fase ${w.number} ${isLockedWeek ? '🔒' : ''}<span>${w.daysRange.replace('Días ', 'D')}</span>`;
      btn.addEventListener('click', () => {
        state.activeWeek = w.number;
        const firstDayOfWeek = w.days[0].day;
        state.selectedDay = firstDayOfWeek;
        saveState();
        renderDaysTab();
      });
      wWrap.appendChild(btn);
    });

    const weekObj = contentData.weeks.find(w => w.number === state.activeWeek) || contentData.weeks[0];
    const firstOutcome = (weekObj.expectedOutcome && weekObj.expectedOutcome[0]) ? weekObj.expectedOutcome[0] : '';
    document.getElementById('week-motto').innerHTML = `
      <strong>Fase ${weekObj.number} · ${esc(weekObj.title)}:</strong> ${esc(weekObj.focus)}<br/>
      <span><em>Resultado esperado:</em> ${esc(firstOutcome)}</span>
    `;

    // Grid de días de la semana
    const dGrid = document.getElementById('days-grid');
    dGrid.innerHTML = '';
    weekObj.days.forEach(d => {
      const ds = state.days[String(d.day)];
      const locked = !canAccessDay(d.day);
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'day-pill'
        + (state.selectedDay === d.day ? ' active' : '')
        + (ds && ds.done ? ' done' : '')
        + (locked ? ' locked' : '');
      btn.innerHTML = `
        <span>Día ${d.day}</span>
        <span class="day-status">${locked ? '🔒' : (ds && ds.done ? '✓ Listo' : 'Pendiente')}</span>
      `;
      btn.addEventListener('click', () => {
        state.selectedDay = d.day;
        saveState();
        renderDaysTab();
      });
      dGrid.appendChild(btn);
    });

    renderSelectedDayCard();
  }

  function renderSelectedDayCard() {
    const area = document.getElementById('day-content-area');
    const dayObj = allDays.find(d => d.day === state.selectedDay) || allDays[0];
    const weekObj = contentData.weeks.find(w => w.days.some(x => x.day === dayObj.day));

    if (!canAccessDay(dayObj.day)) {
      const req = dayObj.day <= 7 ? 'esencial' : 'completa';
      const title = dayObj.day <= 7
        ? `Día ${dayObj.day}: ${dayObj.title}`
        : `Semana ${weekObj.number} · Día ${dayObj.day}: ${dayObj.title}`;
      const desc = dayObj.day <= 7
        ? 'Desbloquea toda la Semana 1 (Días 1 al 7) + la Hoja SOS y Descarga Mental con tu Edición Esencial ($99) o Completa ($199).'
        : 'Este día forma parte de las Semanas 2, 3 y 4 del sistema completo (Días 8 al 30 + Día Base + Dinero 3–2–1). Activa tu clave de Edición Completa ($199) para abrirlo.';
      area.innerHTML = buildLockHtml(title, desc, req);
      return;
    }

    const ds = getDayState(dayObj.day);
    const exampleBlock = dayObj.example ? `
      <details style="margin: 12px 0; padding: 10px 12px; background: #F2F6F2; border: 1px solid #D4DFD5; border-left: 4px solid #4A5D4E; border-radius: 10px;">
        <summary style="cursor: pointer; font-weight: 700; font-size: 0.88rem; color: #3B4B3E;">
          Ver ejemplo real llenado (en pesos MXN) ▾
        </summary>
        <p style="margin: 8px 0 0; font-size: 0.9rem; line-height: 1.5; color: #232320;">${esc(dayObj.example)}</p>
      </details>
    ` : '';
    const planBBlock = dayObj.planB ? `
      <div style="margin: 10px 0 12px; padding: 10px 12px; background: #FBF4EF; border: 1px solid #EBD7CA; border-left: 4px solid #C67D5B; border-radius: 10px;">
        <strong style="display:block; font-size: 0.8rem; letter-spacing: 0.04em; color: #B06A49; margin-bottom: 4px;">PLAN B (SI HOY LLEGASTE FUNDIDO O SIN TIEMPO)</strong>
        <span style="font-size: 0.9rem; line-height: 1.48; color: #232320;">${esc(dayObj.planB)}</span>
      </div>
    ` : '';
    const day1Shortcuts = dayObj.day === 1 ? `
      <div class="day-shortcuts">
        <button type="button" id="btn-jump-dump" class="btn btn-secondary btn-sm">Abrir Descarga Mental (3 min) →</button>
        <button type="button" id="btn-jump-dinero" class="btn btn-secondary btn-sm">Registrar 1 gasto en Dinero →</button>
      </div>
    ` : '';
    area.innerHTML = `
      <article class="card card-primary">
        <p class="eyebrow">Semana ${weekObj.number} · Día ${dayObj.day} de 30</p>
        <h2 class="serif-title">${esc(dayObj.title)}</h2>
        <p class="copy">${esc(dayObj.idea)}</p>
        <p class="quote-box">“${esc(dayObj.quote)}”</p>

        <label class="check-row ${ds.microDone ? 'checked' : ''}">
          <input type="checkbox" id="day-micro-check" ${ds.microDone ? 'checked' : ''} />
          <div>
            <strong>Tu microacción de hoy (5–10 min)</strong>
            <span>${esc(dayObj.microaction)}</span>
          </div>
        </label>
        ${day1Shortcuts}
        ${exampleBlock}
        ${planBBlock}

        <div class="field" style="margin-top: 14px;">
          <label for="day-tpu-input">Tu TPU (Tarea Prioritaria Única) de hoy</label>
          <input id="day-tpu-input" type="text" class="input" value="${esc(ds.tpuText)}" placeholder="La única acción que define tu día hoy..." />
        </div>

        <label class="check-row ${ds.tpuDone ? 'checked' : ''}">
          <input type="checkbox" id="day-tpu-check" ${ds.tpuDone ? 'checked' : ''} />
          <div>
            <strong>Cumplí mi TPU de hoy</strong>
            <span>Si logras tu TPU, ya ganaste el día.</span>
          </div>
        </label>

        <label class="check-row ${ds.expenseDone ? 'checked' : ''}">
          <input type="checkbox" id="day-exp-check" ${ds.expenseDone ? 'checked' : ''} />
          <div>
            <strong>Orden del dinero hoy</strong>
            <span>${esc(dayObj.expense)}</span>
          </div>
        </label>

        <div class="field" style="margin-top: 12px;">
          <label for="day-notes">Notas o descarga de hoy (guardado automático)</label>
          <textarea id="day-notes" class="textarea" rows="3" placeholder="Escribe aquí lo que soltaste, aprendiste o decidiste hoy...">${esc(ds.notes)}</textarea>
        </div>

        <div class="btn-row" style="margin-top: 14px;">
          <button type="button" id="btn-toggle-day-done" class="btn ${ds.done ? 'btn-secondary' : 'btn-primary'} btn-full">
            ${ds.done ? '✓ Día ' + dayObj.day + ' completado (toca para desmarcar)' : 'Marcar Día ' + dayObj.day + ' como completado ✓'}
          </button>
        </div>
        <div class="btn-row" style="justify-content: space-between; margin-top: 10px;">
          <button type="button" id="btn-day-prev" class="btn btn-ghost btn-sm" ${dayObj.day <= 1 ? 'disabled' : ''}>← Día anterior</button>
          <button type="button" id="btn-day-next" class="btn btn-ghost btn-sm" ${dayObj.day >= 30 ? 'disabled' : ''}>Día siguiente →</button>
        </div>
      </article>
    `;

    const jumpDumpBtn = document.getElementById('btn-jump-dump');
    if (jumpDumpBtn) jumpDumpBtn.addEventListener('click', () => switchTab('sos'));
    const jumpDineroBtn = document.getElementById('btn-jump-dinero');
    if (jumpDineroBtn) jumpDineroBtn.addEventListener('click', () => switchTab('dinero'));

    // Bind events del día
    const microCb = document.getElementById('day-micro-check');
    microCb.addEventListener('change', e => {
      ds.microDone = e.target.checked;
      e.target.closest('.check-row').classList.toggle('checked', ds.microDone);
      saveState();
    });

    const tpuInput = document.getElementById('day-tpu-input');
    tpuInput.addEventListener('input', e => {
      ds.tpuText = e.target.value;
      saveState();
      syncSosTpu();
    });

    const tpuCb = document.getElementById('day-tpu-check');
    tpuCb.addEventListener('change', e => {
      ds.tpuDone = e.target.checked;
      e.target.closest('.check-row').classList.toggle('checked', ds.tpuDone);
      saveState();
    });

    const expCb = document.getElementById('day-exp-check');
    expCb.addEventListener('change', e => {
      ds.expenseDone = e.target.checked;
      e.target.closest('.check-row').classList.toggle('checked', ds.expenseDone);
      saveState();
    });

    const notesEl = document.getElementById('day-notes');
    notesEl.addEventListener('input', e => {
      ds.notes = e.target.value;
      saveState();
    });

    document.getElementById('btn-toggle-day-done').addEventListener('click', () => {
      ds.done = !ds.done;
      ds.completedAt = ds.done ? new Date().toISOString() : null;
      saveState();
      renderDaysTab();
      showToast(ds.done ? `¡Día ${dayObj.day} completado! Un paso más en orden.` : `Día ${dayObj.day} marcado como pendiente`);
    });

    document.getElementById('btn-day-prev').addEventListener('click', () => {
      if (dayObj.day > 1) {
        const target = dayObj.day - 1;
        state.selectedDay = target;
        const tw = contentData.weeks.find(w => w.days.some(x => x.day === target));
        if (tw) state.activeWeek = tw.number;
        saveState();
        renderDaysTab();
      }
    });

    document.getElementById('btn-day-next').addEventListener('click', () => {
      if (dayObj.day < 30) {
        const target = dayObj.day + 1;
        state.selectedDay = target;
        const tw = contentData.weeks.find(w => w.days.some(x => x.day === target));
        if (tw) state.activeWeek = tw.number;
        saveState();
        renderDaysTab();
      }
    });
  }

  // TAB 2: HOJA SOS + DESCARGA MENTAL
  let breathInterval = null;
  let breathSeconds = 60;
  let dumpInterval = null;
  let dumpSeconds = 180;

  function fmtClock(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${m < 10 ? '0' + m : m}:${s < 10 ? '0' + s : s}`;
  }

  function updateBreathPhase(elapsed) {
    const cycle = elapsed % 12; // 4s inhala + 2s retén + 6s exhala
    if (cycle < 4) return 'Inhala suave por la nariz… (4s)';
    if (cycle < 6) return 'Retén con calma… (2s)';
    return 'Exhala despacio soltando los hombros… (6s)';
  }

  function syncSosTpu() {
    const ds = state.days[String(state.selectedDay)];
    const tpu = (ds && ds.tpuText && ds.tpuText.trim()) || (state.dump.top1 && state.dump.top1.trim()) || 'Define tu TPU en tu día de hoy';
    const el = document.getElementById('sos-current-tpu');
    if (el) el.textContent = tpu;
  }

  function renderSosTab() {
    const sosStack = document.getElementById('sos-stack');
    const lockWrap = document.getElementById('sos-lock-wrap');
    const rescueCard = document.getElementById('sos-rescue-card');
    const dumpDemoPill = document.getElementById('dump-demo-pill');

    // Descarga Mental de 3 minutos SIEMPRE disponible (también en muestra gratis Día 1)
    document.getElementById('dump-text').value = state.dump.text || '';
    document.getElementById('dump-top1').value = state.dump.top1 || '';
    document.getElementById('dump-top2').value = state.dump.top2 || '';

    if (!canAccessSos()) {
      if (sosStack) sosStack.classList.add('demo-dump-first');
      if (dumpDemoPill) dumpDemoPill.hidden = false;
      if (rescueCard) rescueCard.hidden = true;
      lockWrap.hidden = false;
      lockWrap.innerHTML = buildLockHtml(
        'Hoja SOS — Botón de Rescate (4–2–6)',
        'Ya puedes usar arriba tu Descarga Mental de 3 min gratis. Desbloquea el Botón SOS con temporizador de respiración 4–2–6 y protocolo de 6 pasos desde la Edición Esencial ($99 MXN).',
        'esencial'
      );
      return;
    }

    if (sosStack) sosStack.classList.remove('demo-dump-first');
    if (dumpDemoPill) dumpDemoPill.hidden = true;
    lockWrap.hidden = true;
    if (rescueCard) rescueCard.hidden = false;
    syncSosTpu();
    document.getElementById('sos-good-thing').value = state.sos.goodThing || '';
    document.getElementById('sos-count-note').textContent = state.sos.rescues > 0
      ? `Días rescatados con Hoja SOS: ${state.sos.rescues}`
      : 'Usa este protocolo cada vez que el día se sienta cuesta arriba.';
  }

  document.getElementById('btn-breath-start').addEventListener('click', () => {
    const btn = document.getElementById('btn-breath-start');
    if (breathInterval) {
      clearInterval(breathInterval);
      breathInterval = null;
      btn.textContent = 'Continuar';
      return;
    }
    if (breathSeconds <= 0) breathSeconds = 60;
    btn.textContent = 'Pausar';
    document.getElementById('breath-phase').textContent = updateBreathPhase(60 - breathSeconds);
    breathInterval = setInterval(() => {
      breathSeconds--;
      document.getElementById('breath-clock').textContent = fmtClock(Math.max(0, breathSeconds));
      if (breathSeconds <= 0) {
        clearInterval(breathInterval);
        breathInterval = null;
        btn.textContent = 'Iniciar 60 segundos';
        document.getElementById('breath-phase').textContent = '✓ ¡60 segundos completos! Sigue al Paso 2.';
        showToast('Respiración completada');
      } else {
        document.getElementById('breath-phase').textContent = updateBreathPhase(60 - breathSeconds);
      }
    }, 1000);
  });

  document.getElementById('btn-breath-reset').addEventListener('click', () => {
    clearInterval(breathInterval);
    breathInterval = null;
    breathSeconds = 60;
    document.getElementById('breath-clock').textContent = '01:00';
    document.getElementById('breath-phase').textContent = 'Paso 1 · Inhala 4s · Retén 2s · Exhala 6s';
    document.getElementById('btn-breath-start').textContent = 'Iniciar 60 segundos';
  });

  document.getElementById('sos-good-thing').addEventListener('input', e => {
    state.sos.goodThing = e.target.value;
    saveState();
  });

  document.getElementById('btn-save-sos').addEventListener('click', () => {
    state.sos.rescues = (state.sos.rescues || 0) + 1;
    state.sos.lastRescueDate = todayIso();
    saveState();
    renderSosTab();
    showToast('✓ Día rescatado. Regresaste a tu centro.');
  });

  document.getElementById('btn-dump-start').addEventListener('click', () => {
    const btn = document.getElementById('btn-dump-start');
    if (dumpInterval) {
      clearInterval(dumpInterval);
      dumpInterval = null;
      btn.textContent = 'Continuar';
      return;
    }
    if (dumpSeconds <= 0) dumpSeconds = 180;
    btn.textContent = 'Pausar';
    dumpInterval = setInterval(() => {
      dumpSeconds--;
      document.getElementById('dump-clock').textContent = fmtClock(Math.max(0, dumpSeconds));
      if (dumpSeconds <= 0) {
        clearInterval(dumpInterval);
        dumpInterval = null;
        btn.textContent = 'Iniciar 3 minutos';
        showToast('¡3 minutos completos! Ahora elige tus 2 prioridades.');
      }
    }, 1000);
  });

  document.getElementById('btn-dump-reset').addEventListener('click', () => {
    clearInterval(dumpInterval);
    dumpInterval = null;
    dumpSeconds = 180;
    document.getElementById('dump-clock').textContent = '03:00';
    document.getElementById('btn-dump-start').textContent = 'Iniciar 3 minutos';
  });

  document.getElementById('dump-text').addEventListener('input', e => {
    state.dump.text = e.target.value;
    saveState();
  });
  document.getElementById('dump-top1').addEventListener('input', e => {
    state.dump.top1 = e.target.value;
    saveState();
    syncSosTpu();
  });
  document.getElementById('dump-top2').addEventListener('input', e => {
    state.dump.top2 = e.target.value;
    saveState();
  });

  // TAB 3: TRIPLE ANCLA + DÍA BASE
  function renderBaseTab() {
    const lockWrap = document.getElementById('base-lock-wrap');
    const contentWrap = document.getElementById('base-content-wrap');

    if (!canAccessFullTools()) {
      lockWrap.hidden = false;
      contentWrap.hidden = true;
      lockWrap.innerHTML = buildLockHtml(
        'Mi Triple Ancla + Mi Día Base',
        'Configura tus 3 hábitos no negociables para días difíciles y tu estructura mínima de estabilidad en la Edición Completa ($199 MXN).',
        'completa'
      );
      return;
    }

    lockWrap.hidden = true;
    contentWrap.hidden = false;

    // Chips del libro
    const chipsWrap = document.getElementById('ancla-chips');
    chipsWrap.innerHTML = '';
    const examples = (contentData && contentData.tripleAnclaExamples) || [];
    examples.forEach((ex, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'chip';
      btn.textContent = ex.title;
      btn.addEventListener('click', () => {
        const slot = idx === 0 || idx === 1 ? 'a1' : (idx === 2 ? 'a2' : 'a3');
        state.tripleAncla[slot] = ex.title;
        saveState();
        renderBaseTab();
        showToast('Ancla agregada');
      });
      chipsWrap.appendChild(btn);
    });

    document.getElementById('ancla-1').value = state.tripleAncla.a1 || '';
    document.getElementById('ancla-2').value = state.tripleAncla.a2 || '';
    document.getElementById('ancla-3').value = state.tripleAncla.a3 || '';

    const today = todayIso();
    if (!state.tripleAncla.checksByDate[today]) {
      state.tripleAncla.checksByDate[today] = [false, false, false];
    }
    const checks = state.tripleAncla.checksByDate[today];
    const labels = [
      state.tripleAncla.a1 || 'Ancla 1 · Mente',
      state.tripleAncla.a2 || 'Ancla 2 · Día',
      state.tripleAncla.a3 || 'Ancla 3 · Orden / Dinero'
    ];
    const checksWrap = document.getElementById('ancla-checks');
    checksWrap.innerHTML = '';
    labels.forEach((lbl, i) => {
      const row = document.createElement('label');
      row.className = 'check-row' + (checks[i] ? ' checked' : '');
      row.innerHTML = `
        <input type="checkbox" ${checks[i] ? 'checked' : ''} />
        <div><strong>${esc(lbl)}</strong><span>Ancla ${i + 1} de hoy</span></div>
      `;
      row.querySelector('input').addEventListener('change', e => {
        checks[i] = e.target.checked;
        row.classList.toggle('checked', checks[i]);
        saveState();
        if (checks.every(Boolean)) showToast('🎉 ¡Triple Ancla completa hoy!');
      });
      checksWrap.appendChild(row);
    });

    document.getElementById('db-tpu').value = state.diaBase.tpu || '';
    document.getElementById('db-care').value = state.diaBase.care || '';
    document.getElementById('db-center').value = state.diaBase.center || '';
    document.getElementById('db-budget').value = state.diaBase.budget || '';
    document.getElementById('db-vida').value = state.diaBase.vida || '';
  }

  ['a1', 'a2', 'a3'].forEach((k, idx) => {
    document.getElementById(`ancla-${idx + 1}`).addEventListener('input', e => {
      state.tripleAncla[k] = e.target.value;
      saveState();
    });
  });

  [
    ['db-tpu', 'tpu'],
    ['db-care', 'care'],
    ['db-center', 'center'],
    ['db-budget', 'budget'],
    ['db-vida', 'vida']
  ].forEach(([elId, field]) => {
    document.getElementById(elId).addEventListener('input', e => {
      state.diaBase[field] = e.target.value;
      saveState();
    });
  });

  // TAB 4: DINERO REGLA 3-2-1
  document.getElementById('exp-cat-row').addEventListener('click', e => {
    const btn = e.target.closest('.cat-btn');
    if (!btn) return;
    selectedExpCat = btn.dataset.cat;
    document.querySelectorAll('#exp-cat-row .cat-btn').forEach(b => b.classList.toggle('active', b === btn));
  });

  function addExpenseFromForm() {
    if (!canAccessFullTools() && state.expenses.length >= 1) {
      showToast('En modo prueba puedes registrar 1 gasto de ejemplo. Activa Edición Completa ($199) para registros ilimitados.');
      const lockWrap = document.getElementById('dinero-lock-wrap');
      if (lockWrap) {
        lockWrap.hidden = false;
        lockWrap.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
      return;
    }
    const descEl = document.getElementById('exp-desc');
    const amtEl = document.getElementById('exp-amount');
    const desc = descEl.value.trim();
    const amount = parseFloat(amtEl.value);
    if (!desc || isNaN(amount) || amount <= 0) {
      showToast('Escribe concepto y monto válido');
      return;
    }
    state.expenses.unshift({
      id: 'exp_' + Date.now(),
      date: todayIso(),
      desc,
      amount: Number(amount.toFixed(2)),
      cat: selectedExpCat
    });
    saveState();
    descEl.value = '';
    amtEl.value = '';
    renderDineroTab();
    showToast(!canAccessFullTools() ? '✓ ¡Listo! Así se ve tu gasto con la Regla 3–2–1' : 'Gasto registrado');
  }

  document.getElementById('expense-form').addEventListener('submit', e => {
    e.preventDefault();
    addExpenseFromForm();
  });

  function fmtMoney(n) {
    const num = Number(n || 0);
    const hasCents = Math.abs(num % 1) > 0.001;
    return '$' + num.toLocaleString('es-MX', {
      minimumFractionDigits: hasCents ? 2 : 0,
      maximumFractionDigits: 2
    });
  }

  function renderDineroTab() {
    const lockWrap = document.getElementById('dinero-lock-wrap');
    const contentWrap = document.getElementById('dinero-content-wrap');
    const demoPill = document.getElementById('dinero-demo-pill');
    const addBtn = document.getElementById('btn-add-expense');
    const isFull = canAccessFullTools();

    contentWrap.hidden = false;

    if (!isFull) {
      if (demoPill) {
        demoPill.hidden = false;
        demoPill.textContent = state.expenses.length >= 1
          ? '✓ Ya probaste tu gasto de ejemplo (bórralo con × para probar otro)'
          : '✓ Modo prueba: registra 1 gasto de ejemplo hoy';
      }
      if (addBtn) {
        addBtn.textContent = state.expenses.length >= 1
          ? 'Desbloquear registros ilimitados ($199)'
          : 'Agregar mi gasto de prueba';
      }
      if (state.expenses.length >= 1) {
        lockWrap.hidden = false;
        lockWrap.innerHTML = buildLockHtml(
          '¡Así de rápido funciona Mi Dinero en Orden!',
          'Ya probaste la Regla 3–2–1 con un gasto real. Desbloquea registros ilimitados durante los 30 días y detecta tus fugas hormiga al instante en la Edición Completa ($199 MXN).',
          'completa'
        );
      } else {
        lockWrap.hidden = true;
      }
    } else {
      if (demoPill) demoPill.hidden = true;
      if (addBtn) addBtn.textContent = 'Agregar gasto';
      lockWrap.hidden = true;
    }

    const sums = { N: 0, U: 0, I: 0 };
    state.expenses.forEach(item => {
      if (sums[item.cat] !== undefined) sums[item.cat] += Number(item.amount || 0);
    });
    const total = sums.N + sums.U + sums.I;
    document.getElementById('sum-N').textContent = fmtMoney(sums.N);
    document.getElementById('sum-U').textContent = fmtMoney(sums.U);
    document.getElementById('sum-I').textContent = fmtMoney(sums.I);

    const impPct = total > 0 ? Math.round((sums.I / total) * 100) : 0;
    document.getElementById('exp-total-line').textContent = total > 0
      ? `Total registrado (${state.expenses.length}): ${fmtMoney(total)} MXN · Impulso representa ${impPct}%`
      : (!isFull
          ? 'Anota 1 gasto real de hoy (ej. $28 en café o agua) y mira cómo se clasifica al instante.'
          : 'Aún no registras gastos. Empieza anotando 1 gasto hoy.');

    const listEl = document.getElementById('expense-list');
    listEl.innerHTML = '';
    const catNames = { N: 'Necesario', U: 'Útil', I: 'Impulso' };
    state.expenses.forEach(item => {
      const row = document.createElement('div');
      row.className = 'exp-item';
      row.innerHTML = `
        <div class="exp-meta">
          <strong>${esc(item.desc)}</strong>
          <span>${esc(item.date)}</span>
        </div>
        <div class="exp-right">
          <span class="exp-tag ${item.cat}">${catNames[item.cat] || item.cat}</span>
          <strong>${fmtMoney(item.amount)}</strong>
          <button type="button" class="del-btn" aria-label="Eliminar">×</button>
        </div>
      `;
      row.querySelector('.del-btn').addEventListener('click', () => {
        state.expenses = state.expenses.filter(x => x.id !== item.id);
        saveState();
        renderDineroTab();
      });
      listEl.appendChild(row);
    });
  }

  // TAB 5: AVANCE (COMPARATIVA DÍA 1 VS 30 + RESPALDO)
  function renderCompareRadar() {
    const svgEl = document.getElementById('compare-radar');
    const cx = 170;
    const cy = 170;
    const maxR = 104;
    const count = DIMS.length;
    const pt = (idx, ratio) => {
      const angle = (-Math.PI / 2) + (idx * 2 * Math.PI / count);
      return { x: cx + Math.cos(angle) * maxR * ratio, y: cy + Math.sin(angle) * maxR * ratio };
    };

    let svg = '';
    for (let lvl = 1; lvl <= 5; lvl++) {
      const pts = DIMS.map((_, i) => {
        const p = pt(i, lvl / 5);
        return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
      }).join(' ');
      svg += `<polygon points="${pts}" fill="${lvl % 2 === 0 ? 'rgba(242,236,225,0.45)' : 'none'}" stroke="#DFD7C8" stroke-width="1" />`;
    }
    DIMS.forEach((d, i) => {
      const outer = pt(i, 1);
      svg += `<line x1="${cx}" y1="${cy}" x2="${outer.x.toFixed(1)}" y2="${outer.y.toFixed(1)}" stroke="#DFD7C8" stroke-width="1" />`;
      const lbl = pt(i, 1.28);
      const anchor = Math.abs(lbl.x - cx) < 12 ? 'middle' : (lbl.x > cx ? 'start' : 'end');
      svg += `<text x="${lbl.x.toFixed(1)}" y="${(lbl.y + 5).toFixed(1)}" text-anchor="${anchor}" fill="#1F1F1C" font-size="14" font-weight="700" font-family="Plus Jakarta Sans, sans-serif">${d.name}</text>`;
    });

    const d1Pts = DIMS.map((d, i) => {
      const v = Math.max(0.15, (Number(state.compare.day1[d.id]) || 1) / 5);
      const p = pt(i, v);
      return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
    }).join(' ');

    const d30Pts = DIMS.map((d, i) => {
      const v = Math.max(0.15, (Number(state.compare.day30[d.id]) || 1) / 5);
      const p = pt(i, v);
      return `${p.x.toFixed(1)},${p.y.toFixed(1)}`;
    }).join(' ');

    svg += `<polygon points="${d1Pts}" fill="rgba(198,125,91,0.14)" stroke="#C67D5B" stroke-width="2.4" stroke-dasharray="6 4" stroke-linejoin="round" />`;
    svg += `<polygon points="${d30Pts}" fill="rgba(74,93,78,0.24)" stroke="#4A5D4E" stroke-width="2.8" stroke-linejoin="round" />`;
    svgEl.innerHTML = svg;

    const avg1 = DIMS.reduce((a, d) => a + Number(state.compare.day1[d.id] || 0), 0) / DIMS.length;
    const avg30 = DIMS.reduce((a, d) => a + Number(state.compare.day30[d.id] || 0), 0) / DIMS.length;
    const diff = Number((avg30 - avg1).toFixed(1));
    const deltaEl = document.getElementById('compare-delta-summary');
    if (diff > 0) {
      deltaEl.textContent = `Promedio Día 1: ${avg1.toFixed(1)}/5 → Día 30: ${avg30.toFixed(1)}/5 (+${diff.toFixed(1)} pts de mayor orden y calma).`;
    } else if (diff === 0) {
      deltaEl.textContent = `Promedio actual: ${avg1.toFixed(1)}/5. Al llegar al Día 30 ajusta los controles de abajo para ver tu evolución.`;
    } else {
      deltaEl.textContent = `Promedio Día 1: ${avg1.toFixed(1)}/5 → Día 30: ${avg30.toFixed(1)}/5. Identificar qué bajó te muestra justo dónde volver a tu Día Base.`;
    }
  }

  function renderAvanceTab() {
    const lockWrap = document.getElementById('compare-lock-wrap');
    const compareCard = document.getElementById('compare-card');

    if (!canAccessFullTools()) {
      lockWrap.hidden = false;
      compareCard.hidden = true;
      lockWrap.innerHTML = buildLockHtml(
        'Comparativa Día 1 vs. Día 30',
        'Visualiza tu gráfica doble de avance entre el Día 1 y el Día 30 en la Edición Completa ($199 MXN).',
        'completa'
      );
      return;
    }

    lockWrap.hidden = true;
    compareCard.hidden = false;

    const buildSliders = (containerId, keyName) => {
      const wrap = document.getElementById(containerId);
      wrap.innerHTML = '';
      DIMS.forEach(d => {
        const val = Number(state.compare[keyName][d.id] || 2.5);
        const row = document.createElement('div');
        row.className = 'slider-row';
        row.innerHTML = `
          <label>${d.name}</label>
          <input type="range" min="1" max="5" step="0.5" value="${val}" />
          <span class="slider-val">${val.toFixed(1)}</span>
        `;
        const inp = row.querySelector('input');
        const out = row.querySelector('.slider-val');
        inp.addEventListener('input', e => {
          const v = Number(e.target.value);
          state.compare[keyName][d.id] = v;
          out.textContent = v.toFixed(1);
          saveState();
          renderCompareRadar();
        });
        wrap.appendChild(row);
      });
    };

    buildSliders('sliders-d1', 'day1');
    buildSliders('sliders-d30', 'day30');
    renderCompareRadar();
  }

  // Guardar enlace directo de acceso para Safari / nuevo celular (C5)
  const btnCopyAccess = document.getElementById('btn-copy-access-link');
  if (btnCopyAccess) {
    btnCopyAccess.addEventListener('click', async () => {
      const keyToUse = state.lastKey || (state.tier === 'completa' ? ACCESS_KEYS.completa[0] : ACCESS_KEYS.esencial[0]);
      const accessUrl = `${window.location.origin}${window.location.pathname}?clave=${encodeURIComponent(keyToUse)}`;
      try {
        await navigator.clipboard.writeText(accessUrl);
        showToast('✓ Enlace de acceso copiado (pégalo en Notas o Safari)');
      } catch (e) {
        window.prompt('Copia y guarda tu enlace de acceso:', accessUrl);
      }
    });
  }

  // Re-importar resultado del Test V.I.D.A. al Día 1 (H4)
  const btnReimportTest = document.getElementById('btn-reimport-test');
  if (btnReimportTest) {
    btnReimportTest.addEventListener('click', () => {
      const raw = localStorage.getItem(TEST_STORAGE_KEY);
      if (!raw) {
        showToast('Aún no hay un Test V.I.D.A. guardado en este navegador');
        return;
      }
      const fresh = importDay1FromTest();
      state.compare.day1 = { ...fresh };
      saveState();
      renderAvanceTab();
      showToast('✓ Resultado del Test V.I.D.A. importado al Día 1');
    });
  }

  // Respaldo JSON (archivo + copiar + pegar código en iPhone H7)
  document.getElementById('btn-export-json').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `vida-en-orden-respaldo-${todayIso()}.json`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    showToast('Respaldo descargado');
  });

  document.getElementById('btn-copy-backup').addEventListener('click', async () => {
    const text = JSON.stringify(state);
    try {
      await navigator.clipboard.writeText(text);
      showToast('Código de respaldo copiado');
    } catch (e) {
      showToast('Usa “Descargar respaldo (.json)” en este navegador');
    }
  });

  function restoreBackupJson(rawText) {
    try {
      const imported = JSON.parse(String(rawText || '').trim());
      if (!imported || typeof imported !== 'object') throw new Error('inválido');
      state = { ...defaultState(), ...imported };
      saveState();
      renderAll();
      showToast('✓ Progreso restaurado con éxito');
    } catch (err) {
      showToast('El código o archivo de respaldo no es válido');
    }
  }

  const btnPasteBackup = document.getElementById('btn-paste-backup');
  if (btnPasteBackup) {
    btnPasteBackup.addEventListener('click', async () => {
      let pasted = '';
      try {
        if (navigator.clipboard && navigator.clipboard.readText) {
          pasted = await navigator.clipboard.readText();
        }
      } catch (e) {
        pasted = '';
      }
      if (!pasted || !pasted.trim().startsWith('{')) {
        pasted = window.prompt('Pega aquí el código de respaldo que copiaste:') || '';
      }
      if (pasted.trim()) restoreBackupJson(pasted);
    });
  }

  document.getElementById('input-import-json').addEventListener('change', e => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => restoreBackupJson(reader.result);
    reader.readAsText(file);
    e.target.value = '';
  });

  function renderAll() {
    renderAccessUI();
    renderWelcome();
    renderDaysTab();
    renderSosTab();
    renderBaseTab();
    renderDineroTab();
    renderAvanceTab();
  }

  // Mostrar aviso de Safari si se abrió dentro de Instagram / TikTok (C5)
  const safariBanner = document.getElementById('inapp-safari-banner');
  if (safariBanner && isInAppBrowser()) {
    safariBanner.hidden = false;
  }

  // Si el usuario en modo prueba toca el botón cuando ya usó su 1 gasto, llévalo directo al desbloqueo sin pedirle llenar campos
  const btnAddExpense = document.getElementById('btn-add-expense');
  if (btnAddExpense) {
    btnAddExpense.addEventListener('click', e => {
      if (!canAccessFullTools() && state.expenses.length >= 1) {
        e.preventDefault();
        const lockWrap = document.getElementById('dinero-lock-wrap');
        if (lockWrap) {
          lockWrap.hidden = false;
          lockWrap.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }
        showToast('En modo prueba puedes probar 1 gasto (bórralo con × para probar otro) o desbloquear registros ilimitados.');
      }
    });
  }

  // Mini vista previa PDF con zoom al tocar
  const previewLightbox = document.getElementById('pdf-preview-lightbox');
  const previewLightboxImg = document.getElementById('pdf-lightbox-img');
  const previewLightboxCap = document.getElementById('pdf-lightbox-caption');
  const previewLightboxClose = document.getElementById('pdf-lightbox-close');
  if (previewLightbox && previewLightboxImg) {
    document.querySelectorAll('.pdf-thumb').forEach(btn => {
      btn.addEventListener('click', () => {
        previewLightboxImg.src = btn.dataset.src || '';
        previewLightboxImg.alt = btn.dataset.caption || 'Vista previa del Cuaderno PDF';
        if (previewLightboxCap) previewLightboxCap.textContent = btn.dataset.caption || '';
        previewLightbox.hidden = false;
      });
    });
    const closePreview = () => { previewLightbox.hidden = true; };
    if (previewLightboxClose) previewLightboxClose.addEventListener('click', closePreview);
    previewLightbox.addEventListener('click', e => {
      if (e.target === previewLightbox) closePreview();
    });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && !previewLightbox.hidden) closePreview();
    });
  }

  // Inicialización
  checkUrlKey();
  fetch(CONTENT_URL)
    .then(r => r.json())
    .then(data => {
      contentData = data;
      allDays = [];
      data.weeks.forEach(w => w.days.forEach(d => allDays.push(d)));
      renderAll();
      setWelcomeVisible(true);
    })
    .catch(() => {
      document.getElementById('day-content-area').innerHTML =
        '<div class="card"><p class="copy">No se pudo cargar el contenido de los 30 días. Recarga la página.</p></div>';
    });
})();
