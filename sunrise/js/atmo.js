// 대기 산란(레일리·미·오존)을 CPU에서 미리 계산해 두고, 주변광·노출도 여기서 구한다.
import * as THREE from 'three';
export const RG = 6360, RT = 6460;
const BR = [5.802e-3, 13.558e-3, 33.1e-3], BMS = 3.2e-3, BMA = 0.5e-3, BO = [0.65e-3, 1.881e-3, 0.085e-3];
const TW = 256, TH = 64, MW = 32, MH = 24;
const T = new Float32Array(TW * TH * 3), M = new Float32Array(MW * MH * 3);
const H = Math.sqrt(RT * RT - RG * RG);
const dR = (h) => Math.exp(-h / 8), dM = (h) => Math.exp(-h / 1.2), dO = (h) => Math.max(0, 1 - Math.abs(h - 25) / 15);

function buildT() {
  for (let j = 0; j < TH; j++) for (let i = 0; i < TW; i++) {
    const rho = H * (j / (TH - 1)), r = Math.sqrt(rho * rho + RG * RG);
    const dmin = RT - r, dmax = rho + H, d = dmin + (i / (TW - 1)) * (dmax - dmin);
    const mu = d < 1e-6 ? 1 : (H * H - rho * rho - d * d) / (2 * r * d);
    const n = 40; let a = 0, b = 0, c = 0;
    for (let k = 0; k < n; k++) {
      const t0 = (k / n) ** 2, t1 = ((k + 1) / n) ** 2, t = d * (t0 + t1) / 2, dt = d * (t1 - t0);
      const h = Math.sqrt(r * r + t * t + 2 * r * mu * t) - RG;
      a += dR(h) * dt; b += dM(h) * dt; c += dO(h) * dt;
    }
    for (let q = 0; q < 3; q++) T[(j * TW + i) * 3 + q] = Math.exp(-(BR[q] * a + (BMS + BMA) * b + BO[q] * c));
  }
}
export function trans(h, mu, out) {
  const r = RG + Math.max(h, 0), rho = Math.sqrt(Math.max(0, r * r - RG * RG));
  const disc = r * r * (mu * mu - 1) + RT * RT, d = Math.max(0, -r * mu + Math.sqrt(Math.max(disc, 0)));
  const dmin = RT - r, dmax = rho + H;
  const x = Math.min(1, Math.max(0, (d - dmin) / (dmax - dmin))) * (TW - 1), y = Math.min(1, rho / H) * (TH - 1);
  const i = Math.min(TW - 2, x | 0), j = Math.min(TH - 2, y | 0), u = x - i, v = y - j;
  // 지구 그림자: 해 원반 크기만큼 부드럽게
  const hor = -Math.sqrt(Math.max(0, 1 - (RG / r) ** 2)), s = Math.min(1, Math.max(0, (mu - hor + 0.0046) / 0.0092));
  for (let q = 0; q < 3; q++) {
    const a = T[(j * TW + i) * 3 + q], b = T[(j * TW + i + 1) * 3 + q], c = T[((j + 1) * TW + i) * 3 + q], e = T[((j + 1) * TW + i + 1) * 3 + q];
    out[q] = s * ((a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + e * u) * v);
  }
  return out;
}
const hitTop = (r, mu) => -r * mu + Math.sqrt(r * r * (mu * mu - 1) + RT * RT);
function hitGround(r, mu) { const d = r * r * (mu * mu - 1) + RG * RG; return mu < 0 && d > 0 ? -r * mu - Math.sqrt(d) : -1; }
function buildM() {
  const t3 = [0, 0, 0];
  for (let j = 0; j < MH; j++) for (let i = 0; i < MW; i++) {
    const mus = (i / (MW - 1)) * 2 - 1, r = RG + 0.01 + (j / (MH - 1)) * (RT - RG - 0.02), ss = Math.sqrt(1 - mus * mus);
    const L = [0, 0, 0], F = [0, 0, 0], ND = 32, N = 14;
    for (let k = 0; k < ND; k++) {
      const mu = 1 - 2 * (k + 0.5) / ND, ph = k * 2.399963, s = Math.sqrt(1 - mu * mu), dx = s * Math.cos(ph);
      const g = hitGround(r, mu), len = g > 0 ? g : hitTop(r, mu), od = [0, 0, 0];
      for (let n = 0; n < N; n++) {
        const t = len * ((n + 0.5) / N), dt = len / N, rr = Math.sqrt(r * r + t * t + 2 * r * mu * t), h = rr - RG;
        const ms = ((r + t * mu) * mus + t * dx * ss) / rr; trans(h, ms, t3);
        for (let q = 0; q < 3; q++) {
          const sc = BR[q] * dR(h) + BMS * dM(h), ex = (sc + BMA * dM(h) + BO[q] * dO(h)) * dt;
          const Tr = Math.exp(-od[q] - ex / 2); od[q] += ex;
          L[q] += Tr * sc * t3[q] * dt / ND / (4 * Math.PI); F[q] += Tr * sc * dt / ND;
        }
      }
      if (g > 0) { const ms = ((r + len * mu) * mus + len * dx * ss) / RG; trans(0, ms, t3); for (let q = 0; q < 3; q++) L[q] += Math.exp(-od[q]) * t3[q] * Math.max(ms, 0) * 0.1 / Math.PI / ND; }
    }
    for (let q = 0; q < 3; q++) M[(j * MW + i) * 3 + q] = L[q] / (1 - Math.min(F[q], 0.95));
  }
}
function ms(h, mus, out) {
  const x = (mus * 0.5 + 0.5) * (MW - 1), y = Math.min(1, Math.max(0, h / 100)) * (MH - 1), i = Math.min(MW - 2, x | 0), j = Math.min(MH - 2, y | 0), u = x - i, v = y - j;
  for (let q = 0; q < 3; q++) out[q] = (M[(j * MW + i) * 3 + q] * (1 - u) + M[(j * MW + i + 1) * 3 + q] * u) * (1 - v) + (M[((j + 1) * MW + i) * 3 + q] * (1 - u) + M[((j + 1) * MW + i + 1) * 3 + q] * u) * v;
}
function tex(src, w, h) {
  const d = new Uint16Array(w * h * 4);
  for (let i = 0; i < w * h; i++) { for (let q = 0; q < 3; q++) d[i * 4 + q] = THREE.DataUtils.toHalfFloat(src[i * 3 + q]); d[i * 4 + 3] = 0x3c00; }
  const t = new THREE.DataTexture(d, w, h, THREE.RGBAFormat, THREE.HalfFloatType);
  t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
export let texT, texM;
export function init() { buildT(); buildM(); texT = tex(T, TW, TH); texM = tex(M, MW, MH); }

const a3 = [0, 0, 0], b3 = [0, 0, 0];
export function radiance(x, y, z, s, out, N = 14) { // s: 해 방향
  const r = RG + 0.02, mu = Math.max(y, 0.004), len = hitTop(r, mu), od = [0, 0, 0], c = x * s.x + y * s.y + z * s.z;
  const pr = 3 / (16 * Math.PI) * (1 + c * c), g = 0.78, pm = (3 / (8 * Math.PI)) * ((1 - g * g) * (1 + c * c)) / ((2 + g * g) * Math.pow(1 + g * g - 2 * g * c, 1.5));
  out[0] = out[1] = out[2] = 0;
  for (let n = 0; n < N; n++) {
    const t0 = (n / N) ** 2, t1 = ((n + 1) / N) ** 2, t = len * (t0 + t1) / 2, dt = len * (t1 - t0), rr = Math.sqrt(r * r + t * t + 2 * r * mu * t), h = rr - RG;
    const m = ((r + t * mu) * s.y + t * (x * s.x + z * s.z)) / rr; trans(h, m, a3); ms(h, m, b3);
    for (let q = 0; q < 3; q++) {
      const R = BR[q] * dR(h), Mi = BMS * dM(h), ex = (R + Mi + BMA * dM(h) + BO[q] * dO(h)) * dt, Tr = Math.exp(-od[q] - ex / 2); od[q] += ex;
      out[q] += Tr * ((R * pr + Mi * pm) * a3[q] + (R + Mi) * b3[q]) * dt;
    }
  }
  return out;
}
// 주변광(구면조화 L2)과 노출
const DIRS = []; for (let i = 0; i < 40; i++) { const y = (i + 0.5) / 40, p = i * 2.399963, s = Math.sqrt(1 - y * y); DIRS.push([s * Math.cos(p), y, s * Math.sin(p)]); }
export const env = { sh: new THREE.SphericalHarmonics3(), up: new THREE.Vector3(), east: new THREE.Vector3(), avg: new THREE.Vector3(), sunT: new THREE.Vector3(), exposure: 1, lum: 0 };
const v = new THREE.Vector3(), o3 = [0, 0, 0], bas = new Array(9).fill(0);
const NIGHT = [1.1e-6, 1.6e-6, 3.0e-6]; // 별빛·대기광 바닥값
export function update(sunDir, sunAlt) {
  const sh = env.sh.coefficients; for (const c of sh) c.set(0, 0, 0);
  let ar = 0, ag = 0, ab = 0; const w = 2 * Math.PI / 40;
  const add = (x, y, z, r, g, b, k) => { v.set(x, y, z); THREE.SphericalHarmonics3.getBasisAt(v, bas); for (let i = 0; i < 9; i++) { sh[i].x += r * bas[i] * k; sh[i].y += g * bas[i] * k; sh[i].z += b * bas[i] * k; } };
  const L = DIRS.map(([x, y, z]) => { radiance(x, y, z, sunDir, o3, 10); const r = o3[0] + NIGHT[0], g = o3[1] + NIGHT[1], b = o3[2] + NIGHT[2]; ar += r / 40; ag += g / 40; ab += b / 40; return [r, g, b]; });
  const lum = 0.25 * ar + 0.6 * ag + 0.15 * ab;
  // 눈의 순응: 어두울수록 노출을 올리되 밤은 밤답게 남긴다
  const E = 0.145 / Math.pow(lum, 0.83); env.exposure = E; env.lum = lum;
  DIRS.forEach(([x, y, z], i) => { const [r, g, b] = L[i]; add(x, y, z, r * E, g * E, b * E, w); add(x, -y, z, (r * 0.25 + ar * 0.12) * E, (g * 0.25 + ag * 0.12) * E, (b * 0.25 + ab * 0.12) * E, w); });
  env.avg.set(ar, ag, ab).multiplyScalar(E);
  radiance(0, 1, 0, sunDir, o3); env.up.set(o3[0] + NIGHT[0], o3[1] + NIGHT[1], o3[2] + NIGHT[2]).multiplyScalar(E);
  const hl = Math.hypot(sunDir.x, sunDir.z); radiance(sunDir.x / hl * 0.98, 0.2, sunDir.z / hl * 0.98, sunDir, o3); env.east.set(o3[0], o3[1], o3[2]).multiplyScalar(E);
  trans(0.02, Math.sin(Math.max(sunAlt, -0.25) * Math.PI / 180), a3); env.sunT.set(a3[0], a3[1], a3[2]);
}
export const GLSL = /* glsl */`
#define PI 3.14159265
const float RG=6360.,RT=6460.,HH=1132.2544;
const vec3 BR=vec3(5.802e-3,13.558e-3,33.1e-3),BO=vec3(.65e-3,1.881e-3,.085e-3);const float BMS=3.2e-3,BMA=.5e-3;
uniform sampler2D uT,uM;
vec3 sunTrans(float h,float mu){float r=RG+max(h,0.),rho=sqrt(max(0.,r*r-RG*RG));
 float d=max(0.,-r*mu+sqrt(max(r*r*(mu*mu-1.)+RT*RT,0.)));float dmin=RT-r,dmax=rho+HH;
 vec2 uv=vec2((d-dmin)/(dmax-dmin),rho/HH);uv=clamp(uv,0.,1.)*vec2(255./256.,63./64.)+vec2(.5/256.,.5/64.);
 float hor=-sqrt(max(0.,1.-(RG/r)*(RG/r)));return texture2D(uT,uv).rgb*smoothstep(-.0046,.0046,mu-hor);}
vec3 multi(float h,float mu){return texture2D(uM,vec2(mu*.5+.5,h/100.)*vec2(31./32.,23./24.)+vec2(.5/32.,.5/24.)).rgb;}
`;
