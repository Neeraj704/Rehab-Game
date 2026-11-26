/* Core State, Clinical Progression, Multi-Patient Store & 3D Armory Catalog */
window.STB = window.STB || {};

window.STB.State = (() => {
  const STORAGE_KEY = 'stb_r1_3d_arcade_v1';

  const GAMES = [
    {
      id: 'skyRing',
      name: 'Sky-Ring Canyon',
      tag: '3D Flight',
      desc: 'Charge hovercraft thrust to match the suspended 3D Halo Ring height. Under-squeeze drops low; over-squeeze clips the upper laser shield.'
    },
    {
      id: 'reactor',
      name: 'Plasma Reactor Core',
      tag: 'Force Forge',
      desc: 'Compress the gyroscopic containment sphere cleanly inside the glowing green shell before plasma overheats into red overload.'
    },
    {
      id: 'orbit',
      name: 'Orbital Grav-Sling',
      tag: 'Space Launch',
      desc: 'Pull back the magnetic catapult rail across deep space to land on the distant Warp Platform without falling short or hitting asteroids.'
    },
    {
      id: 'aqua',
      name: 'Abyssal Dive',
      tag: 'Deep Trench',
      desc: 'Steer the 3D Bathysphere submarine through bioluminescent sonar arches while avoiding upper crush ridges and seafloor vents.'
    }
  ];

  const SHOP_ITEMS = {
    crafts: [
      { id: 'valkyrie', name: 'Valkyrie Dart', cost: 0, desc: 'Sleek twin-wing aero interceptor' },
      { id: 'phantom', name: 'Phantom Stealth', cost: 45, desc: 'Forward-swept triple-thruster craft' },
      { id: 'chrono', name: 'Chrono-Orb MK2', cost: 90, desc: 'Gyro-ringed levitation core' },
      { id: 'titan', name: 'Solar Phoenix', cost: 140, desc: 'Heavy quad-wing reactor ship' }
    ],
    trails: [
      { id: 'cyan', name: 'Arc Cyan Plasma', cost: 0, hex: 0x22d3ee, css: '#22d3ee' },
      { id: 'emerald', name: 'Bio Emerald Flux', cost: 35, hex: 0x10b981, css: '#10b981' },
      { id: 'gold', name: 'Helios Nova Gold', cost: 65, hex: 0xf59e0b, css: '#f59e0b' },
      { id: 'violet', name: 'Hyperion Violet', cost: 100, hex: 0xa855f7, css: '#a855f7' }
    ],
    themes: [
      { id: 'aurora', name: 'Orbital Aurora', cost: 0, sky: 0x050a18, fog: 0x060c1d, key: 0x67e8f9 },
      { id: 'cyber', name: 'Neon Synth Grid', cost: 50, sky: 0x0d041a, fog: 0x140629, key: 0xe879f9 },
      { id: 'solar', name: 'Solar Canyon Dusk', cost: 80, sky: 0x1a0b07, fog: 0x26110a, key: 0xfbbf24 },
      { id: 'abyss', name: 'Deep Trench Blue', cost: 110, sky: 0x02121a, fog: 0x031a24, key: 0x2dd4bf }
    ],
    items: [
      { id: 'haloSight', name: 'Laser Sight Projector', cost: 40, desc: 'Projects extra 3D guide rings toward target band' },
      { id: 'overdrive', name: 'Combo Credit Core', cost: 75, desc: '+50% bonus credits on consecutive green passes' }
    ]
  };

  const DEFAULT_PROFILES = {
    guest: {
      id: 'P-101',
      name: 'Demo Patient',
      hand: 'Right',
      minEff: 20,
      maxEff: 85,
      goalReps: 10,
      day: 1,
      credits: 120,
      unlocked: ['valkyrie', 'cyan', 'aurora'],
      equipped: { craft: 'valkyrie', trail: 'cyan', theme: 'aurora', items: [] },
      logs: []
    }
  };

  let allPatients = {};
  try {
    allPatients = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}');
  } catch (_) {}

  if (!Object.keys(allPatients).length) {
    allPatients = structuredClone(DEFAULT_PROFILES);
  }

  let currentKey = Object.keys(allPatients)[0];

  const runtime = {
    activeGame: 'skyRing',
    targetCenter: 46,
    targetHalfWidth: 10,
    nearMargin: 10,
    score: 0,
    streak: 0,
    dayCleared: 0,
    totalReps: 0,
    validAttempts: 0,
    successfulAttempts: 0,
    lowMisses: 0,
    highMisses: 0,
    precisionSamples: [],
    lastOutcome: null
  };

  function profile() {
    return allPatients[currentKey];
  }

  function save() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(allPatients));
    } catch (_) {}
  }

  function clampBand() {
    const p = profile();
    const minCenter = Math.max(15, p.minEff + runtime.targetHalfWidth);
    const maxCenter = Math.min(88, p.maxEff - runtime.targetHalfWidth);
    runtime.targetCenter = Math.max(minCenter, Math.min(maxCenter, runtime.targetCenter));
  }

  function pickNextTarget(randomize = true) {
    const p = profile();
    const minC = Math.max(18, p.minEff + runtime.targetHalfWidth);
    const maxC = Math.min(85, p.maxEff - runtime.targetHalfWidth);
    if (!randomize || maxC <= minC) {
      runtime.targetCenter = Math.round((minC + maxC) / 2);
      return;
    }
    // Jump meaningfully so patient cannot memorize a single muscular position
    let candidate = Math.round(minC + Math.random() * (maxC - minC));
    if (Math.abs(candidate - runtime.targetCenter) < 12 && maxC - minC >= 24) {
      candidate = runtime.targetCenter > (minC + maxC) / 2 ? minC + 4 : maxC - 4;
    }
    runtime.targetCenter = Math.round(candidate);
  }

  function classifyPeak(peak) {
    const L = runtime.targetCenter - runtime.targetHalfWidth;
    const U = runtime.targetCenter + runtime.targetHalfWidth;
    const M = runtime.nearMargin;
    if (peak >= L && peak <= U) return { cls: 0, kind: 'pass', lower: L, upper: U };
    if (peak < L) return { cls: peak >= L - M ? -1 : -2, kind: peak >= L - M ? 'near_low' : 'miss_low', lower: L, upper: U };
    return { cls: peak <= U + M ? 1 : 2, kind: peak <= U + M ? 'near_high' : 'miss_high', lower: L, upper: U };
  }

  function recordCompletedAttempt(peak) {
    const p = profile();
    const res = classifyPeak(peak);
    runtime.totalReps += 1;
    runtime.validAttempts += 1;

    const errDist = Math.abs(peak - runtime.targetCenter);
    const prec = Math.max(0, Math.round(100 - errDist * 1.45));
    runtime.precisionSamples.push(prec);

    let earnedCredits = 0;
    if (res.cls === 0) {
      runtime.successfulAttempts += 1;
      runtime.dayCleared += 1;
      runtime.streak += 1;
      const bonus = p.equipped.items.includes('overdrive') && runtime.streak >= 2 ? 18 : 10;
      earnedCredits = bonus + Math.round(prec / 20);
      p.credits += earnedCredits;
      runtime.score += 120 + runtime.streak * 25 + Math.round(prec * 0.5);
    } else {
      runtime.streak = 0;
      earnedCredits = 3; // Effort participation credit keeps patient motivated
      p.credits += earnedCredits;
      if (res.cls < 0) runtime.lowMisses += 1;
      else runtime.highMisses += 1;
    }

    runtime.lastOutcome = { ...res, peak, prec, earnedCredits };
    save();
    return runtime.lastOutcome;
  }

  function commitSessionLog(sensorLabel) {
    const p = profile();
    const avgPrec = runtime.precisionSamples.length
      ? Math.round(runtime.precisionSamples.reduce((a, b) => a + b, 0) / runtime.precisionSamples.length)
      : 100;
    const acc = runtime.validAttempts ? Math.round((runtime.successfulAttempts / runtime.validAttempts) * 100) : 100;
    const gameMeta = GAMES.find(g => g.id === runtime.activeGame) || GAMES[0];
    p.logs.push({
      day: p.day,
      world: gameMeta.name,
      sensor: sensorLabel,
      reps: runtime.totalReps,
      cleared: runtime.dayCleared,
      accuracy: acc,
      precision: avgPrec,
      band: `${p.minEff}%–${p.maxEff}%`
    });
    p.day += 1;
    // Bounded clinical progression inside safe ceiling
    p.maxEff = Math.min(95, p.maxEff + 2);
    save();
  }

  function resetSessionCounters() {
    runtime.score = 0;
    runtime.streak = 0;
    runtime.dayCleared = 0;
    runtime.totalReps = 0;
    runtime.validAttempts = 0;
    runtime.successfulAttempts = 0;
    runtime.lowMisses = 0;
    runtime.highMisses = 0;
    runtime.precisionSamples = [];
    clampBand();
    pickNextTarget(false);
  }

  function buyOrEquip(category, itemId) {
    const p = profile();
    const item = SHOP_ITEMS[category].find(x => x.id === itemId);
    if (!item) return { ok: false };
    const isUnlocked = p.unlocked.includes(itemId);
    if (!isUnlocked) {
      if (p.credits < item.cost) return { ok: false, reason: 'credits' };
      p.credits -= item.cost;
      p.unlocked.push(itemId);
    }
    if (category === 'crafts') p.equipped.craft = itemId;
    else if (category === 'trails') p.equipped.trail = itemId;
    else if (category === 'themes') p.equipped.theme = itemId;
    else if (category === 'items') {
      const idx = p.equipped.items.indexOf(itemId);
      if (idx >= 0) p.equipped.items.splice(idx, 1);
      else p.equipped.items.push(itemId);
    }
    save();
    return { ok: true, newlyUnlocked: !isUnlocked, item };
  }

  return {
    GAMES,
    SHOP_ITEMS,
    getAllPatients: () => allPatients,
    getCurrentKey: () => currentKey,
    selectPatient: key => {
      if (allPatients[key]) {
        currentKey = key;
        resetSessionCounters();
        save();
      }
    },
    createPatient: data => {
      const key = `${data.name.toLowerCase().replace(/[^a-z0-9]+/g, '_')}_${Date.now().toString(36)}`;
      allPatients[key] = {
        id: 'P-' + Math.floor(100 + Math.random() * 899),
        name: data.name,
        hand: data.hand,
        minEff: data.minEff,
        maxEff: data.maxEff,
        goalReps: data.goalReps,
        day: 1,
        credits: 80,
        unlocked: ['valkyrie', 'cyan', 'aurora'],
        equipped: { craft: 'valkyrie', trail: 'cyan', theme: 'aurora', items: [] },
        logs: []
      };
      currentKey = key;
      resetSessionCounters();
      save();
    },
    profile,
    runtime,
    pickNextTarget,
    classifyPeak,
    recordCompletedAttempt,
    commitSessionLog,
    resetSessionCounters,
    buyOrEquip,
    save
  };
})();
