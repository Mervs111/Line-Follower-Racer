// Tampilan 3D di panduan.html: robot + lampu dari model.json (dibuat gen_model_3d.py). Satuan mm, z ke atas.
const $ = s => document.querySelector(s), q = new URLSearchParams(location.search);
try {
  const THREE = await import('three');
  const { OrbitControls } = await import('three/addons/controls/OrbitControls.js');
  const { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js');
  const r = await fetch('model.json'); if (!r.ok) throw new Error('model.json ' + r.status);
  const data = await r.json(), stage = $('#stage');
  const R = new THREE.WebGLRenderer({ antialias: true });
  R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.toneMapping = THREE.ACESFilmicToneMapping;
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; stage.prepend(R.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color('#23272d');
  scene.environment = new THREE.PMREMGenerator(R).fromScene(new RoomEnvironment(), .04).texture;
  const cam = new THREE.PerspectiveCamera(30, 1, 1, 4000); cam.up.set(0, 0, 1);
  const C = new OrbitControls(cam, R.domElement); C.enableDamping = true; C.minDistance = 45; C.maxDistance = 900;

  // lantai putih dengan garis hitam 20 mm, ruangan sengaja redup supaya cahaya lampu kelihatan
  const lantai = new THREE.Mesh(new THREE.PlaneGeometry(3000, 3000), new THREE.MeshStandardMaterial({ color: '#8b8e93', roughness: .95, envMapIntensity: .3 }));
  lantai.receiveShadow = true; scene.add(lantai);
  const garis = new THREE.Mesh(new THREE.PlaneGeometry(20, 1600), new THREE.MeshStandardMaterial({ color: '#0d0e10', roughness: .85, envMapIntensity: .3 }));
  garis.position.set(0, 100, .04); garis.receiveShadow = true; scene.add(garis);
  const key = new THREE.DirectionalLight('#fff', 1.1); key.position.set(150, 120, 420); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -170, right: 170, top: 170, bottom: -170, near: 50, far: 1000 }); key.shadow.bias = -.0005;
  key.target.position.set(0, 40, 0); scene.add(key, key.target);
  const bwh = new THREE.DirectionalLight('#fff', 1.6); bwh.position.set(-60, 120, -300); bwh.target.position.set(0, 60, 0); scene.add(bwh, bwh.target);   // hanya untuk tampak bawah

  // genangan cahaya di lantai: jumlah 12 sorotan, garis hitam memantulkan sedikit
  const X0 = -70, Y0 = 90, LB = 140, TG = 70, P = 10, cv = document.createElement('canvas'); cv.width = LB * P; cv.height = TG * P;
  const g = cv.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, cv.width, cv.height); g.globalCompositeOperation = 'lighter';
  for (const [x, y, nx, ny] of data.cahaya) {
    g.save(); g.translate((x - X0) * P, (Y0 + TG - y) * P); g.rotate(Math.atan2(-ny, nx)); g.scale(1.75, 1);
    const w = g.createRadialGradient(0, 0, 0, 0, 0, 5.2 * P); w.addColorStop(0, 'rgba(255,232,176,.62)'); w.addColorStop(.45, 'rgba(255,226,160,.34)'); w.addColorStop(1, 'rgba(255,220,140,0)');
    g.fillStyle = w; g.fillRect(-60, -60, 120, 120); g.restore();
  }
  g.globalCompositeOperation = 'multiply'; g.fillStyle = '#1c1c1c'; g.fillRect((-10 - X0) * P, 0, 20 * P, cv.height);
  const peta = new THREE.CanvasTexture(cv); peta.colorSpace = THREE.SRGBColorSpace;
  const genang = new THREE.Mesh(new THREE.PlaneGeometry(LB, TG), new THREE.MeshBasicMaterial({ map: peta, blending: THREE.AdditiveBlending, transparent: true, depthWrite: false }));
  genang.position.set(X0 + LB / 2, Y0 + TG / 2, .08); scene.add(genang);

  const mats = {};
  for (const [k, [c, kasar, logam]] of Object.entries(data.mats)) mats[k] = new THREE.MeshStandardMaterial({ color: c, roughness: kasar, metalness: logam, side: THREE.DoubleSide, envMapIntensity: .62 });
  mats.cahaya = new THREE.MeshBasicMaterial({ color: '#ffe08a', transparent: true, opacity: .17, depthWrite: false, side: THREE.DoubleSide });
  for (const k of ['dudukan', 'pcb_putih', 'resistor_smd']) mats[k].transparent = true;
  mats.led.emissive = new THREE.Color('#ffe9b0');
  const dec = (s, T) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return new T(u.buffer); };
  const grup = { robot: new THREE.Group(), lampu: new THREE.Group(), cahaya: new THREE.Group() }; scene.add(...Object.values(grup));
  for (const o of data.meshes) {
    let b = new THREE.BufferGeometry();
    b.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(dec(o.p, Int16Array), v => v * data.skala), 3));
    b.setIndex(new THREE.BufferAttribute(dec(o.i, o.w === 2 ? Uint16Array : Uint32Array), 1));
    if (!o.s) b = b.toNonIndexed();
    b.computeVertexNormals();
    const m = new THREE.Mesh(b, mats[o.m]); m.castShadow = !['cahaya', 'silk', 'gold'].includes(o.m); m.receiveShadow = o.g !== 'cahaya'; grup[o.g].add(m);
  }

  // keadaan: nyala, angkat, sudut pandang
  let tembus = false, nyala = q.get('nyala') !== '0', angkat = q.get('angkat') === '1', t = angkat ? 1 : 0, gerak = null;
  const diam = matchMedia('(prefers-reduced-motion: reduce)').matches || q.has('diam');
  const tekan = (b, v) => b.setAttribute('aria-pressed', String(v));
  const PANDANG = { dekat: [[-84, 246, 88], [2, 112, 4]], cahaya: [[-128, 168, 30], [-14, 121, 6]], atas: [[0, 117.9, 250], [0, 118, 0]], bawah: [[-30, 150, -205], [0, 108, 5]], utuh: [[-215, 330, 190], [0, 34, 14]] };
  function pandang(v, langsung) {
    const [p, s] = PANDANG[v].map(a => new THREE.Vector3(...a)), z = Math.max(1, 1.5 / cam.aspect);
    p.sub(s).multiplyScalar(z).add(s);
    if (langsung || diam) { cam.position.copy(p); C.target.copy(s); C.update(); } else gerak = { p, s };
    document.querySelectorAll('[data-v]').forEach(b => tekan(b, b.dataset.v === v));
    tembus = v === 'cahaya'; for (const [k, a] of [['dudukan', .22], ['pcb_putih', .45], ['resistor_smd', .5]]) { mats[k].opacity = tembus ? a : 1; mats[k].depthWrite = !tembus; }
    if (tembus && !nyala) { nyala = true; terap(); } if (tembus && angkat) { angkat = false; terap(); }
  }
  C.addEventListener('start', () => { gerak = null; });
  document.querySelectorAll('[data-v]').forEach(b => b.addEventListener('click', () => pandang(b.dataset.v)));
  const bN = $('#nyala'), bA = $('#angkat');
  function terap() { tekan(bN, nyala); tekan(bA, angkat); bN.textContent = nyala ? 'Lampu nyala' : 'Lampu mati'; mats.led.emissiveIntensity = nyala ? 1.5 : 0; }
  bN.addEventListener('click', () => { nyala = !nyala; terap(); }); bA.addEventListener('click', () => { angkat = !angkat; terap(); }); terap();

  // label yang menempel di bagiannya
  const L = [['sorot', 'cahaya jatuh di bawah sensor', 0, 'bw'], ['led', '12 LED putih 3 mm', 1, 'bw'], ['res', 'resistor 220 Ω', 1], ['kabel', 'kabel ke J1', 1], ['dudukan', 'dudukan cetak 3D', 1, 'bw'], ['pcb', 'PCB sensor', 0]].map(([k, s, ikut, kl]) => {
    const e = document.createElement('div'); e.className = 'lbl ' + (kl || ''); e.append(Object.assign(document.createElement('span'), { textContent: s })); $('#labels').append(e); return { e, k, ikut, p: new THREE.Vector3(...data.titik[k]) };
  });
  const v = new THREE.Vector3();
  function ukur() { const w = stage.clientWidth, h = stage.clientHeight; R.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); }
  new ResizeObserver(ukur).observe(stage); ukur(); pandang(PANDANG[q.get('v')] ? q.get('v') : 'dekat', true);
  $('#muat').remove();
  R.setAnimationLoop(() => {
    const tuju = angkat ? 1 : 0; t = diam || Math.abs(tuju - t) < .003 ? tuju : t + (tuju - t) * .13;
    grup.lampu.position.set(0, 14 * t, 24 * t); const atas = cam.position.z > 0; lantai.visible = garis.visible = atas; bwh.visible = !atas; grup.cahaya.visible = genang.visible = nyala && atas && t < .03;
    if (gerak) { cam.position.lerp(gerak.p, .12); C.target.lerp(gerak.s, .12); if (cam.position.distanceTo(gerak.p) < .5) gerak = null; }
    C.update(); const w = stage.clientWidth, h = stage.clientHeight;
    const isi = [];                                        // label yang akan menimpa label lain disembunyikan
    for (const l of L) {
      v.copy(l.p); if (l.ikut) v.add(grup.lampu.position); v.project(cam);
      if (l.k === 'pcb') l.e.classList.toggle('bw', angkat);
      const x = (v.x + 1) / 2 * w, y = (1 - v.y) / 2 * h, lb = (l.lb ||= l.e.firstChild.offsetWidth) / 2 + 3, yt = y + (l.e.classList.contains('bw') ? 40 : -40);
      const ada = (tembus ? ['led', 'pcb', 'sorot'].includes(l.k) : l.k !== 'sorot') && !isi.some(k => Math.abs(k.x - x) < k.lb + lb && Math.abs(k.yt - yt) < 42);
      if (ada) isi.push({ x, yt, lb });
      l.e.style.opacity = ada ? 1 : 0; l.e.style.transform = `translate(${x}px,${y}px)`;
    }
    R.render(scene, cam);
  });
  window.siap = true;
} catch (e) { $('#muat').textContent = 'Model 3D tidak bisa dibuka di perangkat ini. Gambar di bawah tetap lengkap.'; console.error(e); }
