import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { XRHandMeshModel } from 'three/addons/webxr/XRHandMeshModel.js';
import * as A from './astro.js';
import { createSky } from './sky.js';
import { createLand } from './land.js';
import { createOcean } from './ocean.js';
import { createLife } from './life.js';
import { createAudio } from './audio.js';
import { createWish, Panel } from './wish.js';

const $ = (i) => document.getElementById(i), BASE = new URL('../assets/', import.meta.url).href, Q = new URLSearchParams(location.search), TEST = Q.has('test');
const NY = A.newYearMs(), RISE = A.sunriseMs(NY.ms), Z = A.zodiac(NY.year), MIN = 6e4;
const hhmm = (ms, s) => { const d = new Date(ms + 9 * 36e5).toISOString(); return s ? d.slice(11, 19) : d.slice(11, 16); };
const store = { get: () => { try { return JSON.parse(localStorage.getItem('haemaji') || '[]'); } catch { return []; } }, add: (w) => { try { localStorage.setItem('haemaji', JSON.stringify([...store.get(), { w, y: NY.year }].slice(-30))); } catch { /* 저장 불가 */ } } };

const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: TEST });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5)); renderer.domElement.className = 'gl'; document.body.prepend(renderer.domElement);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
renderer.xr.enabled = true; renderer.xr.setReferenceSpaceType('local-floor'); renderer.xr.setFoveation(1);
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(62, 1, 0.06, 60000), rig = new THREE.Group(); rig.add(cam); scene.add(rig); cam.position.set(0, 1.6, 0); cam.rotation.order = 'YXZ';
const probe = new THREE.LightProbe(); probe.intensity = 2.6; scene.add(probe); const sunL = new THREE.DirectionalLight(0xffffff, 1); sunL.castShadow = true; sunL.shadow.mapSize.set(1024, 1024); Object.assign(sunL.shadow.camera, { left: -6.5, right: 6.5, top: 3.5, bottom: -3.5, near: 1, far: 60 }); sunL.shadow.bias = -0.0008; sunL.shadow.normalBias = 0.02; scene.add(sunL, sunL.target);
const audio = createAudio(), V = () => new THREE.Vector3();

// ── 안내 글 ──
const cap = new Panel(2.6, 0.42, 1300, 210); cap.mesh.visible = false; cap.mesh.material.depthTest = false; cap.mesh.renderOrder = 130; scene.add(cap.mesh); let capT = 0, capS = '';
cap.draw = (g) => { let f = 62; g.font = `${f}px "Gowun Batang",serif`; while (g.measureText(capS).width > 1220 && f > 30) g.font = `${--f}px "Gowun Batang",serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.shadowColor = 'rgba(20,8,14,.95)'; g.shadowBlur = 20; g.fillStyle = '#fff1da'; for (let i = 0; i < 3; i++) g.fillText(capS, 650, 105); g.shadowBlur = 0; };
const say = (s, t = 6) => { capS = s; capT = t; cap.redraw(); cap.mesh.visible = true; };
const hb = new Panel(26, 8, 2048, 630); hb.mesh.visible = false; hb.mesh.material.depthTest = false; hb.mesh.renderOrder = 105; scene.add(hb.mesh); let hbT = -1;
hb.draw = (g) => { g.textAlign = 'center'; g.textBaseline = 'middle'; g.shadowColor = 'rgba(120,30,10,.9)'; g.shadowBlur = 34; const gr = g.createLinearGradient(0, 120, 0, 470); gr.addColorStop(0, '#fff6d8'); gr.addColorStop(1, '#ffc56b'); g.fillStyle = gr; g.font = '300px "Nanum Brush Script",cursive'; for (let i = 0; i < 2; i++) g.fillText('새해 복 많이 받으세요', 1024, 270); g.font = '92px "Nanum Brush Script",cursive'; g.fillText(`${NY.year}년 · ${Z.animal}의 해`, 1024, 500); };

// ── 시간 흐름 ──
let ms = RISE - 23 * MIN, speed = 1, live = false, gleam = false, said = 0, running = false;
const rate = () => { if (live) return 1; const m = (ms - RISE) / MIN; const s = m < -5 ? 9 : m < -0.6 ? 6 : m < 0 ? 3 : m < 4 ? 2.6 : m < 34 ? 5 : 1; return s * speed; };
const jump = (t) => { ms = t; gleam = ms > RISE + 5e3; hbT = -1; hb.mesh.visible = false; said = 0; force = 3; };
let force = 3, sky, land, ocean, life, wish, sign;

// ── 손과 컨트롤러 ──
const gl = new GLTFLoader(), handLoader = new GLTFLoader().setPath(`${BASE}hand/`), hands = [0, 1].map((i) => {
  const c = renderer.xr.getController(i), g = renderer.xr.getControllerGrip(i), h = renderer.xr.getHand(i); rig.add(c, g, h);
  const o = { c, g, h, side: i ? 'right' : 'left', src: null, sel: false, sq: false, was: false, tip: V(), palm: V(), prev: V(), vel: V(), seen: 0, isHand: false, poke: false, ray: new THREE.Raycaster(), target: V(), models: {}, held: null };
  const ln = new THREE.Mesh(new THREE.CylinderGeometry(.0012, .0025, 1, 6).rotateX(-Math.PI / 2).translate(0, 0, -.5), new THREE.MeshBasicMaterial({ color: 0xffd9a0, transparent: true, opacity: .75, toneMapped: false })); ln.renderOrder = 125; ln.visible = false; c.add(ln); o.line = ln;
  const dot = new THREE.Mesh(new THREE.SphereGeometry(.007, 10, 8), new THREE.MeshBasicMaterial({ color: 0xfff1d0, toneMapped: false, depthTest: false })); dot.renderOrder = 126; dot.visible = false; scene.add(dot); o.dot = dot;
  c.addEventListener('connected', (e) => { o.src = e.data; o.side = e.data.handedness; o.isHand = !!e.data.hand; attach(o); }); c.addEventListener('disconnected', () => { o.src = null; o.sel = o.sq = false; });
  c.addEventListener('selectstart', () => { o.sel = true; }); c.addEventListener('selectend', () => { o.sel = false; }); c.addEventListener('squeezestart', () => { o.sq = true; }); c.addEventListener('squeezeend', () => { o.sq = false; }); return o;
});
const glove = new THREE.MeshStandardMaterial({ color: 0xa8322c, roughness: 1 });
function attach(o) {
  if (o.side !== 'left' && o.side !== 'right') return; const k = (o.isHand ? 'h' : 'c') + o.side;
  for (const m of Object.values(o.models)) m.visible = false; if (o.models[k]) { o.models[k].visible = true; return; }
  const G = new THREE.Group(); o.models[k] = G;
  if (o.isHand) { o.h.add(G); G.motionController = null; const hm = new XRHandMeshModel(G, o.h, `${BASE}hand/`, o.side, handLoader, (m) => { m.traverse((q) => { if (q.isMesh) { q.material = glove; q.frustumCulled = false; } }); }); G.userData.hm = hm; } else { o.g.add(G); gl.load(`${BASE}ctl-${o.side}.glb`, (r) => G.add(r.scene)); }
}
const buzz = (a, t) => { for (const o of hands) o.src?.gamepad?.hapticActuators?.[0]?.pulse?.(Math.min(1, a), t); };
const tv = V(), tv2 = V(), tq = new THREE.Quaternion(), inv = new THREE.Matrix4(), jw = (h, n, out) => { const j = h.joints?.[n]; if (!j || !j.visible) return false; j.getWorldPosition(out); return true; };
const panels = () => [wish.panel, sign].filter((p) => p.mesh.visible);
const pressPanel = (p, uv, down, pr) => { if (p === wish.panel) return wish.press(uv, down, pr); if (down) { const b = p.at(uv).b; if (b) { audio.pluck(784, 0, .16); b.act(); return true; } } return false; };
function updateHands(dt) {
  let hovW = null, hovS = null;
  for (const o of hands) {
    o.line.visible = o.dot.visible = false; if (!o.src) { o.seen += dt; continue; }
    let ok; if (o.isHand) { ok = jw(o.h, 'index-finger-tip', o.tip) && jw(o.h, 'middle-finger-metacarpal', o.palm); if (ok) { jw(o.h, 'middle-finger-phalanx-proximal', tv); o.palm.lerp(tv, .6); } const hm = o.models['h' + o.side]?.userData.hm; if (hm) hm.updateMesh(); } else { ok = o.g.visible; if (ok) { o.g.getWorldPosition(o.palm); o.g.getWorldQuaternion(tq); o.tip.set(0, -.015, -.085).applyQuaternion(tq).add(o.palm); } }
    if (!ok) { o.seen += dt; continue; } o.seen = 0; if (dt > 0) o.vel.lerp(tv.copy(o.palm).sub(o.prev).divideScalar(dt), .25); o.prev.copy(o.palm);
    // 손끝으로 직접 누르기·쓰기
    let near = false;
    for (const p of panels()) { p.mesh.updateWorldMatrix(true, false); inv.copy(p.mesh.matrixWorld).invert(); tv.copy(o.tip).applyMatrix4(inv); const in2 = Math.abs(tv.x) < p.w / 2 && Math.abs(tv.y) < p.h / 2; if (!in2 || tv.z > .12 || tv.z < -.07) continue; near = true; const uv = { x: tv.x / p.w + .5, y: tv.y / p.h + .5 }; if (p === wish.panel) hovW = uv; else hovS = uv; const touch = tv.z < .012; if (touch) { if (!o.poke) o.src.gamepad?.hapticActuators?.[0]?.pulse?.(.4, 25); pressPanel(p, uv, !o.poke, Math.min(1, .2 + Math.max(0, .012 - tv.z) * 22)); } else if (o.poke) wish.lift(); o.poke = touch; }
    if (!near && o.poke) { o.poke = false; wish.lift(); }
    // 풍등 잡기
    const act = o.sel || o.sq; for (const G of wish.lanterns) { const u = G.userData; if (u.st !== 'wait') continue; if (act && !o.was && !o.held && tv.copy(G.position).setY(G.position.y + .35).distanceTo(o.palm) < .62) { o.held = G; o.off0 = G.position.clone().sub(o.palm); } }
    if (o.held && !act) { const G = o.held; o.held = null; if (!hands.some((q) => q.held === G)) { G.userData.grab = { vel: o.vel.clone(), target: G.position.clone() }; wish.release(G); } }
    // 멀리서는 레이저로
    if (!near && !o.held && o.c.visible) { o.c.getWorldPosition(tv); o.c.getWorldQuaternion(tq); o.ray.set(tv, tv2.set(0, 0, -1).applyQuaternion(tq)); const hit = o.ray.intersectObjects(panels().map((p) => p.mesh), false)[0];
      if (hit) { const p = hit.object.userData.panel; if (p === wish.panel) hovW = hit.uv; else hovS = hit.uv; o.line.visible = o.dot.visible = true; o.line.scale.z = hit.distance; o.dot.position.copy(hit.point); if (o.sel) { pressPanel(p, hit.uv, !o.was, .45); o.drew = true; } }
      else { const L = wish.waiting; if (L && o.sel && !o.was && o.ray.intersectObject(L.userData.b, false).length) wish.release(L); } if (!o.sel && o.drew) { o.drew = false; wish.lift(); } }
    o.was = act;
    // 스틱: 전망대 안에서 걷기, 30도씩 돌기
    const ax = o.src.gamepad?.axes; if (ax && ax.length >= 4) { if (o.side === 'left') { cam.getWorldDirection(tv).setY(0).normalize(); tv2.set(-tv.z, 0, tv.x); if (Math.hypot(ax[2], ax[3]) > .15) { rig.position.addScaledVector(tv, -ax[3] * dt * 1.4).addScaledVector(tv2, ax[2] * dt * 1.4); const r = Math.hypot(rig.position.x, rig.position.z); if (r > 3.2) rig.position.multiplyScalar(3.2 / r); } } else { const a = ax[2]; if (Math.abs(a) > .7 && !o.turn) { o.turn = true; cam.getWorldPosition(tv); const an = -Math.sign(a) * Math.PI / 6; rig.position.sub(tv).applyAxisAngle(tv2.set(0, 1, 0), an).add(tv); rig.position.y = 0; rig.rotation.y += an; } else if (Math.abs(a) < .3) o.turn = false; } }
  }
  // 잡은 풍등 위치: 한 손이면 그 손, 두 손이면 가운데
  for (const G of wish.lanterns) { const hs = hands.filter((o) => o.held === G); if (!hs.length) continue; const T = (G.userData.grab ??= { target: V() }).target; if (hs.length === 2) T.copy(hs[0].palm).add(hs[1].palm).multiplyScalar(.5).add(tv.set(0, -.16, -.06)); else T.copy(hs[0].palm).add(hs[0].off0); }
  wish.hover(hovW); if (sign.setHot(hovS ? sign.at(hovS).b : null)) buzz(.12, 12);
}
// 두 손이 맞닿았는지. 손 추적은 겹치면 한 손을 놓치므로 직전까지 가까웠으면 이어 준다.
let near2 = 0; const mid = V();
function praying(dt) {
  if (keyPray) { cam.getWorldPosition(mid); cam.getWorldDirection(tv); mid.addScaledVector(tv, .55); mid.y -= .16; return true; }
  const [a, b] = hands; if (!a.src && !b.src) return false; const both = a.seen < .1 && b.seen < .1, held = a.held || b.held; if (held || a.sel && b.sel && !a.isHand) { near2 = 0; return false; }
  if (both) { const d = a.palm.distanceTo(b.palm); near2 = d < (a.isHand ? .13 : .16) ? 3.5 : d > .22 ? 0 : near2 - dt; mid.copy(a.palm).add(b.palm).multiplyScalar(.5); } else if (near2 > 0) { near2 -= dt; const o = a.seen < .1 ? a : b; if (o.seen < .1) mid.lerp(o.palm, .1); }
  cam.getWorldPosition(tv); return near2 > 0 && mid.y > tv.y - .75;
}

// ── 화면(마우스·터치) 조작 ──
let keyPray = false, yaw = 0, pitch = 0.05, drag = null, fov = 62; const ray = new THREE.Raycaster(), mp = new THREE.Vector2(), el = renderer.domElement;
const pick = (e) => { mp.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(mp, cam); const hit = ray.intersectObjects(panels().map((p) => p.mesh), false)[0]; return hit && { p: hit.object.userData.panel, uv: hit.uv }; };
el.addEventListener('pointerdown', (e) => { if (!running) return; el.setPointerCapture(e.pointerId); const h = pick(e); if (h) { pressPanel(h.p, h.uv, true, .5); drag = { ui: true }; return; } const L = wish.waiting; if (L && ray.intersectObject(L.userData.b, false).length) { wish.release(L); return; } drag = { x: e.clientX, y: e.clientY }; });
el.addEventListener('pointermove', (e) => { if (!running) return; const h = pick(e); wish.hover(h?.p === wish.panel ? h.uv : null); sign.setHot(h?.p === sign ? sign.at(h.uv).b : null); if (!drag) return; if (drag.ui) { if (h?.p === wish.panel) wish.press(h.uv, false, .5); return; } yaw += (e.clientX - drag.x) * .0026 * fov / 62; pitch = Math.max(-1.2, Math.min(1.4, pitch + (e.clientY - drag.y) * .0026 * fov / 62)); drag.x = e.clientX; drag.y = e.clientY; });
addEventListener('pointerup', () => { drag = null; wish?.lift(); keyPray = false; }); el.addEventListener('wheel', (e) => { fov = Math.max(8, Math.min(80, fov * Math.exp(e.deltaY * .001))); }, { passive: true });
addEventListener('keydown', (e) => { if (running && e.code === 'Space' && e.target === document.body) { keyPray = true; e.preventDefault(); } }); addEventListener('keyup', (e) => { if (e.code === 'Space') keyPray = false; });

// 자판: VR 안에서는 Quest 시스템 자판(음성 입력 포함), 화면에서는 입력창
const kb = $('kb'); let kbCb = null; kb.addEventListener('input', () => kbCb?.(kb.value.slice(0, 40)));
function askKeyboard(v, cb) { const s = renderer.xr.getSession(); if (s) { if (s.isSystemKeyboardSupported) { kbCb = cb; kb.value = v; kb.focus(); } else say('이 브라우저는 VR 자판을 지원하지 않아요. 손끝으로 써 주세요'); return; } const w = prompt('소원을 적어 주세요', v); if (w !== null) cb(w.slice(0, 40)); }

const ACT = { wish: () => wish.open(), soon: () => jump(RISE - 1.2 * MIN), first: () => jump(RISE - 23 * MIN), speed: () => { speed = speed === 1 ? 3 : 1; live = false; lab(); }, sound: () => { audio.toggled = audio.toggle(); lab(); }, home: () => { running = false; $('start').classList.remove('off'); $('hud').classList.remove('on'); past(); } };
const lab = () => { document.querySelector('[data-a=speed]').textContent = speed > 1 ? '보통 빠르기' : '빠르게'; document.querySelector('[data-a=sound]').textContent = audio.toggled ? '소리 켜기' : '소리 끄기'; sign.redraw(); };
document.querySelectorAll('#hud [data-a]').forEach((b) => b.addEventListener('click', () => ACT[b.dataset.a]())); $('pray').addEventListener('pointerdown', () => { keyPray = true; });
const past = () => { const l = store.get(); $('past').textContent = l.length ? '이 기기에 남은 소원: ' + l.slice(-5).map((x) => x.w).join(' · ') : ''; };

function begin() {
  audio.start(); running = true; $('start').classList.add('off'); $('hud').classList.toggle('on', !renderer.xr.isPresenting); $('clock').style.display = 'block'; live = $('live').checked;
  if (live) { const k = (Date.now() + 9 * 36e5) % 864e5; const t = NY.ms + k; jump(t > RISE - 50 * MIN && t < RISE + 90 * MIN ? t : RISE - 10 * MIN); } else jump(RISE - 23 * MIN);
  if ($('wish').value.trim()) wish.setText($('wish').value.trim()); setTimeout(() => say(`${NY.year}년 1월 1일, 오늘 해 뜨는 시각은 ${hhmm(RISE)}입니다`, 8), 1500);
}
async function startVR() {
  try { const s = await navigator.xr.requestSession('immersive-vr', { requiredFeatures: ['local-floor'], optionalFeatures: ['hand-tracking', 'bounded-floor'] }); audio.start(); renderer.xr.setFramebufferScaleFactor(/Quest 2/.test(navigator.userAgent) ? .85 : 1); await renderer.xr.setSession(s); rig.position.set(0, 0, 0); rig.rotation.set(0, 0, 0); cam.fov = 62; begin(); $('hud').classList.remove('on'); try { await s.updateTargetFrameRate?.(72); } catch { /* 고정 주사율 */ } s.addEventListener('end', () => { cam.position.set(0, 1.6, 0); resize(); ACT.home(); }); } catch (e) { $('note').textContent = 'VR을 시작하지 못했어요: ' + e.message; }
}
function resize() { if (renderer.xr.isPresenting) return; renderer.setSize(innerWidth, innerHeight, false); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix(); } addEventListener('resize', resize);

// ── 매 프레임 ──
let lastReal = 0, lite = 0, last = 0, shT = 0, frameN = 0, slow = 0; const clock0 = { t: 0 }, front = V(), yq = new THREE.Quaternion(), SH0 = new THREE.SphericalHarmonics3();
function frontOf(out, dist, dy) { cam.getWorldPosition(tv); cam.getWorldDirection(tv2).setY(0).normalize(); return out.copy(tv).addScaledVector(tv2, dist).setY(tv.y + dy); }
function faceCam(m) { cam.getWorldPosition(tv); m.lookAt(tv.x, m.position.y + (tv.y - m.position.y) * .6, tv.z); }
export function tick(now) {
  const dt = Math.min(.05, (now - last) / 1000 || 0); last = now; clock0.t += dt; const t = clock0.t; frameN++;
  if (running) ms += dt * 1000 * rate();
  sky.setTime(ms, force > 0); if (force > 0) { sky.renderClouds(true); force = 0; } else if (lite < 1 || (frameN & 1)) sky.renderClouds(false, 1);
  const E0 = sky.env.exposure, st = sky.state; probe.sh.copy(sky.env.sh);
  sunL.color.setRGB(st.light.x, st.light.y, st.light.z); sunL.intensity = st.vis * 3.2; tv.copy(st.dir); tv.y = Math.max(tv.y, .035); sunL.position.copy(tv).normalize().multiplyScalar(30); sunL.target.position.set(0, .4, 0); sunL.visible = true;
  // 기기가 버거워하면 스스로 가볍게
  if (renderer.xr.isPresenting && running) { slow += ((now - lastReal) > 17.5 ? 1 : -1) * dt; slow = Math.max(0, slow); if (slow > 4 && lite < 2) { lite++; slow = 0; land.grass.count = Math.floor(land.grass.count * .45); land.reed.count = Math.floor(land.reed.count * .6); } } lastReal = now;
  if (frameN < 3 || (st.vis > 0 && t - shT > .4)) { shT = t; renderer.shadowMap.needsUpdate = true; }
  const f = Math.min(1, Math.pow(E0 / 150, .6)); land.clock.value = t; land.flame.material.uniforms.uI.value = .35 + .65 * f; land.fireLight.intensity = (2.1 + .4 * Math.sin(t * 13) + .3 * Math.sin(t * 7.3)) * f * 1.5; land.beam.rotation.y = t * .5; land.beamM.uniforms.uI.value = Math.max(0, Math.min(1, (E0 - 16) / 90)); land.lamp.material.color.setScalar(.35 + 3 * land.beamM.uniforms.uI.value);
  ocean.U.uClock.value = t; sky.stars.material.uniforms.uClock.value = t; sky.stars.material.uniforms.uPx.value = renderer.xr.isPresenting ? 1.25 : renderer.getPixelRatio();
  if (!renderer.xr.isPresenting) { cam.rotation.set(pitch, yaw, 0); if (Math.abs(cam.fov - fov) > .01) { cam.fov = fov; cam.updateProjectionMatrix(); } }
  cam.updateMatrixWorld(); updateHands(dt); wish.update(t, dt, running && praying(dt), mid, E0); life.update(t, dt, cam, E0); audio.update(t, cam, 0, running ? THREE.MathUtils.smoothstep(st.app, -1.2, .6) * (1 - .6 * THREE.MathUtils.smoothstep(st.app, 5, 9)) : 0);
  // 해돋이 순간
  if (running && !gleam && st.app > -.19) { gleam = true; hbT = 0; say('해가 떠오릅니다!', 5); audio.bell(.6); buzz(.5, 300); [196, 293.7, 392, 440, 587.3, 784].forEach((q, i) => audio.pluck(q, i * .28, .26)); }
  const m = (ms - RISE) / MIN; if (running && !live) { if (said < 1 && m > -17 && m < -10) { said = 1; say('동쪽 하늘이 밝아 옵니다. 남동쪽 높이 빛나는 별은 샛별(금성)이에요', 8); } if (said < 2 && m > -3 && m < -1) { said = 2; say('곧 해가 뜹니다. 수평선을 바라봐 주세요', 6); } if (said < 3 && m > 3.2) { said = 3; say(renderer.xr.isPresenting ? '두 손을 가슴 앞에 모으면 소원을 빌 수 있어요' : '스페이스 키를 길게 누르면 소원을 빌 수 있어요', 9); } if (said < 4 && m > 6.5) { said = 4; say('오른쪽 안내판에서 풍등에 소원을 적어 띄워 보세요', 8); } }
  if (hbT >= 0) { hbT += dt; const a = THREE.MathUtils.smoothstep(hbT, 9, 13) * (1 - THREE.MathUtils.smoothstep(hbT, 24, 29)); hb.mesh.visible = a > 0; hb.mesh.material.opacity = a; hb.mesh.position.set(0, 14.5, -46); if (hbT > 29) hbT = -1; }
  if (capT > 0) { capT -= dt; frontOf(front, 2.7, wish.panel.mesh.visible || wish.waiting ? 1.02 : .52); if (capT > 0 && !cap.init) { cap.mesh.position.copy(front); cap.init = true; } cap.mesh.position.lerp(front, Math.min(1, dt * 2.2)); faceCam(cap.mesh); cap.mesh.material.opacity = Math.min(1, capT * 1.4); if (capT <= 0) { cap.mesh.visible = false; cap.init = false; } }
  if ((frameN & 31) === 0) { $('clock').textContent = `${hhmm(ms, true)}  간절곶`; if (sign.min !== hhmm(ms)) { sign.min = hhmm(ms); sign.redraw(); } }
  renderer.render(scene, cam);
}
async function boot() {
  resize(); const btn = $('vr'); const step = async (s) => { btn.textContent = s; await new Promise((r) => setTimeout(r)); }; past(); $('intro').textContent = `${NY.year}년 ${Z.name}, ${Z.animal}의 해가 밝습니다. 간절곶을 닮은 동해 전망대에서 ${hhmm(RISE)}에 뜨는 새해 첫 해를 기다리고, 소원을 적은 풍등을 하늘로 띄워 보세요.`;
  const stars = await (await fetch(`${BASE}stars.bin`)).arrayBuffer(); await Promise.all([document.fonts.load('40px "Gowun Batang"', '해'), document.fonts.load('40px "Nanum Brush Script"', '해')]).catch(() => 0);
  await step('하늘을 그리는 중…'); sky = createSky(renderer, scene, stars, TEST ? [1536, 320] : [3072, 640]);
  await step('바닷가를 만드는 중…'); land = await createLand(scene, renderer, sky, BASE);
  await step('파도를 만드는 중…'); ocean = await createOcean(scene, sky, () => new Promise((r) => setTimeout(r))); life = createLife(scene, sky, ocean, audio);
  wish = createWish(scene, sky, audio, { say, buzz, askKeyboard, vr: () => renderer.xr.isPresenting, front: frontOf, face: faceCam, saved: (w) => store.add(w), prayed: () => 0 });
  sign = new Panel(.62, .5, 744, 600); sign.mesh.position.set(1.28, 1.0, -1.02); sign.mesh.rotation.set(-.42, -.82, 0, 'YXZ'); scene.add(sign.mesh); sign.draw = (g) => { g.fillStyle = 'rgba(52,33,26,.94)'; g.beginPath(); g.roundRect(0, 0, 744, 600, 30); g.fill(); g.strokeStyle = '#c79a5b'; g.lineWidth = 5; g.beginPath(); g.roundRect(14, 14, 716, 572, 22); g.stroke(); g.fillStyle = '#ffe9c4'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = '74px "Nanum Brush Script",cursive'; g.fillText('새해 해맞이', 44, 76); g.textAlign = 'right'; g.font = '46px "Gowun Batang",serif'; g.fillText(hhmm(ms), 700, 76); sign.drawButtons(); };
  sign.btn(40, 136, 664, 132, '풍등에 소원 쓰기', ACT.wish, { fill: '#b8391f', size: 50 }); sign.btn(40, 288, 324, 124, '해 뜨기 직전', ACT.soon); sign.btn(380, 288, 324, 124, '처음부터', ACT.first); sign.btn(40, 432, 324, 124, () => (speed > 1 ? '보통 빠르기' : '빠르게'), ACT.speed); sign.btn(380, 432, 324, 124, () => (audio.toggled ? '소리 켜기' : '소리 끄기'), ACT.sound); sign.redraw();
  hb.redraw(); ms = RISE + 2.4 * MIN; if (!TEST || Q.has('loop')) renderer.setAnimationLoop(tick);
  $('flat').disabled = false; $('flat').onclick = begin; let ok = false; try { ok = await navigator.xr?.isSessionSupported('immersive-vr'); } catch { /* 없음 */ } btn.textContent = ok ? 'VR로 해맞이 보기' : 'VR 기기가 없어요'; btn.disabled = !ok; btn.onclick = startVR; if (!ok) $('flat').className = 'go'; if (!ok && !TEST) $('note').textContent = 'Meta Quest의 브라우저에서 열면 VR로 볼 수 있어요.';
  window.app = { THREE, renderer, scene, cam, rig, sky, land, ocean, life, wish, sign, hands, tick, jump, ACT, say, begin, NY, RISE, set: (o) => { if (o.yaw !== undefined) yaw = o.yaw; if (o.pitch !== undefined) pitch = o.pitch; if (o.fov) fov = o.fov; if (o.ms) { ms = o.ms; force = 3; } if (o.run !== undefined) running = o.run; if (o.pray !== undefined) keyPray = o.pray; } }; document.documentElement.dataset.ready = '1';
}
boot().catch((e) => { console.error(e); $('vr').textContent = '불러오지 못했어요'; $('note').textContent = e.message; });
