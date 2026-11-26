/* Web Audio Procedural 3D Arcade Sound Engine */
window.STB = window.STB || {};

window.STB.Audio = (() => {
  let ctx = null;
  let enabled = true;
  let lastZoneToneMs = 0;

  function ensureCtx() {
    if (!enabled) return null;
    if (!ctx) {
      const AudioCtor = window.AudioContext || window.webkitAudioContext;
      if (AudioCtor) ctx = new AudioCtor();
    }
    if (ctx && ctx.state === 'suspended') ctx.resume();
    return ctx;
  }

  function tone(freq, dur = 0.14, type = 'sine', vol = 0.14, slideTo = null) {
    const ac = ensureCtx();
    if (!ac) return;
    const now = ac.currentTime;
    const osc = ac.createOscillator();
    const gain = ac.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, now);
    if (slideTo) osc.frequency.exponentialRampToValueAtTime(slideTo, now + dur);
    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(vol, now + 0.015);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + dur);
    osc.connect(gain);
    gain.connect(ac.destination);
    osc.start(now);
    osc.stop(now + dur + 0.02);
  }

  return {
    isEnabled: () => enabled,
    toggle: () => {
      enabled = !enabled;
      return enabled;
    },
    pulseInGreen: () => {
      const now = performance.now();
      if (now - lastZoneToneMs > 280) {
        lastZoneToneMs = now;
        tone(660, 0.07, 'triangle', 0.05, 880);
      }
    },
    playLaunch: () => {
      tone(190, 0.18, 'sawtooth', 0.08, 420);
    },
    playPass: () => {
      tone(523.25, 0.14, 'triangle', 0.16);
      setTimeout(() => tone(659.25, 0.16, 'triangle', 0.15), 70);
      setTimeout(() => tone(783.99, 0.24, 'sine', 0.17), 140);
      setTimeout(() => tone(1046.5, 0.34, 'sine', 0.14), 220);
    },
    playNear: () => {
      tone(440, 0.14, 'triangle', 0.12);
      setTimeout(() => tone(392, 0.22, 'triangle', 0.11), 110);
    },
    playMissLow: () => {
      tone(240, 0.22, 'sawtooth', 0.1, 140);
    },
    playMissOver: () => {
      tone(320, 0.11, 'square', 0.09, 120);
      setTimeout(() => tone(180, 0.24, 'sawtooth', 0.1, 95), 95);
    },
    playUnlock: () => {
      [587, 740, 880, 1175].forEach((f, i) => setTimeout(() => tone(f, 0.16, 'triangle', 0.13), i * 65));
    }
  };
})();
