// 간절곶을 본뜬 바닷가: 절벽 끝 나무 전망대, 갯바위, 마른 풀, 해송, 하얀 등대, 화롯불
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export const SEA = -7.2, HM = 420;
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), f = x - i, g = y - j, u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g); return (hash(i, j) * (1 - u) + hash(i + 1, j) * u) * (1 - v) + (hash(i, j + 1) * (1 - u) + hash(i + 1, j + 1) * u) * v; };
export const fbm = (x, y, o = 4) => { let s = 0, a = 0.5; for (let i = 0; i < o; i++) { s += a * (vn(x, y) - 0.5); x = x * 2.03 + 11.3; y = y * 2.03 + 5.1; a *= 0.5; } return s; };
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export function H(x, z) {
  // 해안선: 가운데는 튀어나온 곶, 양옆은 물러난 만
  const ax = Math.abs(x), ce = ss(4, 22, ax), coast = -5.6 + 0.0016 * x * x + 6 * ss(26, 70, ax) - 34 * Math.exp(-((x + 96) ** 2) / 800) - 22 * Math.exp(-((x - 74) ** 2) / 360) + (fbm(x * 0.05, 3.7) * 16 + fbm(x * 0.25, 9) * 3.5) * (0.12 + 0.88 * ce);
  const s = z - coast; // + 육지, - 바다
  let h = -0.45 + 1.4 * ss(18, 90, z) + 5 * ss(60, 190, z) + fbm(x * 0.03, z * 0.03) * 2.2 * ss(10, 40, Math.hypot(x, z));
  const drop = ss(1.5, -9, s) * 0.62 + ss(-6, -24, s) * 0.38;
  h = h * (1 - drop) + (SEA - 1.1) * drop; h -= ss(-18, -90, s) * 9;
  const rk = ss(3, -5, s) * ss(-60, -20, s); h += (fbm(x * 0.16, z * 0.16, 5) * 5.2 + Math.max(0, fbm(x * 0.42 + 7, z * 0.42, 3)) * 2.6) * rk;
  const flat = ss(9.5, 6, Math.hypot(x, (z + 0.5) * 1.1)); return h * (1 - flat) + Math.min(h, -0.5) * flat;
}
let hmap;
// 바위섬 둘레의 얕은 여울(바다 셰이더가 거품을 만들도록 높이 지도에만 넣는다)
const ISLE = [[-62, -150, 23, 11], [-46, -138, 9, 7], [-79, -161, 12, 9], [58, -46, 13, 9], [82, -34, 16, 10], [-96, -44, 19, 11]];
const Hs = (x, z) => { let h = H(x, z); for (const [a, b, r, q] of ISLE) { const d = Math.hypot((x - a) / r, (z - b) / q); h = Math.max(h, SEA + 0.5 - Math.max(0, d - 0.85) * 5 + fbm(x * 0.2, z * 0.2, 3) * 1.4); } return h; };
export function heightTexture() {
  if (hmap) return hmap; const n = 384, d = new Uint16Array(n * n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) d[j * n + i] = THREE.DataUtils.toHalfFloat(Hs(((i + 0.5) / n - 0.5) * HM, ((j + 0.5) / n - 0.5) * HM));
  hmap = new THREE.DataTexture(d, n, n, THREE.RedFormat, THREE.HalfFloatType); hmap.magFilter = hmap.minFilter = THREE.LinearFilter; hmap.needsUpdate = true; return hmap;
}
const col = (g, c) => { const n = g.attributes.position.count, a = new Float32Array(n * 3), k = new THREE.Color(c); for (let i = 0; i < n; i++) a.set([k.r, k.g, k.b], i * 3); g.setAttribute('color', new THREE.BufferAttribute(a, 3)); return g; };
const at = (g, x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => { g.applyMatrix4(new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(s, s, s))); return g; };
const ni = (g) => (g.index ? g.toNonIndexed() : g);
const merge = (l) => mergeGeometries(l.map((g) => { g = ni(g); for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k); return g; }));
const canvasTex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };

export async function createLand(scene, renderer, sky, base) {
  const TL = new THREE.TextureLoader(), GL = new GLTFLoader();
  const tx = (n, srgb, rep = 1) => { const t = TL.load(`${base}${n}.webp`, () => 0); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); t.anisotropy = 6; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
  const clock = { value: 0 }, U = { uClock: clock };
  // ── 지형 ──
  const NX = 184, NZ = 184, P = [], I = [], UVs = [];
  const warp = (t) => { const s = Math.sign(t), a = Math.abs(t); return s * (a * 46 + Math.pow(a, 3.4) * 160); };
  for (let j = 0; j <= NZ; j++) for (let i = 0; i <= NX; i++) { const x = warp(i / NX * 2 - 1), z = warp(j / NZ * 2 - 1) - 8; P.push(x, H(x, z), z); UVs.push(x / 2.6, -z / 2.6); }
  for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { const a = j * (NX + 1) + i, b = a + 1, c = a + NX + 1, d = c + 1; if (Math.max(P[a * 3 + 1], P[d * 3 + 1]) < SEA - 3.5) continue; I.push(a, c, b, b, c, d); }
  const tg = new THREE.BufferGeometry(); tg.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); tg.setAttribute('uv', new THREE.Float32BufferAttribute(UVs, 2)); tg.setIndex(I); tg.computeVertexNormals();
  const tm = new THREE.MeshStandardMaterial({ map: tx('grass_d', true), normalMap: tx('grass_n'), roughness: 0.95 });
  const wetGLSL = `float wet=smoothstep(${(SEA + 1.7).toFixed(2)},${(SEA + 0.5).toFixed(2)},vWp.y);`;
  tm.onBeforeCompile = (s) => {
    s.uniforms.tR = { value: tx('shore_d', true) }; s.uniforms.tRn = { value: tx('shore_n') };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;varying vec3 vWn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWp=position;vWn=normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;varying vec3 vWn;uniform sampler2D tR,tRn;float gRk;')
      .replace('#include <map_fragment>', `vec4 gA=texture2D(map,vMapUv),gB=texture2D(map,vMapUv*.17+.3);vec3 gr=mix(gA.rgb,gB.rgb,.45)*vec3(1.05,.98,.78);
        vec3 rA=texture2D(tR,vMapUv*.55).rgb,rB=texture2D(tR,vMapUv*.13).rgb;vec3 rk=mix(rA,rB,.4)*vec3(.62,.60,.58);
        float ny=normalize(vWn).y;gRk=clamp(smoothstep(.93,.80,ny+(gA.g-.4)*.25)+smoothstep(-1.4,-3.,vWp.y+(rA.g-.4)*2.),0.,1.);${wetGLSL}
        diffuseColor.rgb*=mix(gr,rk*mix(1.,.38,wet),gRk);`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor=mix(roughness,.78,gRk);{${wetGLSL}roughnessFactor=mix(roughnessFactor,.28,wet);}`)
      .replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = mix(texture2D( normalMap, vNormalMapUv ).xyz,texture2D(tRn,vMapUv*.55).xyz,gRk) * 2.0 - 1.0;');
  };
  const ter = new THREE.Mesh(tg, tm); ter.receiveShadow = true; scene.add(ter);

  // ── 갯바위(스캔 모델) ──
  const load = async (n) => { let g; (await GL.loadAsync(`${base}${n}.glb`)).scene.traverse((o) => { if (o.isMesh) { o.updateWorldMatrix(true, false); g = o.geometry.clone().applyMatrix4(o.matrixWorld); } }); return g; };
  const [gA, gB, gC] = await Promise.all(['rockA', 'rockB', 'cliff'].map(load));
  const rockMat = (n) => { const m = new THREE.MeshStandardMaterial({ map: tx(n + '_d', true), normalMap: tx(n + '_n'), roughness: 0.9 }); m.color.setRGB(1.35, 1.38, 1.45); m.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 q9=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nq9=instanceMatrix*q9;\n#endif\nvWp=(modelMatrix*q9).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp;').replace('#include <map_fragment>', `#include <map_fragment>\n${wetGLSL}diffuseColor.rgb=mix(vec3(dot(diffuseColor.rgb,vec3(.33))),diffuseColor.rgb,.45)*mix(1.,.36,wet);`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(roughness,.25,wet);'); }; return m; };
  const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), Sv = new THREE.Vector3();
  const inst = (g, m, list) => { const im = new THREE.InstancedMesh(g, m, list.length); list.forEach(([x, y, z, s, r, tx2 = 0], i) => { M4.compose(V.set(x, y, z), Q.setFromEuler(E.set(tx2, r, tx2 * 0.6)), Array.isArray(s) ? Sv.set(...s) : Sv.setScalar(s)); im.setMatrixAt(i, M4); }); im.frustumCulled = false; scene.add(im); return im; };
  const LA = [], LB = []; let sd = 5; const rnd = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
  for (let t = 0; t < 900 && LA.length + LB.length < 62; t++) { const x = (rnd() - 0.5) * 96, z = -8 - rnd() * 34, h = H(x, z); if (h > (Math.abs(x) < 16 ? -4.6 : -2.6) || h < SEA - 1.3 || Math.hypot(x, z) < 9) continue; const s = 0.7 + rnd() ** 2 * 2.6; (rnd() < 0.5 ? LA : LB).push([x, h - 0.25 * s, z, s, rnd() * 6.3, (rnd() - 0.5) * 0.5]); }
  LA.push([-13, SEA - 0.6, -34, 3.4, 1, 0.1], [9, SEA - 0.5, -31, 2.6, 2.4, 0.2], [24, SEA - 1, -46, 4.2, 0.3, 0]); LB.push([-7, SEA - 0.8, -38, 2.4, 4, 0], [15, SEA - 0.7, -37, 2.2, 5, 0.1]);
  const rA = rockMat('rockA'), rB = rockMat('rockB'), rC = rockMat('cliff'); inst(gA, rA, LA); inst(gB, rB, LB);
  // 앞바다 바위섬(해송이 선 촛대바위)과 먼 곶
  inst(gC, rC, [[-62, SEA - 6.5, -150, [2.1, 2.6, 2.4], 0.3], [-46, SEA - 3.6, -138, [0.8, 1.45, 1.1], 2.2], [-79, SEA - 4, -161, [1.1, 1.3, 1.4], 4.3], [58, SEA - 2, -46, [1.2, 1.1, 1.3], 1.2], [82, SEA - 2, -34, [1.5, 1.5, 1.5], 2.6], [-96, SEA - 2, -44, [1.8, 1.5, 1.8], 0.4]]);

  // ── 전망대 ──
  const deckMat = new THREE.MeshStandardMaterial({ map: tx('deck_d', true), normalMap: tx('deck_n'), roughness: 0.82 }); deckMat.color.setRGB(1.7, 1.72, 1.75); const gray = (s) => { s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb=mix(vec3(dot(diffuseColor.rgb,vec3(.4,.4,.2))),diffuseColor.rgb,.28);'); }; deckMat.onBeforeCompile = gray;
  const dg = mergeGeometries([new THREE.RingGeometry(0.02, 4.6, 56, 6).rotateX(-Math.PI / 2).translate(0, 0.06, 0), new THREE.CylinderGeometry(4.6, 4.6, 0.12, 56, 1, true)]).rotateY(0.037); { const u = dg.attributes.uv, p = dg.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, p.getX(i) / 1.9, p.getZ(i) / 1.9); }
  const deck = new THREE.Mesh(dg, deckMat); deck.position.set(0, -0.06, 0); deck.receiveShadow = true; scene.add(deck);
  const wood = new THREE.MeshStandardMaterial({ map: deckMat.map, normalMap: deckMat.normalMap, vertexColors: true, roughness: 0.85 }); wood.color.setScalar(1.7); wood.onBeforeCompile = gray;
  const W = []; const posts = []; const Rr = 4.35;
  for (let i = 0; i <= 14; i++) { const a = (-105 + i * 15) * Math.PI / 180, x = Math.sin(a) * Rr, z = -Math.cos(a) * Rr; posts.push([x, z]); W.push(col(at(new THREE.CylinderGeometry(0.052, 0.06, 0.98, 10), x, 0.42, z), 0xb29a80), col(at(new THREE.SphereGeometry(0.062, 10, 6), x, 0.92, z), 0xb29a80)); }
  // 난간 줄(새끼줄)
  const rope = []; const ropeCurve = [];
  for (let i = 0; i < 14; i++) for (const y0 of [0.84, 0.46]) { const [x0, z0] = posts[i], [x1, z1] = posts[i + 1], pts = []; for (let k = 0; k <= 8; k++) { const t = k / 8; pts.push(new THREE.Vector3(x0 + (x1 - x0) * t, y0 - 0.075 * 4 * t * (1 - t), z0 + (z1 - z0) * t)); } const c = new THREE.CatmullRomCurve3(pts); if (y0 > 0.6) ropeCurve.push(c); rope.push(col(new THREE.TubeGeometry(c, 14, 0.013, 6), 0xd8c08c)); }
  W.push(...rope);
  // 평상과 작은 상
  for (let i = 0; i < 5; i++) W.push(col(at(new THREE.BoxGeometry(1.5, 0.05, 0.1), 2.35, 0.42, 1.0 + i * 0.115, 0, 0, 0), 0xc9a57c)); for (const x of [1.72, 2.98]) for (const z of [1.05, 1.41]) W.push(col(at(new THREE.BoxGeometry(0.07, 0.4, 0.07), x, 0.2, z), 0x9d7d5c));
  const woodM = new THREE.Mesh(merge(W), wood); woodM.castShadow = woodM.receiveShadow = true; scene.add(woodM);
  // 떡국과 찻잔
  const cer = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.35 });
  const lathe = (p, n = 32) => new THREE.LatheGeometry(p.map(([a, b]) => new THREE.Vector2(a, b)), n);
  const C = [col(at(lathe([[0.045, 0], [0.05, 0.012], [0.088, 0.05], [0.1, 0.085], [0.097, 0.087], [0.084, 0.052], [0, 0.03]]), 2.15, 0.445, 1.2), 0xf4f1ea), col(at(new THREE.CircleGeometry(0.093, 32), 2.15, 0.518, 1.2, -Math.PI / 2), 0xefe2c2), col(at(lathe([[0.028, 0], [0.034, 0.005], [0.038, 0.07], [0.036, 0.071], [0.032, 0.01], [0, 0.008]]), 2.5, 0.445, 1.12), 0x6f8f86), col(at(new THREE.CircleGeometry(0.035, 20), 2.5, 0.505, 1.12, -Math.PI / 2), 0xd99a35)];
  for (let i = 0; i < 13; i++) { const a = i * 2.4, r = 0.075 * Math.sqrt((i + 0.4) / 13); C.push(col(at(new THREE.CylinderGeometry(0.019, 0.019, 0.005, 14).scale(1.3, 1, 0.85), 2.15 + Math.cos(a) * r, 0.521, 1.2 + Math.sin(a) * r, 0.12 * Math.sin(i), a, 0.1), 0xfffdf6)); }
  for (let i = 0; i < 9; i++) C.push(col(at(new THREE.BoxGeometry(0.03, 0.002, 0.004), 2.15 + (hash(i, 1) - 0.5) * 0.06, 0.526, 1.2 + (hash(i, 2) - 0.5) * 0.06, 0, i, 0), i % 3 ? 0xf1c232 : 0x24301f));
  C.push(col(at(new THREE.CylinderGeometry(0.004, 0.003, 0.22, 6), 2.31, 0.45, 1.2, Math.PI / 2, 0, 0), 0xb9b9bd), col(at(new THREE.CylinderGeometry(0.004, 0.003, 0.22, 6), 2.325, 0.45, 1.2, Math.PI / 2, 0, 0), 0xb9b9bd));
  scene.add(new THREE.Mesh(merge(C), cer));
  // 소원지: 난간 줄에 묶여 바람에 나부낌
  const words = ['건강하게', '가족 모두 행복', '합격 기원', '소원 성취', '좋은 인연', '무사고', '취업 성공', '웃는 한 해'];
  const wt = canvasTex(1024, 256, (c, w, h) => { const cs = ['#f6efdc', '#f3d9d0', '#e8ecd6', '#f4e6b8', '#dfe8ee', '#f6efdc', '#f1dcc6', '#eee3f0']; words.forEach((s, i) => { c.fillStyle = cs[i]; c.fillRect(i * 128, 0, 128, h); c.fillStyle = '#2a2320'; c.font = '34px "Nanum Brush Script",serif'; c.textAlign = 'center'; let y = 52; for (const ch of s) { if (ch === ' ') { y += 12; continue; } c.fillText(ch, i * 128 + 64, y); y += 32; } }); });
  const PG = []; ropeCurve.forEach((c, i) => { for (let k = 0; k < 4; k++) { const t = 0.15 + k * 0.22 + hash(i, k) * 0.08, p = c.getPoint(t), g = new THREE.PlaneGeometry(0.075, 0.17, 1, 5); g.translate(0, -0.085, 0); const id = (i * 3 + k * 5) % 8, u = g.attributes.uv; const fl = new Float32Array(u.count); for (let q = 0; q < u.count; q++) { fl[q] = 1 - u.getY(q); u.setX(q, (id + u.getX(q)) / 8); } g.setAttribute('fl', new THREE.BufferAttribute(fl, 1)); const tn = c.getTangent(t); g.applyMatrix4(new THREE.Matrix4().makeRotationY(Math.atan2(-tn.z, tn.x))); g.translate(p.x, p.y, p.z); PG.push(g); } });
  const pm = new THREE.MeshStandardMaterial({ map: wt, side: THREE.DoubleSide, roughness: 0.9 }); const paperG = mergeGeometries(PG);
  pm.onBeforeCompile = (s) => { s.uniforms.uClock = clock; s.vertexShader = 'attribute float fl;uniform float uClock;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat w9=uClock*4.2+position.x*3.1+position.z*2.;transformed+=vec3(sin(w9)*.02,abs(sin(w9*.7))*.03,.07+.045*sin(w9*1.3))*fl*fl;').replace('#include <common>', '#include <common>'); };
  const papers = new THREE.Mesh(paperG, pm); papers.castShadow = true; scene.add(papers);

  // ── 풀과 억새 ──
  const blade = []; for (let i = 0; i < 11; i++) { const a = hash(i, 3) * 6.28, r = hash(i, 4) * 0.13, h = 0.16 + hash(i, 5) * 0.2, w = 0.006 + hash(i, 7) * 0.004, l = 0.05 + hash(i, 6) * 0.1, c = Math.cos(a), s = Math.sin(a), x = c * r, z = s * r, g = new THREE.BufferGeometry(); const px = -s * w, pz = c * w; g.setAttribute('position', new THREE.Float32BufferAttribute([x - px, 0, z - pz, x + px, 0, z + pz, x + c * l * 0.4 + px * 0.7, h * 0.6, z + s * l * 0.4 + pz * 0.7, x - px, 0, z - pz, x + c * l * 0.4 + px * 0.7, h * 0.6, z + s * l * 0.4 + pz * 0.7, x + c * l * 0.4 - px * 0.7, h * 0.6, z + s * l * 0.4 - pz * 0.7, x + c * l * 0.4 - px * 0.7, h * 0.6, z + s * l * 0.4 - pz * 0.7, x + c * l * 0.4 + px * 0.7, h * 0.6, z + s * l * 0.4 + pz * 0.7, x + c * l, h, z + s * l], 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(9).fill([0, 1, 0]).flat(), 3)); blade.push(g); }
  const gm = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide, color: 0xffffff }); const windV = (k) => (s) => { s.uniforms.uClock = clock; s.vertexShader = 'uniform float uClock;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\nvec3 o9=instanceMatrix[3].xyz;float g9=.6+.4*sin(uClock*.7+o9.x*.12+o9.z*.2);float s9=position.y*position.y*${k};transformed.z+=s9*(g9+.35*sin(uClock*3.1+o9.x*1.7+o9.z));transformed.x+=s9*.4*sin(uClock*2.3+o9.x*2.+o9.z*1.3);`); s.fragmentShader = s.fragmentShader; };
  gm.onBeforeCompile = windV('.9');
  const GR = []; for (let t = 0; t < 26000 && GR.length < 3800; t++) { const a = rnd() * 6.283, r = 4.7 + rnd() ** 1.6 * 34, x = Math.cos(a) * r, z = Math.sin(a) * r, h = H(x, z); if (h < -1.6 || fbm(x * 0.35, z * 0.35, 2) < -0.12) continue; GR.push([x, h - 0.02, z, 0.7 + rnd() * 0.9, rnd() * 6.3]); }
  const gi = inst(mergeGeometries(blade), gm, GR), cc = new THREE.Color(); GR.forEach((g, i) => gi.setColorAt(i, cc.setHSL(0.105 + rnd() * 0.035, 0.32 + rnd() * 0.16, 0.24 + rnd() * 0.17)));
  const plT = canvasTex(256, 512, (c, w, h) => { c.lineCap = 'round'; for (let i = 0; i < 330; i++) { const t = Math.random(), y = 20 + t * 250, x0 = 128 + Math.sin(t * 2) * 10, sp = Math.sin(Math.min(1, t * 1.25) * Math.PI * 0.8) * 36 + 5, sx = (Math.random() - 0.5) * 2 * sp; c.strokeStyle = `rgba(${225 + Math.random() * 30},${205 + Math.random() * 30},${175 + Math.random() * 30},${0.35 + Math.random() * 0.5})`; c.lineWidth = 1.2 + Math.random() * 1.2; c.beginPath(); c.moveTo(x0, y + 26); c.quadraticCurveTo(x0 + sx * 0.4, y - 4, x0 + sx, y + 26 + Math.random() * 26); c.stroke(); } c.strokeStyle = '#a58a5c'; c.lineWidth = 5; c.beginPath(); c.moveTo(128, 60); c.lineTo(128, 512); c.stroke(); c.lineWidth = 6; c.strokeStyle = '#94804f'; for (const [a, b] of [[60, 330], [205, 300], [84, 390]]) { c.beginPath(); c.moveTo(128, 512); c.quadraticCurveTo(128, 400, a, b); c.stroke(); } });
  const pg = mergeGeometries([0, 1].map((k) => { const g = new THREE.PlaneGeometry(0.62, 1.35, 1, 4); g.translate(0, 0.66, 0); g.rotateY(k * 1.57); return g; }));
  const plm = new THREE.MeshLambertMaterial({ color: 0xb8a78e, map: plT, side: THREE.DoubleSide, alphaTest: 0.3, alphaToCoverage: true }); plm.onBeforeCompile = (s) => { windV('.16')(s); s.uniforms.uSd = sky.U.uSunD; s.uniforms.uSl = { value: sky.state.light }; s.fragmentShader = 'uniform vec3 uSl;\n' + s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=diffuseColor.rgb*uSl*.035;'); };
  const PL = []; for (let t = 0; t < 5000 && PL.length < 130; t++) { const a = rnd() * 6.283, r = 5.4 + rnd() * 17, x = Math.cos(a) * r, z = Math.sin(a) * r, h = H(x, z); if (h < -1.8 || fbm(x * 0.2 + 5, z * 0.2, 2) < 0.02) continue; if (z < 0 && Math.abs(x) < 7) continue; PL.push([x, h - 0.05, z, 0.8 + rnd() * 0.5, rnd() * 6.3]); }
  const reed = inst(pg, plm, PL);

  // ── 해송 ──
  const nt = canvasTex(256, 256, (c) => { for (let k = 0; k < 3; k++) for (let i = 0; i < 260; i++) { const a = Math.random() * 6.283, r = 55 + Math.random() * 66, x = 128 + (Math.random() - 0.5) * 44, y = 128 + (Math.random() - 0.5) * 34; c.strokeStyle = `hsl(${98 + Math.random() * 28},${24 + Math.random() * 16}%,${12 + k * 6 + Math.random() * 9}%)`; c.lineWidth = 1.6; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r * 0.8 - 12); c.stroke(); } });
  const nm = new THREE.MeshLambertMaterial({ map: nt, side: THREE.DoubleSide, alphaTest: 0.42 }), bm = new THREE.MeshStandardMaterial({ color: 0x4c3b30, roughness: 1, normalMap: rB.normalMap });
  const tree = (seed, ht) => { let q = seed * 7919 + 13; const R = () => { q = (q * 16807) % 2147483647; return q / 2147483647; }; const br = [], nd = []; const lean = (R() - 0.5) * 0.7; const pts = []; for (let i = 0; i <= 6; i++) { const t = i / 6; pts.push(new THREE.Vector3(Math.sin(t * 2.6 + seed) * 0.28 * ht * 0.2 + lean * t * t * ht * 0.45, t * ht, Math.cos(t * 3 + seed) * 0.2 * ht * 0.16 + t * t * ht * 0.12)); }
    const c = new THREE.CatmullRomCurve3(pts); const tb = new THREE.TubeGeometry(c, 14, 0.03 * ht, 7); { const p = tb.attributes.position; for (let i = 0; i < p.count; i++) { const t = Math.min(1, Math.max(0, p.getY(i) / ht)), cp = c.getPoint(t), k = 1 - 0.75 * t; p.setX(i, cp.x + (p.getX(i) - cp.x) * k); p.setZ(i, cp.z + (p.getZ(i) - cp.z) * k); } } br.push(tb);
    for (let i = 0; i < 13; i++) { const t = 0.42 + 0.58 * (i / 12), o = c.getPoint(Math.min(1, t)), a = i * 2.4 + R(), l = ht * (0.42 - 0.3 * (t - 0.42) / 0.58) * (0.7 + R() * 0.5), e = new THREE.Vector3(o.x + Math.cos(a) * l, o.y + l * 0.12, o.z + Math.sin(a) * l), m = o.clone().lerp(e, 0.5); m.y -= l * 0.06; br.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([o, m, e]), 5, 0.009 * ht * (1.2 - t * 0.6), 5)); for (let k = 0; k < 7; k++) { const u = 0.35 + 0.65 * (k / 6), p = o.clone().lerp(e, u); const s = ht * (0.13 + R() * 0.06), g = new THREE.PlaneGeometry(s * 1.7, s * 1.1); g.rotateX(-Math.PI / 2 * (0.5 + R() * 0.42)); g.rotateY(R() * 6.28); g.translate(p.x + (R() - 0.5) * s * 1.3, p.y + s * (0.12 + R() * 0.25), p.z + (R() - 0.5) * s * 1.3); const N = g.attributes.normal; for (let z = 0; z < N.count; z++) N.setXYZ(z, 0, 1, 0); nd.push(g); } }
    return [mergeGeometries(br), mergeGeometries(nd)]; };
  const T1 = tree(1, 5.2), T2 = tree(2, 4.4);
  const TA = [[-11.5, 0, 3.5, 1.1, 0.4], [14, 0, 5, 1.25, 2], [-17, 0, 9, 1.3, 3], [21, 0, 13, 1.4, 1], [-9, 0, 17, 1.2, 5], [32, 0, 9, 1.3, 4]], TB = [[-14, 0, -0.5, 1.15, 1.7], [17.5, 0, 0.5, 1, 4], [9, 0, 19, 1.35, 2.2], [-24, 0, 4, 1.35, 0.2], [-30, 0, 14, 1.5, 3.1]];
  for (const l of [TA, TB]) l.forEach((t) => { t[1] = H(t[0], t[2]) - 0.15; });
  TA.push([-62, SEA + 9.6, -152, 0.95, 0.5], [-68, SEA + 8.4, -150, 0.7, 2]); TB.push([-57, SEA + 8.6, -151, 0.85, 1], [-46, SEA + 5.6, -139, 0.6, 1]);
  [[T1, TA], [T2, TB]].forEach(([t, l]) => { inst(t[0], bm, l); inst(t[1], nm, l); });

  // ── 등대 ──
  const lh = new THREE.Group(); const LX = 26, LZ = 34; lh.position.set(LX, H(LX, LZ) - 0.3, LZ);
  const G = [col(new THREE.CylinderGeometry(1.75, 2.3, 13, 24, 1).translate(0, 6.5, 0), 0xf2f0ea), col(new THREE.CylinderGeometry(2.5, 2.6, 0.7, 24).translate(0, 0.35, 0), 0xc9c5bc), col(new THREE.CylinderGeometry(2.5, 2.1, 0.45, 24).translate(0, 13.2, 0), 0xe9e6de), col(new THREE.CylinderGeometry(1.25, 1.25, 0.7, 20).translate(0, 13.75, 0), 0xf2f0ea), col(new THREE.ConeGeometry(1.85, 1.25, 20).translate(0, 16.6, 0), 0x3d5a55), col(new THREE.SphereGeometry(0.22, 10, 8).translate(0, 17.35, 0), 0x3d5a55), col(at(new THREE.BoxGeometry(1.1, 2.2, 0.2), 0, 1.2, -2.24), 0x3b4d5a)];
  for (let i = 0; i < 20; i++) { const a = i / 20 * 6.283; G.push(col(at(new THREE.CylinderGeometry(0.025, 0.025, 1, 5), Math.cos(a) * 2.38, 13.9, Math.sin(a) * 2.38), 0xe9e6de)); } for (const y of [14.4, 14.05]) G.push(col(at(new THREE.TorusGeometry(2.38, 0.025, 5, 40), 0, y, 0, Math.PI / 2), 0xe9e6de));
  for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283; G.push(col(at(new THREE.CylinderGeometry(0.04, 0.04, 1.9, 5), Math.cos(a) * 1.2, 15.05, Math.sin(a) * 1.2), 0xf2f0ea)); }
  lh.add(new THREE.Mesh(merge(G), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7 }))); scene.add(lh);
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.55, 16, 12).translate(0, 15.1, 0), new THREE.MeshBasicMaterial({ color: 0xffffff })); lh.add(lamp);
  const beamG = new THREE.CylinderGeometry(0.35, 13, 170, 28, 1, true); beamG.rotateX(-Math.PI / 2); beamG.translate(0, 0, 85);
  const beamM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uI: { value: 0 } }, vertexShader: 'varying float vL;varying vec3 vN2,vV;void main(){vL=position.z/170.;vec4 m=modelViewMatrix*vec4(position,1.);vN2=normalMatrix*normal;vV=-m.xyz;gl_Position=projectionMatrix*m;}', fragmentShader: 'varying float vL;varying vec3 vN2,vV;uniform float uI;void main(){float f=pow(abs(dot(normalize(vN2),normalize(vV))),2.);gl_FragColor=vec4(vec3(1.,.95,.82)*uI*f*pow(1.-vL,2.2)*.16*smoothstep(0.,2.,length(vV)*.2),1.);}' });
  const beam = new THREE.Mesh(beamG, beamM); beam.position.y = 15.1; const bp = new THREE.Group(); bp.add(beam); const b2 = beam.clone(); b2.rotation.y = Math.PI; bp.add(b2); lh.add(bp); beam.renderOrder = b2.renderOrder = 70; bp.position.y = 0;

  // ── 화롯불 ──
  const fire = new THREE.Group(); fire.position.set(-2.5, 0, -1.6); scene.add(fire);
  const FM = [col(lathe([[0.16, 0], [0.18, 0.02], [0.12, 0.1], [0.14, 0.16], [0.3, 0.3], [0.34, 0.42], [0.32, 0.43], [0.27, 0.32], [0, 0.26]], 24), 0x33302e)]; for (let i = 0; i < 9; i++) FM.push(col(at(new THREE.CylinderGeometry(0.028, 0.034, 0.42, 7), Math.cos(i * 2.1) * 0.08, 0.42 + (i % 3) * 0.035, Math.sin(i * 2.1) * 0.08, 1.1 + 0.3 * hash(i, 1), i * 2.1, 0.3), i % 2 ? 0x2a1c14 : 0x4a3222));
  const brz = new THREE.Mesh(merge(FM), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.75, metalness: 0.1 })); brz.castShadow = true; fire.add(brz);
  const fl = new THREE.Mesh(mergeGeometries([0, 1, 2].map((k) => new THREE.PlaneGeometry(0.62, 0.95, 1, 1).translate(0, 0.85, 0).rotateY(k * 1.047))), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { uClock: clock, uN: sky.U.uN, uI: { value: 1 } }, vertexShader: 'varying vec2 vUv;varying vec3 vP;void main(){vUv=uv;vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 vUv;varying vec3 vP;uniform sampler2D uN;uniform float uClock,uI;void main(){vec2 u=vUv;float x=(u.x-.5)*2.;float n=texture2D(uN,vec2(u.x*.35+vP.z*.7,u.y*.45-uClock*.55)).b*.6+texture2D(uN,vec2(u.x*.7+.3,u.y*.8-uClock*.95)).g*.5;x+=(n-.5)*.75*u.y;float w=mix(.62,.05,pow(u.y,.8));float b=smoothstep(w,0.,abs(x))*smoothstep(1.,.25,u.y+(n-.5)*.9)*smoothstep(0.,.1,u.y);vec3 c=mix(vec3(1.,.16,.02),vec3(1.,.72,.28),smoothstep(.25,.95,b));gl_FragColor=vec4(c*b*1.5*uI,1.);}` })); fl.renderOrder = 80; fire.add(fl);
  const fL = new THREE.PointLight(0xff8a3c, 3, 9, 1.8); fL.position.set(0, 0.95, 0); fire.add(fL);

  return { grass: gi, reed, clock, deck, papers, fire, flame: fl, fireLight: fL, lh, lamp, beam: bp, beamM, ropeCurve };
}
