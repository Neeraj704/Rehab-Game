/* Game 3: Orbital Grav-Sling — 3D Space Trajectory Precision Launch */
window.STB = window.STB || {};
window.STB.Games = window.STB.Games || {};

window.STB.Games.orbit = (() => {
  let root = null;
  let craft = null;
  let planet = null;
  let warpPad = null;
  let asteroidWall = null;
  let arcDots = [];

  let phase = 'idle';
  let tFly = 0;
  let outcome = null;
  const LAUNCH_Z = 9;
  const effortToZ = pct => LAUNCH_Z - (Math.max(0, Math.min(100, pct)) / 100) * 34;

  return {
    mount: (engine, state) => {
      const p = state.profile();
      const trailObj = state.SHOP_ITEMS.trails.find(t => t.id === p.equipped.trail) || state.SHOP_ITEMS.trails[0];
      root = new THREE.Group();

      // Backdrop Ringed Exoplanet
      planet = new THREE.Group();
      planet.position.set(16, 8, -42);
      const sphere = new THREE.Mesh(
        new THREE.SphereGeometry(7.5, 32, 24),
        new THREE.MeshStandardMaterial({ color: 0x3b82f6, emissive: 0x1e3a8a, emissiveIntensity: 0.45, roughness: 0.6 })
      );
      const pring = new THREE.Mesh(
        new THREE.RingGeometry(9.5, 13.5, 48),
        new THREE.MeshBasicMaterial({ color: trailObj.hex, side: THREE.DoubleSide, transparent: true, opacity: 0.42 })
      );
      pring.rotation.x = Math.PI * 0.36;
      pring.rotation.y = 0.25;
      planet.add(sphere, pring);
      root.add(planet);

      // Foreground Magnetic Catapult Deck
      const launchDeck = new THREE.Mesh(
        new THREE.BoxGeometry(4.4, 0.5, 4.2),
        new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.75, roughness: 0.25 })
      );
      launchDeck.position.set(0, -0.35, LAUNCH_Z);
      root.add(launchDeck);

      // Distant Green Magnetic Warp Catcher Pad
      warpPad = new THREE.Group();
      const padBase = new THREE.Mesh(
        new THREE.CylinderGeometry(2.6, 3.0, 0.5, 24),
        new THREE.MeshStandardMaterial({ color: 0x064e3b, metalness: 0.6, roughness: 0.3 })
      );
      const warpHolo = new THREE.Mesh(
        new THREE.TorusGeometry(2.3, 0.14, 14, 42),
        new THREE.MeshStandardMaterial({ color: 0x10b981, emissive: 0x10b981, emissiveIntensity: 1.7 })
      );
      warpHolo.rotation.x = Math.PI / 2;
      warpHolo.position.y = 0.4;
      warpPad.add(padBase, warpHolo);
      warpPad.position.set(0, -0.25, -12);
      root.add(warpPad);

      // Overshoot Crimson Asteroid Shield Belt beyond the pad!
      asteroidWall = new THREE.Group();
      const rockMat = new THREE.MeshStandardMaterial({ color: 0x9f1239, emissive: 0xbe123c, emissiveIntensity: 0.55, roughness: 0.8 });
      for (let i = -3; i <= 3; i++) {
        const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(0.95 + (Math.abs(i) % 2) * 0.3, 0), rockMat);
        rock.position.set(i * 1.9, (i % 2) * 0.9 + 0.5, 0);
        asteroidWall.add(rock);
      }
      root.add(asteroidWall);

      // 18 Dotted Trajectory Preview Orbs
      arcDots = [];
      const dotGeo = new THREE.SphereGeometry(0.14, 8, 8);
      for (let i = 0; i < 18; i++) {
        const dm = new THREE.MeshBasicMaterial({ color: trailObj.hex, transparent: true, opacity: 0.85 });
        const d = new THREE.Mesh(dotGeo, dm);
        root.add(d);
        arcDots.push(d);
      }

      craft = engine.buildHeroCraft(p.equipped.craft, trailObj.hex);
      craft.position.set(0, 0.35, LAUNCH_Z);
      root.add(craft);

      engine.scene.add(root);
      phase = 'idle';
    },
    unmount: engine => {
      if (root) engine.scene.remove(root);
      root = null;
    },
    syncTargetBand: runtime => {
      if (!warpPad || !asteroidWall) return;
      const targetZ = effortToZ(runtime.targetCenter);
      const upperZ = effortToZ(runtime.targetCenter + runtime.targetHalfWidth);
      warpPad.position.z = targetZ;
      asteroidWall.position.z = upperZ - 2.8;
    },
    launchAttempt: (res, runtime, engine) => {
      outcome = res;
      phase = 'flying';
      tFly = 0;
      engine.spawnShockwave(craft.position, 0x22d3ee, 4);
    },
    update: (dt, eff, runtime, engine, onComplete) => {
      if (!root || !craft) return;
      if (planet) planet.rotation.y += dt * 0.08;
      asteroidWall.children.forEach((r, i) => {
        r.rotation.x += dt * (0.4 + i * 0.08);
        r.rotation.y += dt * 0.6;
      });

      if (phase === 'idle') {
        const pullBack = (eff / 100) * 1.8;
        craft.position.set(0, 0.35, LAUNCH_Z + pullBack);
        const projZ = effortToZ(eff);
        const L = runtime.targetCenter - runtime.targetHalfWidth;
        const U = runtime.targetCenter + runtime.targetHalfWidth;
        const dotCol = eff < L ? 0x22d3ee : eff <= U ? 0x10b981 : 0xf43f5e;

        arcDots.forEach((d, idx) => {
          d.visible = eff > 4;
          const f = (idx + 1) / arcDots.length;
          const z = THREE.MathUtils.lerp(LAUNCH_Z, projZ, f);
          const peakH = 2.5 + (eff / 100) * 4.5;
          const y = 0.35 + Math.sin(f * Math.PI) * peakH;
          d.position.set(0, y, z);
          d.material.color.setHex(dotCol);
        });

        const shake = engine.consumeShake(dt);
        engine.camera.position.lerp(new THREE.Vector3(6.5 + shake.x, 7.2 + shake.y, 17.5), Math.min(1, dt * 4));
        engine.camera.lookAt(0, 1.2, -5);
      } else if (phase === 'flying') {
        arcDots.forEach(d => { d.visible = false; });
        tFly += dt;
        const dur = 0.85;
        const u = Math.min(1, tFly / dur);
        let landZ = effortToZ(outcome.peak);
        if (outcome.cls === 0) landZ = warpPad.position.z;
        else if (outcome.cls < 0) landZ = Math.max(warpPad.position.z + 3.2, landZ);
        else landZ = Math.min(asteroidWall.position.z + 0.5, landZ);

        const z = THREE.MathUtils.lerp(LAUNCH_Z, landZ, u);
        const peakH = 3.2 + (outcome.peak / 100) * 4.8;
        const y = outcome.cls < 0 && u > 0.78
          ? 0.35 + Math.sin(u * Math.PI) * peakH - (u - 0.78) * 14
          : 0.35 + Math.sin(u * Math.PI) * peakH;
        craft.position.set(0, y, z);

        engine.camera.position.lerp(new THREE.Vector3(5.5, y + 4.5, z + 10), Math.min(1, dt * 6));
        engine.camera.lookAt(0, Math.max(0, y * 0.5), z - 4);

        if (u >= 1) {
          phase = 'recover';
          tFly = 0;
          if (outcome.cls === 0) {
            engine.spawnBurst(warpPad.position, 0x10b981, 50, 13);
            engine.spawnShockwave(warpPad.position, 0x34d399, 8);
          } else {
            engine.spawnBurst(craft.position, outcome.cls > 0 ? 0xf43f5e : 0xf59e0b, 35, 11);
            engine.addShake(0.45);
          }
          onComplete(outcome);
        }
      } else if (phase === 'recover') {
        tFly += dt;
        if (tFly > 0.5) {
          phase = 'idle';
          craft.position.set(0, 0.35, LAUNCH_Z);
        }
      }
    }
  };
})();
