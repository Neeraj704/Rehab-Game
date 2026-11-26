/* Game 2: Plasma Reactor Core — 3D Precision Compression Forge */
window.STB = window.STB || {};
window.STB.Games = window.STB.Games || {};

window.STB.Games.reactor = (() => {
  let root = null;
  let plasmaCore = null;
  let greenShell = null;
  let redOverloadShell = null;
  let gyroRings = [];
  let pylons = [];

  let phase = 'idle'; // 'idle' | 'burst'
  let burstTimer = 0;
  let pendingOutcome = null;

  const pctToRadius = pct => 0.45 + (Math.max(0, Math.min(100, pct)) / 100) * 3.1;

  return {
    mount: (engine, state) => {
      const p = state.profile();
      const trailObj = state.SHOP_ITEMS.trails.find(t => t.id === p.equipped.trail) || state.SHOP_ITEMS.trails[0];
      root = new THREE.Group();

      // Reactor Chamber Pedestal
      const base = new THREE.Mesh(
        new THREE.CylinderGeometry(5.8, 6.8, 0.7, 36),
        new THREE.MeshStandardMaterial({ color: 0x0f172a, metalness: 0.75, roughness: 0.28 })
      );
      base.position.y = -2.2;
      base.receiveShadow = true;
      root.add(base);

      const floorRing = new THREE.Mesh(
        new THREE.RingGeometry(4.2, 4.5, 48),
        new THREE.MeshBasicMaterial({ color: trailObj.hex, side: THREE.DoubleSide })
      );
      floorRing.rotation.x = -Math.PI / 2;
      floorRing.position.y = -1.84;
      root.add(floorRing);

      // 6 Surrounding Cryo Containment Pylons
      pylons = [];
      for (let i = 0; i < 6; i++) {
        const ang = (i / 6) * Math.PI * 2;
        const pylon = new THREE.Mesh(
          new THREE.CylinderGeometry(0.22, 0.35, 6.2, 12),
          new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.8, roughness: 0.2 })
        );
        pylon.position.set(Math.cos(ang) * 5.2, 0.9, Math.sin(ang) * 5.2);
        const cap = new THREE.Mesh(
          new THREE.SphereGeometry(0.28, 12, 12),
          new THREE.MeshBasicMaterial({ color: trailObj.hex })
        );
        cap.position.y = 3.2;
        pylon.add(cap);
        root.add(pylon);
        pylons.push(pylon);
      }

      // Live Expanding Plasma Core
      plasmaCore = new THREE.Mesh(
        new THREE.IcosahedronGeometry(1, 3),
        new THREE.MeshStandardMaterial({
          color: trailObj.hex,
          emissive: trailObj.hex,
          emissiveIntensity: 1.6,
          roughness: 0.15,
          metalness: 0.25
        })
      );
      plasmaCore.position.y = 1.6;
      root.add(plasmaCore);

      // Target Green Containment Shell (Wireframe + Soft Emissive Equator)
      greenShell = new THREE.Mesh(
        new THREE.SphereGeometry(1, 24, 18),
        new THREE.MeshBasicMaterial({ color: 0x10b981, wireframe: true, transparent: true, opacity: 0.55 })
      );
      greenShell.position.y = 1.6;
      root.add(greenShell);

      // Outer Red Overload Containment Barrier
      redOverloadShell = new THREE.Mesh(
        new THREE.TorusGeometry(1, 0.035, 10, 48),
        new THREE.MeshBasicMaterial({ color: 0xf43f5e, transparent: true, opacity: 0.72 })
      );
      redOverloadShell.position.y = 1.6;
      root.add(redOverloadShell);

      // 3 Articulated Rotating Gyroscopic Rings
      gyroRings = [];
      [0, 1, 2].forEach(i => {
        const torus = new THREE.Mesh(
          new THREE.TorusGeometry(2.6 + i * 0.55, 0.09, 14, 52),
          new THREE.MeshStandardMaterial({ color: 0xcbd5e1, metalness: 0.85, roughness: 0.2 })
        );
        torus.position.y = 1.6;
        torus.rotation.set(i * 0.9, i * 0.7, 0);
        root.add(torus);
        gyroRings.push(torus);
      });

      engine.scene.add(root);
      phase = 'idle';
    },
    unmount: engine => {
      if (root) engine.scene.remove(root);
      root = null;
    },
    syncTargetBand: runtime => {
      if (!greenShell || !redOverloadShell) return;
      const targetR = pctToRadius(runtime.targetCenter);
      const upperR = pctToRadius(runtime.targetCenter + runtime.targetHalfWidth);
      greenShell.scale.setScalar(targetR);
      redOverloadShell.scale.setScalar(upperR);
    },
    launchAttempt: (res, runtime, engine) => {
      phase = 'burst';
      burstTimer = 0;
      pendingOutcome = res;
      const rPeak = pctToRadius(res.peak);
      plasmaCore.scale.setScalar(rPeak);

      if (res.cls === 0) {
        engine.spawnBurst(plasmaCore.position, 0x10b981, 55, 14);
        engine.spawnShockwave(plasmaCore.position, 0x34d399, 10);
      } else if (res.cls === -1 || res.cls === 1) {
        engine.spawnBurst(plasmaCore.position, 0xf59e0b, 30, 10);
        engine.addShake(0.28);
      } else {
        engine.spawnBurst(plasmaCore.position, 0xf43f5e, 45, 14);
        engine.addShake(0.65);
      }
    },
    update: (dt, eff, runtime, engine, onComplete) => {
      if (!root || !plasmaCore) return;
      const shake = engine.consumeShake(dt);
      const camAng = performance.now() * 0.00022;
      engine.camera.position.lerp(
        new THREE.Vector3(Math.sin(camAng) * 2.4 + shake.x, 3.6 + shake.y, 11.2),
        Math.min(1, dt * 4)
      );
      engine.camera.lookAt(0, 1.5, 0);

      const spinSpeed = 0.6 + (eff / 100) * 3.8;
      gyroRings.forEach((gr, idx) => {
        gr.rotation.x += dt * spinSpeed * (idx % 2 === 0 ? 1 : -0.8);
        gr.rotation.y += dt * spinSpeed * 0.7;
      });
      greenShell.rotation.y += dt * 0.4;
      redOverloadShell.rotation.x = Math.sin(performance.now() * 0.0015) * 0.35;
      redOverloadShell.rotation.y += dt * 0.9;

      if (phase === 'idle') {
        const targetS = pctToRadius(eff);
        const curS = plasmaCore.scale.x + (targetS - plasmaCore.scale.x) * Math.min(1, dt * 12);
        plasmaCore.scale.setScalar(curS);
        const L = runtime.targetCenter - runtime.targetHalfWidth;
        const U = runtime.targetCenter + runtime.targetHalfWidth;
        const col = eff < L ? 0x22d3ee : eff <= U ? 0x10b981 : 0xf43f5e;
        plasmaCore.material.color.setHex(col);
        plasmaCore.material.emissive.setHex(col);
      } else if (phase === 'burst') {
        burstTimer += dt;
        plasmaCore.rotation.y += dt * 8;
        if (burstTimer > 0.55) {
          phase = 'idle';
          onComplete(pendingOutcome);
        }
      }
    }
  };
})();
