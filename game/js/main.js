/* Main Application Controller: Connects 3D Engine, 4 Games, Hangar Shop, Input & Clinical HUD */
(() => {
  const { State, Audio, Input, Engine3D, Games } = window.STB;

  const $ = id => document.getElementById(id);

  // Polyfill fallback for <dialog closedby="any"> when browser lacks closedBy
  if (!('closedBy' in HTMLDialogElement.prototype)) {
    const outside = (e, dlg) => {
      const r = dlg.getBoundingClientRect();
      return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
    };
    document.querySelectorAll('dialog[closedby="any"]').forEach(dlg => {
      let pressedOut = false;
      dlg.addEventListener('pointerdown', e => { pressedOut = outside(e, dlg); });
      dlg.addEventListener('pointerup', e => {
        if (pressedOut && outside(e, dlg)) dlg.close('');
      });
    });
  }

  // Clear dialog returnValue on close per modern-web-guidance
  document.querySelectorAll('dialog').forEach(dlg => {
    dlg.addEventListener('close', () => { dlg.returnValue = ''; });
  });

  let activeModule = null;
  let calloutTimer = null;

  function showCallout(text, kind = 'pass', ms = 1800) {
    const el = $('hudCallout');
    el.textContent = text;
    el.className = `callout-banner show ${kind}`;
    clearTimeout(calloutTimer);
    calloutTimer = setTimeout(() => el.classList.remove('show'), ms);
  }

  function applyCurrentTheme() {
    const p = State.profile();
    const theme = State.SHOP_ITEMS.themes.find(t => t.id === p.equipped.theme) || State.SHOP_ITEMS.themes[0];
    Engine3D.applyTheme(theme);
  }

  function mountActiveGame() {
    if (activeModule) activeModule.unmount(Engine3D);
    applyCurrentTheme();
    activeModule = Games[State.runtime.activeGame] || Games.skyRing;
    activeModule.mount(Engine3D, State);
    activeModule.syncTargetBand(State.runtime);
    refreshHUD();
  }

  function syncTargetUI() {
    const { targetCenter, targetHalfWidth, nearMargin } = State.runtime;
    const L = targetCenter - targetHalfWidth;
    const U = targetCenter + targetHalfWidth;
    const nearL = Math.max(0, L - nearMargin);
    const nearU = Math.min(100, U + nearMargin);

    $('zoneNear').style.left = nearL + '%';
    $('zoneNear').style.width = (nearU - nearL) + '%';
    $('zoneGreen').style.left = L + '%';
    $('zoneGreen').style.width = (U - L) + '%';
    $('legendBand').textContent = `Green Target: ${L}%–${U}%`;
    $('engBounds').textContent = `${L}–${U}%`;

    if (activeModule) activeModule.syncTargetBand(State.runtime);
  }

  function refreshHUD() {
    const p = State.profile();
    const r = State.runtime;
    const gMeta = State.GAMES.find(g => g.id === r.activeGame) || State.GAMES[0];

    $('hudGameTitle').textContent = gMeta.name;
    $('hudPatientLine').textContent = `Patient: ${p.name} · Day ${p.day}`;
    $('hudCleared').textContent = r.dayCleared;
    $('hudGoal').textContent = p.goalReps;
    $('hudScore').textContent = r.score;
    $('hudCredits').textContent = p.credits;
    $('hudReps').textContent = r.totalReps;
    $('hangarCreditsLbl').textContent = p.credits;

    const avgP = r.precisionSamples.length
      ? Math.round(r.precisionSamples.reduce((a, b) => a + b, 0) / r.precisionSamples.length) + '%'
      : '--';
    $('hudPrec').textContent = avgP;

    $('engClinCap').textContent = `${p.minEff}–${p.maxEff}%`;
    $('engMisses').textContent = `${r.lowMisses} / ${r.highMisses}`;
    $('engSource').textContent = Input.getSourceLabel();

    const sBtn = $('btnSensor');
    if (Input.isHardwareConnected()) {
      sBtn.textContent = `Live: ${Input.getSourceLabel()}`;
      sBtn.classList.add('hw-live');
    } else {
      sBtn.textContent = 'Sensor: Sim';
      sBtn.classList.remove('hw-live');
    }

    document.querySelectorAll('.mode-chip').forEach(btn => {
      btn.classList.toggle('active', btn.dataset.game === r.activeGame);
    });

    syncTargetUI();
  }

  function switchGame(gameId) {
    if (!Games[gameId]) return;
    State.runtime.activeGame = gameId;
    State.pickNextTarget(false);
    mountActiveGame();
    const meta = State.GAMES.find(g => g.id === gameId);
    showCallout(`Entered ${meta.name}`, 'pass', 1400);
  }

  // Evaluate squeeze after release (BOTH under & over squeeze miss!)
  Input.setCallbacks({
    onReleasePeak: peak => {
      Audio.playLaunch();
      Input.setLockedOut(true);
      const outcome = State.recordCompletedAttempt(peak);

      // Show peak needle marker briefly
      const peakEl = $('effortPeak');
      peakEl.style.left = Math.min(100, Math.round(peak)) + '%';
      peakEl.style.opacity = '1';
      setTimeout(() => { peakEl.style.opacity = '0'; }, 1200);

      activeModule.launchAttempt(outcome, State.runtime, Engine3D);
    },
    onStatusChange: info => {
      $('sensorStatusMsg').textContent = info.msg;
      $('disconnectHwBtn').style.display = info.connected ? 'inline-flex' : 'none';
      refreshHUD();
    }
  });

  function onAttemptVisualFinished(outcome) {
    Input.setLockedOut(false);
    const p = State.profile();

    if (outcome.cls === 0) {
      Audio.playPass();
      showCallout(`GREEN PASS! +${outcome.earnedCredits} Cr (${outcome.prec}% Precision)`, 'pass', 1800);
      if (State.runtime.dayCleared >= p.goalReps) {
        State.commitSessionLog(Input.getSourceLabel());
        showCallout(`Day Goal Complete! Next Session Level Unlocked!`, 'pass', 2800);
        State.resetSessionCounters();
      } else {
        State.pickNextTarget(true);
      }
    } else if (outcome.cls === -1) {
      Audio.playNear();
      showCallout('Yellow Near Miss — Slightly Firmer Squeeze', 'near', 1700);
    } else if (outcome.cls === -2) {
      Audio.playMissLow();
      showCallout('Under-Squeezed! Squeeze Stronger Into Green', 'miss', 1700);
    } else if (outcome.cls === 1) {
      Audio.playNear();
      showCallout('Yellow Near Miss — Slightly Gentler Next Try', 'near', 1700);
    } else {
      Audio.playMissOver();
      showCallout('Overshoot! Hit Upper Limit — Ease Back to Green', 'miss', 1800);
    }

    refreshHUD();
  }

  // Modal Renderers
  function openArcadeModal() {
    const wrap = $('arcadeCards');
    wrap.innerHTML = '';
    State.GAMES.forEach(g => {
      const card = document.createElement('button');
      card.type = 'button';
      card.className = 'arcade-card' + (State.runtime.activeGame === g.id ? ' selected' : '');
      card.innerHTML = `<span class="badge">${g.tag}</span><strong>${g.name}</strong><p>${g.desc}</p>`;
      card.onclick = () => {
        switchGame(g.id);
        $('arcadeDialog').close('');
      };
      wrap.appendChild(card);
    });
    $('arcadeDialog').showModal();
  }

  function openHangarModal() {
    const body = $('hangarBody');
    const p = State.profile();
    $('hangarCreditsLbl').textContent = p.credits;

    const sections = [
      { key: 'crafts', title: '3D Ships & Cores', check: id => p.equipped.craft === id },
      { key: 'trails', title: 'Plasma & Glow Signatures', check: id => p.equipped.trail === id },
      { key: 'themes', title: '3D Arena Atmospheres', check: id => p.equipped.theme === id },
      { key: 'items', title: 'Tactical Mod Items (Toggle Active)', check: id => p.equipped.items.includes(id) }
    ];

    body.innerHTML = '';
    sections.forEach(sec => {
      const h = document.createElement('div');
      h.className = 'shop-section-title';
      h.textContent = sec.title;
      body.appendChild(h);

      const grid = document.createElement('div');
      grid.className = 'card-grid';
      State.SHOP_ITEMS[sec.key].forEach(item => {
        const unlocked = p.unlocked.includes(item.id);
        const equipped = sec.check(item.id);
        const row = document.createElement('div');
        row.className = 'item-chip' + (equipped ? ' equipped' : '');

        const info = document.createElement('div');
        info.innerHTML = `<strong>${item.name}</strong><div style="font-size:0.74rem;color:var(--muted);">${item.desc || 'Visual energy theme'}</div>`;
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'btn ' + (equipped ? 'btn-success' : unlocked ? 'btn-primary' : '');
        btn.textContent = equipped ? 'Equipped' : unlocked ? 'Equip' : `${item.cost} Cr`;
        btn.onclick = () => {
          const r = State.buyOrEquip(sec.key, item.id);
          if (!r.ok) {
            showCallout(`Need ${item.cost} Credits — Earn by Squeezing!`, 'near', 1500);
            return;
          }
          if (r.newlyUnlocked) Audio.playUnlock();
          mountActiveGame();
          openHangarModal();
        };
        row.append(info, btn);
        grid.appendChild(row);
      });
      body.appendChild(grid);
    });

    if (!$('hangarDialog').open) $('hangarDialog').showModal();
  }

  function openPatientModal() {
    const listWrap = $('profilesListWrap');
    const all = State.getAllPatients();
    listWrap.innerHTML = '<div class="shop-section-title" style="margin-top:0;">Saved Patients</div>';
    Object.entries(all).forEach(([key, prof]) => {
      const row = document.createElement('div');
      row.className = 'profile-row';
      const active = key === State.getCurrentKey();
      row.innerHTML = `<div><strong>${prof.name}</strong> <span style="color:var(--muted);font-size:0.78rem;">(${prof.hand} Hand · Day ${prof.day} · ${prof.minEff}–${prof.maxEff}%)</span></div>`;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'btn ' + (active ? 'btn-success' : 'btn-primary');
      btn.textContent = active ? 'Active' : 'Select';
      btn.onclick = () => {
        State.selectPatient(key);
        mountActiveGame();
        $('patientDialog').close('');
      };
      row.appendChild(btn);
      listWrap.appendChild(row);
    });
    $('patientDialog').showModal();
  }

  function openReportModal() {
    const p = State.profile();
    $('repHeader').textContent = `Patient: ${p.name} (${p.id}) · Target Hand: ${p.hand} · Clinician Safe Bounds: ${p.minEff}%–${p.maxEff}%`;

    const logs = p.logs;
    const totalClears = logs.reduce((s, x) => s + x.cleared, 0) + State.runtime.dayCleared;
    const totalAttempts = logs.reduce((s, x) => s + x.reps, 0) + State.runtime.totalReps;
    const avgPrec = logs.length
      ? Math.round(logs.reduce((s, x) => s + x.precision, 0) / logs.length)
      : (State.runtime.precisionSamples.length
        ? Math.round(State.runtime.precisionSamples.reduce((a, b) => a + b, 0) / State.runtime.precisionSamples.length)
        : 100);

    $('repKpis').innerHTML = `
      <div class="kpi-box"><span>Sessions Completed</span><strong>${logs.length}</strong></div>
      <div class="kpi-box"><span>Total Targets Cleared</span><strong>${totalClears}</strong></div>
      <div class="kpi-box"><span>Total Repetitions</span><strong>${totalAttempts}</strong></div>
      <div class="kpi-box"><span>Avg Control Precision</span><strong>${avgPrec}%</strong></div>
    `;

    // Render SVG Trend Sparkline
    const svg = $('repTrendSvg');
    const pts = logs.length
      ? logs.map(x => x.precision)
      : (State.runtime.precisionSamples.length ? State.runtime.precisionSamples : [75, 84, 91]);
    const w = 760;
    const h = 130;
    const coords = pts.map((v, i) => {
      const x = pts.length === 1 ? w / 2 : 30 + (i / (pts.length - 1)) * (w - 60);
      const y = h - 20 - (Math.max(0, Math.min(100, v)) / 100) * (h - 40);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    });
    svg.innerHTML = `
      <line x1="25" y1="${h - 20}" x2="${w - 25}" y2="${h - 20}" stroke="rgba(148,163,184,0.25)" />
      <polyline fill="none" stroke="#22d3ee" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" points="${coords.join(' ')}" />
      ${coords.map((pt, i) => {
        const [cx, cy] = pt.split(',');
        return `<circle cx="${cx}" cy="${cy}" r="4.5" fill="#10b981" stroke="#ffffff" stroke-width="1.5"><title>${pts[i]}%</title></circle>`;
      }).join('')}
    `;

    const tbody = $('repTableBody');
    tbody.innerHTML = '';
    const rows = logs.length ? logs : [{
      day: p.day,
      world: (State.GAMES.find(g => g.id === State.runtime.activeGame) || State.GAMES[0]).name,
      sensor: Input.getSourceLabel(),
      reps: State.runtime.totalReps,
      cleared: State.runtime.dayCleared,
      accuracy: State.runtime.validAttempts ? Math.round((State.runtime.successfulAttempts / State.runtime.validAttempts) * 100) : 100,
      precision: avgPrec,
      band: `${p.minEff}%–${p.maxEff}%`
    }];
    rows.forEach(rw => {
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <th>Day ${rw.day}</th>
        <td data-col="World">${rw.world}</td>
        <td data-col="Sensor">${rw.sensor}</td>
        <td data-col="Reps / Clears">${rw.reps} / ${rw.cleared}</td>
        <td data-col="Accuracy">${rw.accuracy}%</td>
        <td data-col="Precision">${rw.precision}%</td>
        <td data-col="Band">${rw.band}</td>
      `;
      tbody.appendChild(tr);
    });

    $('reportDialog').showModal();
  }

  // Event Bindings
  $('btnArcadeHub').onclick = openArcadeModal;
  $('btnHangar').onclick = openHangarModal;
  $('btnSensor').onclick = () => $('sensorDialog').showModal();
  $('btnProfiles').onclick = openPatientModal;
  $('btnReport').onclick = openReportModal;
  $('btnPrintReport').onclick = () => window.print();

  $('btnEng').onclick = e => {
    const open = $('engDrawer').classList.toggle('open');
    e.currentTarget.setAttribute('aria-pressed', String(open));
  };

  $('btnAudio').onclick = e => {
    const on = Audio.toggle();
    e.currentTarget.textContent = on ? 'SFX On' : 'SFX Muted';
  };

  $('btnFullscreen').onclick = async () => {
    try {
      if (!document.fullscreenElement) await document.documentElement.requestFullscreen();
      else await document.exitFullscreen();
    } catch (_) {}
  };

  $('connectUsbBtn').onclick = () => Input.connectUSB();
  $('connectBleBtn').onclick = () => Input.connectBLE();
  $('disconnectHwBtn').onclick = () => Input.disconnect();
  $('btnZeroSim').onclick = () => Input.sendZeroCommand();
  $('btnNewGate').onclick = () => {
    State.pickNextTarget(true);
    refreshHUD();
  };

  document.querySelectorAll('.mode-chip').forEach(btn => {
    btn.onclick = () => switchGame(btn.dataset.game);
  });

  $('patientForm').addEventListener('submit', e => {
    e.preventDefault();
    const name = $('inName').value.trim();
    const minEff = Number($('inMinEff').value);
    const maxEff = Number($('inMaxEff').value);
    const goalReps = Number($('inGoalReps').value);
    const errEl = $('formErrMsg');

    if (!name || Number.isNaN(minEff) || Number.isNaN(maxEff) || maxEff - minEff < 15) {
      errEl.classList.add('show');
      return;
    }
    errEl.classList.remove('show');
    State.createPatient({
      name,
      hand: $('inHand').value,
      minEff: Math.max(10, Math.min(55, minEff)),
      maxEff: Math.max(40, Math.min(95, maxEff)),
      goalReps: Math.max(5, Math.min(25, goalReps || 10))
    });
    mountActiveGame();
    $('patientDialog').close('');
  });

  // Simulated Hold Controls (Pointer + Keyboard Spacebar + Hotkeys)
  const padBtn = $('squeezePadBtn');
  padBtn.addEventListener('pointerdown', e => {
    e.preventDefault();
    padBtn.classList.add('holding');
    Input.beginSimHold();
  });
  window.addEventListener('pointerup', () => {
    padBtn.classList.remove('holding');
    Input.endSimHold();
  });
  window.addEventListener('pointercancel', () => {
    padBtn.classList.remove('holding');
    Input.endSimHold();
  });

  const anyDialogOpen = () => Boolean(document.querySelector('dialog[open]'));
  window.addEventListener('keydown', e => {
    if (anyDialogOpen()) return;
    if (e.code === 'Space' && !e.repeat) {
      e.preventDefault();
      padBtn.classList.add('holding');
      Input.beginSimHold();
    } else if (e.key === '1') switchGame('skyRing');
    else if (e.key === '2') switchGame('reactor');
    else if (e.key === '3') switchGame('orbit');
    else if (e.key === '4') switchGame('aqua');
    else if (e.key === 'f' || e.key === 'F') $('btnFullscreen').click();
  });
  window.addEventListener('keyup', e => {
    if (e.code === 'Space') {
      padBtn.classList.remove('holding');
      Input.endSimHold();
    }
  });

  // Main 60 FPS Render Loop
  let lastTs = performance.now();
  function frame(ts) {
    const dt = Math.min(0.05, (ts - lastTs) / 1000);
    lastTs = ts;

    Input.tickSim(dt);
    const eff = Input.getEffort();
    const shown = Math.round(eff);

    // Sync HUD Squeeze Bar & Live Color Cue
    $('hudPct').textContent = shown + '%';
    $('padPct').textContent = shown + '%';
    $('effortBar').setAttribute('aria-valuenow', String(shown));
    $('effortFill').style.width = shown + '%';
    $('effortNeedle').style.left = shown + '%';
    $('engKpa').textContent = Input.getDeltaKpa().toFixed(2) + ' kPa';

    const scale = 1 - (eff / 100) * 0.18;
    padBtn.style.transform = `scale(${scale.toFixed(3)})`;

    const cls = State.classifyPeak(eff);
    const dot = $('zoneDot');
    const txt = $('zoneText');
    if (eff < 4) {
      dot.style.color = '#64748b';
      dot.style.background = '#64748b';
      txt.textContent = 'Relaxed — Hold Space or Squeeze Ball';
    } else if (cls.cls === 0) {
      dot.style.color = '#10b981';
      dot.style.background = '#10b981';
      txt.textContent = 'IN GREEN TARGET — Release Now!';
      Audio.pulseInGreen();
    } else if (cls.cls === -1) {
      dot.style.color = '#f59e0b';
      dot.style.background = '#f59e0b';
      txt.textContent = 'Almost Green — Squeeze Slightly More';
    } else if (cls.cls === -2) {
      dot.style.color = '#38bdf8';
      dot.style.background = '#38bdf8';
      txt.textContent = 'Charging Up — Keep Squeezing';
    } else if (cls.cls === 1) {
      dot.style.color = '#f59e0b';
      dot.style.background = '#f59e0b';
      txt.textContent = 'High Near Limit — Release Gentler!';
    } else {
      dot.style.color = '#f43f5e';
      dot.style.background = '#f43f5e';
      txt.textContent = 'OVER-SQUEEZE ZONE! Ease Back';
    }

    if (activeModule) activeModule.update(dt, eff, State.runtime, Engine3D, onAttemptVisualFinished);
    Engine3D.updateFX(dt);
    Engine3D.render();

    requestAnimationFrame(frame);
  }

  // Boot!
  mountActiveGame();
  showCallout('3D Arcade Ready — Hold Space or Ball to Squeeze!', 'pass', 2200);
  requestAnimationFrame(frame);
})();
