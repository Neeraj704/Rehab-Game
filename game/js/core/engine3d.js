/* Three.js Studio 3D Renderer, PBR Materials, Particle Burst FX & Hero Craft Factory */
window.STB = window.STB || {};

window.STB.Engine3D = (() => {
  const container = document.getElementById('glRoot');
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.98;
  renderer.outputEncoding = THREE.sRGBEncoding;
  container.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x050a18);
  scene.fog = new THREE.FogExp2(0x060c1d, 0.015);

  const camera = new THREE.PerspectiveCamera(54, window.innerWidth / window.innerHeight, 0.1, 420);
  camera.position.set(0, 4.5, 13.5);

  // Build procedural studio reflection environment so metallic 3D hulls glisten!
  function buildStudioEnvMap() {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 256;
    const c = canvas.getContext('2d');
    const grad = c.createLinearGradient(0, 0, 0, 256);
    grad.addColorStop(0, '#38bdf8');
    grad.addColorStop(0.45, '#1e293b');
    grad.addColorStop(0.55, '#090f1f');
    grad.addColorStop(1, '#020617');
    c.fillStyle = grad;
    c.fillRect(0, 0, 512, 256);
    // Soft bright studio strips
    c.fillStyle = 'rgba(255,255,255,0.85)';
    c.fillRect(60, 28, 150, 22);
    c.fillStyle = 'rgba(34,211,238,0.8)';
    c.fillRect(300, 44, 160, 18);
    const tex = new THREE.CanvasTexture(canvas);
    tex.mapping = THREE.EquirectangularReflectionMapping;
    tex.encoding = THREE.sRGBEncoding;
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envRT = pmrem.fromEquirectangular(tex);
    tex.dispose();
    pmrem.dispose();
    return envRT.texture;
  }
  scene.environment = buildStudioEnvMap();

  // Global Studio 3-Point Lighting
  const hemiLight = new THREE.HemisphereLight(0x38bdf8, 0x090f1f, 0.55);
  scene.add(hemiLight);

  const dirLight = new THREE.DirectionalLight(0xffffff, 1.35);
  dirLight.position.set(16, 26, 18);
  dirLight.castShadow = true;
  dirLight.shadow.mapSize.set(1024, 1024);
  dirLight.shadow.camera.near = 2;
  dirLight.shadow.camera.far = 90;
  const s = 28;
  dirLight.shadow.camera.left = -s;
  dirLight.shadow.camera.right = s;
  dirLight.shadow.camera.top = s;
  dirLight.shadow.camera.bottom = -s;
  scene.add(dirLight);

  const rimLight = new THREE.PointLight(0x22d3ee, 2.5, 45);
  rimLight.position.set(-10, 6, -12);
  scene.add(rimLight);

  // Persistent Starfield Background
  const starGeo = new THREE.BufferGeometry();
  const starCount = 1100;
  const starPos = new Float32Array(starCount * 3);
  for (let i = 0; i < starCount; i++) {
    starPos[i * 3] = (Math.random() - 0.5) * 260;
    starPos[i * 3 + 1] = Math.random() * 140 - 20;
    starPos[i * 3 + 2] = (Math.random() - 0.5) * 260;
  }
  starGeo.setAttribute('position', new THREE.BufferAttribute(starPos, 3));
  const starMat = new THREE.PointsMaterial({ color: 0xcbd5e1, size: 0.42, transparent: true, opacity: 0.78 });
  const stars = new THREE.Points(starGeo, starMat);
  scene.add(stars);

  // Reusable Explosion / Sparkle Particle Pool
  const particles = [];
  const pGeo = new THREE.OctahedronGeometry(0.16, 0);
  function spawnBurst(pos, colorHex, count = 34, speed = 11) {
    const actualCount = reducedMotion ? Math.min(8, count) : count;
    for (let i = 0; i < actualCount; i++) {
      const mat = new THREE.MeshBasicMaterial({ color: colorHex, transparent: true, opacity: 1 });
      const m = new THREE.Mesh(pGeo, mat);
      m.position.copy(pos);
      const theta = Math.random() * Math.PI * 2;
      const phi = (Math.random() - 0.3) * Math.PI;
      const spd = (0.35 + Math.random() * 0.85) * speed;
      scene.add(m);
      particles.push({
        mesh: m,
        vel: new THREE.Vector3(Math.cos(theta) * Math.cos(phi) * spd, Math.sin(phi) * spd + 1.5, Math.sin(theta) * Math.cos(phi) * spd),
        life: 0,
        maxLife: 0.65 + Math.random() * 0.45
      });
    }
  }

  // Shockwave Ring FX
  const shockwaves = [];
  const swGeo = new THREE.RingGeometry(0.6, 0.85, 36);
  function spawnShockwave(pos, colorHex, maxScale = 7) {
    const mat = new THREE.MeshBasicMaterial({ color: colorHex, side: THREE.DoubleSide, transparent: true, opacity: 0.9 });
    const mesh = new THREE.Mesh(swGeo, mat);
    mesh.position.copy(pos);
    mesh.lookAt(camera.position);
    scene.add(mesh);
    shockwaves.push({ mesh, life: 0, maxLife: 0.55, maxScale });
  }

  function updateFX(dt) {
    stars.rotation.y += dt * (reducedMotion ? 0.002 : 0.014);
    for (let i = particles.length - 1; i >= 0; i--) {
      const p = particles[i];
      p.life += dt;
      if (p.life >= p.maxLife) {
        scene.remove(p.mesh);
        p.mesh.material.dispose();
        particles.splice(i, 1);
        continue;
      }
      p.mesh.position.addScaledVector(p.vel, dt);
      p.vel.y -= 9.5 * dt;
      p.mesh.rotation.x += dt * 7;
      p.mesh.rotation.y += dt * 5;
      const s = 1 - p.life / p.maxLife;
      p.mesh.scale.setScalar(s);
      p.mesh.material.opacity = s;
    }

    for (let i = shockwaves.length - 1; i >= 0; i--) {
      const sw = shockwaves[i];
      sw.life += dt;
      if (sw.life >= sw.maxLife) {
        scene.remove(sw.mesh);
        sw.mesh.material.dispose();
        shockwaves.splice(i, 1);
        continue;
      }
      const t = sw.life / sw.maxLife;
      sw.mesh.scale.setScalar(1 + t * sw.maxScale);
      sw.mesh.material.opacity = (1 - t) * 0.85;
    }
  }

  // Procedural Multi-Part Hero 3D Craft Builder (4 Distinct Craft Geometries!)
  function buildHeroCraft(skinId, accentHex) {
    const group = new THREE.Group();
    const hullMat = new THREE.MeshStandardMaterial({
      color: 0xe2e8f0,
      metalness: 0.78,
      roughness: 0.22
    });
    const darkMat = new THREE.MeshStandardMaterial({
      color: 0x0f172a,
      metalness: 0.6,
      roughness: 0.4
    });
    const glowMat = new THREE.MeshStandardMaterial({
      color: accentHex,
      emissive: accentHex,
      emissiveIntensity: 1.6,
      roughness: 0.15
    });
    const glassMat = new THREE.MeshPhysicalMaterial({
      color: 0x38bdf8,
      metalness: 0.1,
      roughness: 0.08,
      transmission: 0.55,
      transparent: true,
      opacity: 0.88
    });

    if (skinId === 'chrono') {
      // Chrono-Orb: Sphere Core + 2 Gyro Rings + Twin Pods
      const core = new THREE.Mesh(new THREE.IcosahedronGeometry(0.65, 2), hullMat);
      core.castShadow = true;
      group.add(core);
      const r1 = new THREE.Mesh(new THREE.TorusGeometry(0.96, 0.08, 12, 36), glowMat);
      const r2 = new THREE.Mesh(new THREE.TorusGeometry(1.16, 0.06, 12, 36), darkMat);
      r2.rotation.x = Math.PI / 3;
      group.add(r1, r2);
      group.userData.spinners = [r1, r2];
    } else if (skinId === 'phantom') {
      // Forward-Swept Stealth Jet
      const body = new THREE.Mesh(new THREE.ConeGeometry(0.45, 2.2, 6), hullMat);
      body.rotation.x = Math.PI / 2;
      body.castShadow = true;
      group.add(body);
      const wingGeo = new THREE.BoxGeometry(2.8, 0.08, 0.65);
      const wings = new THREE.Mesh(wingGeo, darkMat);
      wings.position.z = 0.25;
      group.add(wings);
      const canopy = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12), glassMat);
      canopy.scale.set(0.85, 0.65, 1.8);
      canopy.position.set(0, 0.26, -0.15);
      group.add(canopy);
      const strip = new THREE.Mesh(new THREE.BoxGeometry(2.6, 0.06, 0.1), glowMat);
      strip.position.set(0, 0.05, 0.25);
      group.add(strip);
    } else if (skinId === 'titan') {
      // Solar Phoenix Quad-Wing Reactor Ship
      const fuselage = new THREE.Mesh(new THREE.CylinderGeometry(0.36, 0.52, 2.1, 8), hullMat);
      fuselage.rotation.x = Math.PI / 2;
      group.add(fuselage);
      [Math.PI * 0.22, -Math.PI * 0.22].forEach(ang => {
        const w = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.07, 0.48), darkMat);
        w.rotation.z = ang;
        w.position.z = 0.25;
        group.add(w);
        const trim = new THREE.Mesh(new THREE.BoxGeometry(2.82, 0.04, 0.1), glowMat);
        trim.rotation.z = ang;
        trim.position.z = 0.45;
        group.add(trim);
      });
      const canopy = new THREE.Mesh(new THREE.SphereGeometry(0.34, 16, 12), glassMat);
      canopy.position.set(0, 0.34, -0.35);
      group.add(canopy);
    } else {
      // Valkyrie Dart (Default)
      const nose = new THREE.Mesh(new THREE.ConeGeometry(0.42, 1.9, 8), hullMat);
      nose.rotation.x = Math.PI / 2;
      nose.castShadow = true;
      group.add(nose);
      const wingL = new THREE.Mesh(new THREE.BoxGeometry(1.15, 0.08, 0.72), hullMat);
      wingL.position.set(-0.78, 0, 0.35);
      wingL.rotation.y = 0.35;
      const wingR = wingL.clone();
      wingR.position.x = 0.78;
      wingR.rotation.y = -0.35;
      group.add(wingL, wingR);
      const fin = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.58, 0.55), glowMat);
      fin.position.set(0, 0.32, 0.65);
      group.add(fin);
      const canopy = new THREE.Mesh(new THREE.SphereGeometry(0.28, 16, 12), glassMat);
      canopy.scale.set(0.85, 0.7, 1.75);
      canopy.position.set(0, 0.26, -0.18);
      group.add(canopy);
    }

    // Rear Engine Core Glow + Local Point Light
    const engineCone = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.32, 0.45, 16), glowMat);
    engineCone.rotation.x = Math.PI / 2;
    engineCone.position.set(0, 0, 1.05);
    group.add(engineCone);

    const craftLight = new THREE.PointLight(accentHex, 2.2, 12);
    craftLight.position.set(0, 0.2, 1.3);
    group.add(craftLight);

    group.userData.glowMat = glowMat;
    group.userData.craftLight = craftLight;
    group.userData.engineCone = engineCone;
    return group;
  }

  function applyTheme(themeObj) {
    scene.background.setHex(themeObj.sky);
    scene.fog.color.setHex(themeObj.fog);
    rimLight.color.setHex(themeObj.key);
  }

  function onResize() {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  }
  window.addEventListener('resize', onResize);

  let cameraShake = 0;

  return {
    scene,
    camera,
    renderer,
    reducedMotion,
    hemiLight,
    dirLight,
    rimLight,
    buildHeroCraft,
    applyTheme,
    spawnBurst,
    spawnShockwave,
    addShake: amount => { if (!reducedMotion) cameraShake = Math.max(cameraShake, amount); },
    consumeShake: dt => {
      if (cameraShake <= 0) return { x: 0, y: 0 };
      const amp = cameraShake;
      cameraShake = Math.max(0, cameraShake - dt * 2.6);
      return { x: (Math.random() - 0.5) * amp, y: (Math.random() - 0.5) * amp };
    },
    updateFX,
    render: () => renderer.render(scene, camera)
  };
})();
