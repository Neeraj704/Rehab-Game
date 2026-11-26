/* Game 1: Sky-Ring Canyon — 3D Graded Altitude Hovercraft Flight */
window.STB = window.STB || {};
window.STB.Games = window.STB.Games || {};

window.STB.Games.skyRing = (() => {
  let root = null;
  let craft = null;
  let gateGroup = null;
  let targetRing = null;
  let upperLaser = null;
  let lowerBar = null;
  let crystalOrb = null;
  let aimBeam = null;
  let floorGrid = null;
  let pylons = [];

  let phase = 'idle'; // 'idle' | 'flying' | 'recover'
  let timer = 0;
  let outcome = null;
  let startPos = new THREE.Vector3(0, 1.3, 6);
  let targetPos = new THREE.Vector3(0, 4, -18);

  const effortToY = pct => 0.8 + (Math.max(0, Math.min(100, pct)) / 100) * 6.8;

  function buildTrack(trailHex, items) {
    root = new THREE.Group();

    // Neon Canyon Ground + Glowing Lane Grid
    const floorMat = new THREE.MeshStandardMaterial({ color: 0x091124, roughness: 0.75, metalness: 0.3 });
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 180), floorMat);
    floor.rotation.x = -Math.PI / 2;
    floor.position.z = -35;
    floor.receiveShadow = true;
    root.add(floor);

    floorGrid = new THREE.GridHelper(120, 48, trailHex, 0x1e293b);
    floorGrid.position.set(0, 0.03, -35);
    root.add(floorGrid);

    // Canyon Flanking Energy Pylons (scrolling toward player for speed sensation)
    pylons = [];
    const pylonGeo = new THREE.BoxGeometry(1.1, 10, 1.1);
    const pylonMat = new THREE.MeshStandardMaterial({ color: 0x1e293b, metalness: 0.6, roughness: 0.35 });
    const stripGeo = new THREE.BoxGeometry(0.18, 9.5, 0.18);
    const stripMat = new THREE.MeshBasicMaterial({ color: trailHex });
    for (let i = 0; i < 16; i++) {
      const z = 12 - i * 8;
      [-7.5, 7.5].forEach(x => {
        const py = new THREE.Group();
        const body = new THREE.Mesh(pylonGeo, pylonMat);
        body.position.y = 5;
        const glow = new THREE.Mesh(stripGeo, stripMat);
        glow.position.set(x > 0 ? -0.58 : 0.58, 5, 0);
        py.add(body, glow);
        py.position.set(x, 0, z);
        root.add(py);
        pylons.push(py);
      });
    }

    // Target 3D Halo Ring + Upper Laser Hazard + Lower Canyon Block
    gateGroup = new THREE.Group();
    gateGroup.position.set(0, 0, -18);

    targetRing = new THREE.Mesh(
      new THREE.TorusGeometry(1.85, 0.16, 16, 48),
      new THREE.MeshStandardMaterial({ color: 0x059669, emissive: 0x10b981, emissiveIntensity: 0.85, roughness: 0.22 })
    );
    gateGroup.add(targetRing);

    // Inner Energy Membrane Ring
    const innerRing = new THREE.Mesh(
      new THREE.TorusGeometry(1.42, 0.04, 8, 36),
      new THREE.MeshBasicMaterial({ color: 0x34d399, transparent: true, opacity: 0.72 })
    );
    targetRing.add(innerRing);

    // Floating Bonus Orb inside ring
    crystalOrb = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.42, 0),
      new THREE.MeshStandardMaterial({ color: 0xf59e0b, emissive: 0xd97706, emissiveIntensity: 0.8, metalness: 0.7, roughness: 0.15 })
    );
    targetRing.add(crystalOrb);

    // Upper Crimson Laser Barrier (Over-squeeze hazard!)
    upperLaser = new THREE.Mesh(
      new THREE.CylinderGeometry(0.18, 0.18, 12, 16),
      new THREE.MeshStandardMaterial({ color: 0xe11d48, emissive: 0xf43f5e, emissiveIntensity: 0.9 })
    );
    upperLaser.rotation.z = Math.PI / 2;
    gateGroup.add(upperLaser);

    // Lower Block Barrier (Under-squeeze hazard!)
    lowerBar = new THREE.Mesh(
      new THREE.BoxGeometry(11, 1.4, 1.4),
      new THREE.MeshStandardMaterial({ color: 0x9f1239, emissive: 0xe11d48, emissiveIntensity: 0.45, roughness: 0.5 })
    );
    gateGroup.add(lowerBar);

    root.add(gateGroup);

    // Holographic Laser Sight Aim Line from craft toward ring
    const sightPts = [new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 0, -24)];
    const sightGeo = new THREE.BufferGeometry().setFromPoints(sightPts);
    const sightMat = new THREE.LineDashedMaterial({
      color: items.includes('haloSight') ? 0x10b981 : 0x38bdf8,
      dashSize: 0.7,
      gapSize: 0.45,
      transparent: true,
      opacity: items.includes('haloSight') ? 0.95 : 0.65
    });
    aimBeam = new THREE.Line(sightGeo, sightMat);
    aimBeam.computeLineDistances();
    root.add(aimBeam);
  }

  return {
    mount: (engine, state) => {
      const p = state.profile();
      const trailObj = state.SHOP_ITEMS.trails.find(t => t.id === p.equipped.trail) || state.SHOP_ITEMS.trails[0];
      buildTrack(trailObj.hex, p.equipped.items);
      craft = engine.buildHeroCraft(p.equipped.craft, trailObj.hex);
      craft.position.set(0, effortToY(0), 6);
      root.add(craft);
      engine.scene.add(root);
      phase = 'idle';
      timer = 0;
    },
    unmount: engine => {
      if (root) engine.scene.remove(root);
      root = null;
      craft = null;
    },
    syncTargetBand: runtime => {
      if (!targetRing) return;
      const midY = effortToY(runtime.targetCenter);
      const halfSpanY = ((runtime.targetHalfWidth / 100) * 6.8);
      targetRing.position.y = midY;
      targetRing.scale.setScalar(Math.max(0.75, Math.min(1.25, halfSpanY * 1.45)));
      upperLaser.position.y = Math.min(9.5, midY + Math.max(2.1, halfSpanY + 1.15));
      lowerBar.position.y = Math.max(-0.4, midY - Math.max(2.3, halfSpanY + 1.35));
    },
    launchAttempt: (res, runtime, engine) => {
      outcome = res;
      phase = 'flying';
      timer = 0;
      startPos.copy(craft.position);
      let destY = effortToY(res.peak);
      if (res.cls === 0) destY = targetRing.position.y;
      else if (res.cls < 0) destY = Math.min(targetRing.position.y - 2.15, Math.max(0.55, destY));
      else destY = Math.max(upperLaser.position.y - 0.1, destY);
      targetPos.set(0, destY, -18);
      engine.spawnShockwave(craft.position, 0x22d3ee, 4.5);
    },
    update: (dt, eff, runtime, engine, onComplete) => {
      if (!root || !craft) return;
      const scrollSpeed = phase === 'flying' ? 28 : 14;
      for (const py of pylons) {
        py.position.z += dt * scrollSpeed;
        if (py.position.z > 20) py.position.z -= 128;
      }
      if (floorGrid) {
        floorGrid.position.z = ((floorGrid.position.z + dt * scrollSpeed + 35) % 2.5) - 35;
      }
      if (crystalOrb) crystalOrb.rotation.y += dt * 3.2;
      if (targetRing) targetRing.rotation.z += dt * 0.8;
      if (craft.userData.spinners) {
        craft.userData.spinners[0].rotation.z += dt * 2.5;
        craft.userData.spinners[1].rotation.y += dt * 1.8;
      }

      if (phase === 'idle') {
        const desiredY = effortToY(eff * 0.88);
        craft.position.y += (desiredY - craft.position.y) * Math.min(1, dt * 10);
        craft.position.z += (6 - craft.position.z) * Math.min(1, dt * 8);
        craft.rotation.x = THREE.MathUtils.clamp((desiredY - craft.position.y) * 0.25, -0.35, 0.35);
        craft.rotation.z = Math.sin(performance.now() * 0.0022) * 0.08;

        // Live target-mapped preview line shows where current pressure aims
        const previewY = effortToY(eff);
        const pts = [craft.position.clone(), new THREE.Vector3(0, previewY, -18)];
        aimBeam.geometry.setFromPoints(pts);
        aimBeam.computeLineDistances();
        aimBeam.visible = eff > 3;

        const clsLive = eff >= (runtime.targetCenter - runtime.targetHalfWidth) && eff <= (runtime.targetCenter + runtime.targetHalfWidth)
          ? 0x10b981
          : eff > (runtime.targetCenter + runtime.targetHalfWidth) ? 0xf43f5e : 0x22d3ee;
        aimBeam.material.color.setHex(clsLive);
        craft.userData.craftLight.color.setHex(clsLive);

        // Smooth chase camera
        const shake = engine.consumeShake(dt);
        engine.camera.position.lerp(new THREE.Vector3(0 + shake.x, 3.8 + craft.position.y * 0.28 + shake.y, 14), Math.min(1, dt * 5));
        engine.camera.lookAt(0, craft.position.y * 0.65 + 1.5, -10);
      } else if (phase === 'flying') {
        aimBeam.visible = false;
        timer += dt;
        const T = 0.72;
        const u = Math.min(1, timer / T);
        const ease = u * (2 - u);

        craft.position.lerpVectors(startPos, targetPos, ease);
        craft.position.y += Math.sin(u * Math.PI) * 1.35;
        craft.rotation.z = u * Math.PI * (outcome.cls === 0 ? 2 : 0.4);

        engine.camera.position.lerp(new THREE.Vector3(2.2, craft.position.y + 1.8, craft.position.z + 8.5), Math.min(1, dt * 8));
        engine.camera.lookAt(0, targetRing.position.y, -18);

        if (u >= 1) {
          phase = 'recover';
          timer = 0;
          if (outcome.cls === 0) {
            engine.spawnBurst(targetRing.position, 0x10b981, 46, 13);
            engine.spawnShockwave(targetRing.position, 0x34d399, 9);
          } else if (outcome.cls === -1 || outcome.cls === 1) {
            engine.spawnBurst(craft.position, 0xf59e0b, 28, 9);
            engine.addShake(0.35);
          } else {
            engine.spawnBurst(craft.position, 0xf43f5e, 38, 12);
            engine.addShake(0.6);
          }
          onComplete(outcome);
        }
      } else if (phase === 'recover') {
        timer += dt;
        craft.position.z -= dt * 16;
        if (timer > 0.55) {
          phase = 'idle';
          craft.position.set(0, effortToY(0), 6);
          craft.rotation.set(0, 0, 0);
        }
      }
    }
  };
})();
