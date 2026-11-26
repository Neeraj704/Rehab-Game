/* Game 4: Abyssal Dive — 3D Bioluminescent Ocean Trench & Sonar Arches */
window.STB = window.STB || {};
window.STB.Games = window.STB.Games || {};

window.STB.Games.aqua = (() => {
  let root = null;
  let sub = null;
  let sonarArch = null;
  let crushIce = null;
  let magmaVent = null;
  let kelpPillars = [];
  let bubbles = [];

  let phase = 'idle';
  let tDive = 0;
  let outcome = null;
  const startPos = new THREE.Vector3(0, 1.5, 6);
  const endPos = new THREE.Vector3(0, 4, -18);

  const effortToDepthY = pct => 0.9 + (Math.max(0, Math.min(100, pct)) / 100) * 6.5;

  return {
    mount: (engine, state) => {
      const p = state.profile();
      const trailObj = state.SHOP_ITEMS.trails.find(t => t.id === p.equipped.trail) || state.SHOP_ITEMS.trails[0];
      root = new THREE.Group();

      // Bioluminescent Seafloor
      const sand = new THREE.Mesh(
        new THREE.PlaneGeometry(80, 160, 20, 20),
        new THREE.MeshStandardMaterial({ color: 0x052e3b, roughness: 0.9 })
      );
      sand.rotation.x = -Math.PI / 2;
      sand.position.z = -30;
      root.add(sand);

      // Swaying Bioluminescent Kelp Towers
      kelpPillars = [];
      const kelpMat = new THREE.MeshStandardMaterial({ color: 0x0d9488, emissive: 0x14b8a6, emissiveIntensity: 0.4 });
      for (let i = 0; i < 14; i++) {
        const z = 10 - i * 8;
        [-6.8, 6.8].forEach(x => {
          const k = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.45, 7, 8), kelpMat);
          k.position.set(x + (Math.random() - 0.5) * 1.4, 3.2, z);
          root.add(k);
          kelpPillars.push(k);
        });
      }

      // Rising Bubbles
      bubbles = [];
      const bGeo = new THREE.SphereGeometry(0.12, 8, 8);
      const bMat = new THREE.MeshBasicMaterial({ color: 0x99f6e4, transparent: true, opacity: 0.55 });
      for (let i = 0; i < 40; i++) {
        const b = new THREE.Mesh(bGeo, bMat);
        b.position.set((Math.random() - 0.5) * 18, Math.random() * 10, (Math.random() - 0.5) * 30 - 5);
        root.add(b);
        bubbles.push(b);
      }

      // Sonar Ring Hoop (Safe Green Window) + Upper Ice Shelf + Lower Hydrothermal Vent
      sonarArch = new THREE.Mesh(
        new THREE.TorusGeometry(1.9, 0.16, 16, 48),
        new THREE.MeshStandardMaterial({ color: 0x059669, emissive: 0x10b981, emissiveIntensity: 0.9 })
      );
      sonarArch.position.set(0, 4, -18);
      root.add(sonarArch);

      crushIce = new THREE.Mesh(
        new THREE.BoxGeometry(11, 1.5, 1.6),
        new THREE.MeshStandardMaterial({ color: 0x9f1239, emissive: 0xe11d48, emissiveIntensity: 0.6 })
      );
      crushIce.position.set(0, 7.5, -18);
      root.add(crushIce);

      magmaVent = new THREE.Mesh(
        new THREE.ConeGeometry(2.6, 2.2, 8),
        new THREE.MeshStandardMaterial({ color: 0x9a3412, emissive: 0xea580c, emissiveIntensity: 0.7 })
      );
      magmaVent.position.set(0, 0.6, -18);
      root.add(magmaVent);

      // Sleek 3D Bathysphere Sub Craft
      sub = engine.buildHeroCraft(p.equipped.craft, trailObj.hex);
      sub.position.set(0, 1.2, 6);
      root.add(sub);

      engine.scene.add(root);
      phase = 'idle';
    },
    unmount: engine => {
      if (root) engine.scene.remove(root);
      root = null;
    },
    syncTargetBand: runtime => {
      if (!sonarArch) return;
      const midY = effortToDepthY(runtime.targetCenter);
      sonarArch.position.y = midY;
      crushIce.position.y = Math.min(9.6, midY + 2.5);
      magmaVent.position.y = Math.max(0.2, midY - 2.8);
    },
    launchAttempt: (res, runtime, engine) => {
      outcome = res;
      phase = 'diving';
      tDive = 0;
      startPos.copy(sub.position);
      let y = effortToDepthY(res.peak);
      if (res.cls === 0) y = sonarArch.position.y;
      else if (res.cls < 0) y = Math.min(sonarArch.position.y - 2.1, y);
      else y = Math.max(crushIce.position.y - 0.3, y);
      endPos.set(0, y, -18);
      engine.spawnShockwave(sub.position, 0x2dd4bf, 4.5);
    },
    update: (dt, eff, runtime, engine, onComplete) => {
      if (!root || !sub) return;
      const spd = phase === 'diving' ? 22 : 9;
      for (const k of kelpPillars) {
        k.position.z += dt * spd;
        if (k.position.z > 16) k.position.z -= 112;
        k.rotation.z = Math.sin(performance.now() * 0.002 + k.position.z) * 0.14;
      }
      for (const b of bubbles) {
        b.position.y += dt * 1.9;
        if (b.position.y > 10) b.position.y = 0.1;
      }
      sonarArch.rotation.z -= dt * 0.9;

      if (phase === 'idle') {
        const previewY = effortToDepthY(eff * 0.85);
        sub.position.y += (previewY - sub.position.y) * Math.min(1, dt * 8);
        sub.position.z = 6;
        const shake = engine.consumeShake(dt);
        engine.camera.position.lerp(new THREE.Vector3(shake.x, 3.5 + sub.position.y * 0.3 + shake.y, 13.8), Math.min(1, dt * 4));
        engine.camera.lookAt(0, sub.position.y * 0.6 + 1.4, -10);
      } else if (phase === 'diving') {
        tDive += dt;
        const u = Math.min(1, tDive / 0.76);
        sub.position.lerpVectors(startPos, endPos, u * (2 - u));
        engine.camera.position.lerp(new THREE.Vector3(-2.2, sub.position.y + 1.8, sub.position.z + 8.5), Math.min(1, dt * 7));
        engine.camera.lookAt(0, sonarArch.position.y, -18);

        if (u >= 1) {
          phase = 'recover';
          tDive = 0;
          if (outcome.cls === 0) {
            engine.spawnBurst(sonarArch.position, 0x2dd4bf, 45, 12);
            engine.spawnShockwave(sonarArch.position, 0x10b981, 8);
          } else {
            engine.spawnBurst(sub.position, outcome.cls > 0 ? 0xf43f5e : 0xf59e0b, 32, 10);
            engine.addShake(0.42);
          }
          onComplete(outcome);
        }
      } else if (phase === 'recover') {
        tDive += dt;
        sub.position.z -= dt * 14;
        if (tDive > 0.5) {
          phase = 'idle';
          sub.position.set(0, effortToDepthY(0), 6);
        }
      }
    }
  };
})();
