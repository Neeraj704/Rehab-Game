/* Unified Input Manager: Simulated Hold + HX710B USB Serial + BLE Wireless + Tinkercad */
window.STB = window.STB || {};

window.STB.Input = (() => {
  const ONSET_PCT = 7.0;
  const RELEASE_PCT = 3.5;

  let mode = 'simulated'; // 'simulated' | 'serial' | 'ble'
  let sensorLabel = 'Simulated';
  let liveDeltaKpa = 0;

  let serialPort = null;
  let serialReader = null;
  let serialWritable = null;
  let bleDevice = null;

  let holdingSim = false;
  let squeezeActive = false;
  let currentEffort = 0;
  let peakEffort = 0;
  let lockedOut = false; // prevents input during flight animation

  let listeners = {
    onReleasePeak: () => {},
    onStatusChange: () => {}
  };

  function isHardwareConnected() {
    return mode === 'serial' || mode === 'ble';
  }

  function notifyStatus(msg) {
    listeners.onStatusChange({ mode, sensorLabel, connected: isHardwareConnected(), msg });
  }

  function handleEffortSample(eff) {
    if (lockedOut) {
      currentEffort = Math.max(0, eff);
      return;
    }
    currentEffort = Math.max(0, Math.min(100, eff));
    if (!squeezeActive && currentEffort >= ONSET_PCT) {
      squeezeActive = true;
      peakEffort = currentEffort;
    } else if (squeezeActive) {
      if (currentEffort > peakEffort) peakEffort = currentEffort;
      if (currentEffort <= RELEASE_PCT) {
        const finalPeak = peakEffort;
        squeezeActive = false;
        peakEffort = 0;
        listeners.onReleasePeak(finalPeak);
      }
    }
  }

  function parseLine(line) {
    if (!line) return;
    if (line.startsWith('{')) {
      try {
        const msg = JSON.parse(line);
        if (msg.sensor) sensorLabel = String(msg.sensor);
        if (msg.type === 'sample') {
          if (typeof msg.delta_kpa === 'number') liveDeltaKpa = msg.delta_kpa;
          const pct = typeof msg.effort_pct === 'number'
            ? msg.effort_pct
            : ((msg.delta_kpa || 0) / 10.0) * 100;
          handleEffortSample(pct);
        } else if (msg.type === 'control_event' && msg.event === 'zero_accepted') {
          currentEffort = 0;
          squeezeActive = false;
          peakEffort = 0;
        }
      } catch (_) {}
      return;
    }
    const m = line.match(/Live Effort:\s*(\d+)%/i);
    if (m) {
      sensorLabel = 'Tinkercad Uno';
      handleEffortSample(Number(m[1]));
    }
  }

  async function connectUSB() {
    if (!('serial' in navigator)) {
      alert('Web Serial requires Chrome or Microsoft Edge.');
      return;
    }
    try {
      serialPort = await navigator.serial.requestPort();
      await serialPort.open({ baudRate: 115200 });
      mode = 'serial';
      sensorLabel = 'HX710B USB';
      notifyStatus('Connected via USB Serial (115200 baud)');

      const encoder = new TextEncoderStream();
      encoder.readable.pipeTo(serialPort.writable);
      serialWritable = encoder.writable.getWriter();

      const decoder = new TextDecoderStream();
      serialPort.readable.pipeTo(decoder.writable);
      serialReader = decoder.readable.getReader();

      let buf = '';
      (async () => {
        try {
          while (mode === 'serial') {
            const { value, done } = await serialReader.read();
            if (done) break;
            buf += value;
            const lines = buf.split(/\r?\n/);
            buf = lines.pop();
            for (const ln of lines) parseLine(ln.trim());
          }
        } catch (_) {
          if (mode === 'serial') disconnect();
        }
      })();
    } catch (err) {
      notifyStatus('USB cancelled or failed: ' + err.message);
    }
  }

  async function connectBLE() {
    if (!('bluetooth' in navigator)) {
      alert('Web Bluetooth requires Chrome or Edge.');
      return;
    }
    const NUS_SERVICE = '6e400001-b5a3-f393-e0a9-e50e24dcca9e';
    const NUS_TX = '6e400003-b5a3-f393-e0a9-e50e24dcca9e';
    try {
      bleDevice = await navigator.bluetooth.requestDevice({
        filters: [{ services: [NUS_SERVICE] }]
      });
      bleDevice.addEventListener('gattserverdisconnected', () => {
        if (mode === 'ble') disconnect();
      });
      const server = await bleDevice.gatt.connect();
      const service = await server.getPrimaryService(NUS_SERVICE);
      const tx = await service.getCharacteristic(NUS_TX);
      let bleBuf = '';
      tx.addEventListener('characteristicvaluechanged', e => {
        bleBuf += new TextDecoder().decode(e.target.value);
        const lines = bleBuf.split(/\r?\n/);
        bleBuf = lines.pop();
        for (const ln of lines) parseLine(ln.trim());
      });
      await tx.startNotifications();
      mode = 'ble';
      sensorLabel = 'BLE HX710B';
      notifyStatus(`Connected Wirelessly (${bleDevice.name || 'STB-R1'})`);
    } catch (err) {
      notifyStatus('BLE cancelled or failed: ' + err.message);
    }
  }

  async function disconnect() {
    mode = 'simulated';
    sensorLabel = 'Simulated';
    try { if (serialReader) await serialReader.cancel(); } catch (_) {}
    try { if (serialWritable) await serialWritable.close(); } catch (_) {}
    try { if (serialPort) await serialPort.close(); } catch (_) {}
    try { if (bleDevice && bleDevice.gatt && bleDevice.gatt.connected) bleDevice.gatt.disconnect(); } catch (_) {}
    serialPort = null;
    serialReader = null;
    serialWritable = null;
    bleDevice = null;
    notifyStatus('Using Simulated Ball Controller');
  }

  function sendZeroCommand() {
    if (mode === 'serial' && serialWritable) {
      serialWritable.write('z\n').catch(() => {});
    } else {
      currentEffort = 0;
      peakEffort = 0;
      squeezeActive = false;
    }
  }

  function beginSimHold() {
    if (isHardwareConnected() || lockedOut) return;
    holdingSim = true;
    if (!squeezeActive) {
      squeezeActive = true;
      peakEffort = currentEffort;
    }
  }

  function endSimHold() {
    if (!holdingSim) return;
    holdingSim = false;
    if (squeezeActive) {
      const finalPeak = Math.max(peakEffort, currentEffort);
      squeezeActive = false;
      peakEffort = 0;
      if (finalPeak >= ONSET_PCT) {
        listeners.onReleasePeak(finalPeak);
      }
    }
  }

  function tickSim(dt) {
    if (isHardwareConnected()) return;
    if (holdingSim && !lockedOut) {
      currentEffort = Math.min(100, currentEffort + dt * 52); // Smooth ~1.9s ramp 0->100
      if (currentEffort > peakEffort) peakEffort = currentEffort;
    } else if (!holdingSim) {
      currentEffort = Math.max(0, currentEffort - dt * 210);
    }
  }

  return {
    setCallbacks: cb => { listeners = { ...listeners, ...cb }; },
    setLockedOut: v => { lockedOut = Boolean(v); if (v) holdingSim = false; },
    connectUSB,
    connectBLE,
    disconnect,
    sendZeroCommand,
    beginSimHold,
    endSimHold,
    tickSim,
    isHardwareConnected,
    getEffort: () => currentEffort,
    getPeak: () => peakEffort,
    getDeltaKpa: () => isHardwareConnected() ? liveDeltaKpa : currentEffort * 0.12,
    getSourceLabel: () => sensorLabel,
    getMode: () => mode,
    isSqueezing: () => squeezeActive || holdingSim
  };
})();
