// 간절곶(동경 129.3606°, 북위 35.3594°)에서 본 해·달·금성·별의 실제 위치 계산.
// 저정밀 공식이지만 해돋이 시각은 1분 안쪽으로 맞는다.
const D = Math.PI / 180;
export const SITE = { lat: 35.3594, lon: 129.3606, heading: 118 }; // heading: 월드 -Z 가 가리키는 방위각

const norm = (x) => ((x % 360) + 360) % 360;
export const days2000 = (ms) => ms / 86400000 - 10957.5;
export const lst = (ms) => norm(280.46061837 + 360.98564736629 * days2000(ms) + SITE.lon);

export function altAz(raDeg, decDeg, ms) {
  const H = (lst(ms) - raDeg) * D, d = decDeg * D, p = SITE.lat * D;
  const alt = Math.asin(Math.sin(d) * Math.sin(p) + Math.cos(d) * Math.cos(p) * Math.cos(H));
  const az = Math.atan2(-Math.sin(H) * Math.cos(d), Math.sin(d) * Math.cos(p) - Math.cos(d) * Math.sin(p) * Math.cos(H));
  return { alt: alt / D, az: norm(az / D) };
}
const ecl = (lon, lat, n) => {
  const e = (23.439 - 4e-7 * n) * D, l = lon * D, b = lat * D;
  return {
    ra: norm(Math.atan2(Math.sin(l) * Math.cos(e) - Math.tan(b) * Math.sin(e), Math.cos(l)) / D),
    dec: Math.asin(Math.sin(b) * Math.cos(e) + Math.cos(b) * Math.sin(e) * Math.sin(l)) / D,
  };
};
export function sun(ms) {
  const n = days2000(ms) + 0.0008;
  const g = norm(357.528 + 0.9856003 * n) * D;
  const L = norm(280.46 + 0.9856474 * n) + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g);
  const q = ecl(L, 0, n);
  return { ...altAz(q.ra, q.dec, ms), lon: norm(L), r: 1.00014 - 0.01671 * Math.cos(g) };
}
export function moon(ms) {
  const n = days2000(ms) + 0.0008;
  const L = 218.316 + 13.176396 * n, M = (134.963 + 13.064993 * n) * D, F = (93.272 + 13.22935 * n) * D;
  const De = (297.85 + 12.190749 * n) * D, Ms = (357.528 + 0.9856003 * n) * D;
  const lon = L + 6.289 * Math.sin(M) + 1.274 * Math.sin(2 * De - M) + 0.658 * Math.sin(2 * De) + 0.214 * Math.sin(2 * M) - 0.186 * Math.sin(Ms) - 0.114 * Math.sin(2 * F);
  const lat = 5.128 * Math.sin(F) + 0.281 * Math.sin(M + F) + 0.278 * Math.sin(M - F) + 0.173 * Math.sin(2 * De - F);
  const q = ecl(lon, lat, n), a = altAz(q.ra, q.dec, ms);
  a.alt -= 0.95 * Math.cos(a.alt * D); // 지평시차
  return a;
}
// 행성: 태양중심 궤도요소(J2000)로 케플러 방정식 풀이
const EL = {
  venus: [0.72333, 0.00677, 3.3947, 181.9798, 131.6025, 76.6798, 585.178],
  mars: [1.52371, 0.0934, 1.8497, -4.5534, -23.9436, 49.5595, 191.403],
  jupiter: [5.20289, 0.04839, 1.3044, 34.3964, 14.7285, 100.4739, 30.3491],
};
const EARTH = [1.0, 0.01671, 0, 100.4646, 102.9377, 0, 359.9937];
function helio([a, e, i, L0, w, N, rate], n) {
  const c = n / 36525, L = L0 + (rate < 100 && a > 5 ? 3034.746 : a < 1 ? 58517.8154 : a > 1.1 ? 19140.3027 : 35999.3724) * c;
  const M = norm(L - w) * D;
  let E = M;
  for (let k = 0; k < 6; k++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
  const x = a * (Math.cos(E) - e), y = a * Math.sqrt(1 - e * e) * Math.sin(E);
  const o = (w - N) * D, O = N * D, I = i * D;
  const co = Math.cos(o), so = Math.sin(o), cO = Math.cos(O), sO = Math.sin(O), cI = Math.cos(I), sI = Math.sin(I);
  return [(co * cO - so * sO * cI) * x + (-so * cO - co * sO * cI) * y, (co * sO + so * cO * cI) * x + (-so * sO + co * cO * cI) * y, so * sI * x + co * sI * y];
}
export function planet(name, ms) {
  const n = days2000(ms), p = helio(EL[name], n), e = helio(EARTH, n);
  const x = p[0] - e[0], y = p[1] - e[1], z = p[2] - e[2];
  const pre = 0.0000382 * n; // 세차 보정(°)
  const q = ecl(Math.atan2(y, x) / D + pre, Math.atan2(z, Math.hypot(x, y)) / D, n);
  return altAz(q.ra, q.dec, ms);
}
// 대기 굴절(°): 겉보기 고도 → 굴절량, 참고도 → 굴절량
export const refrApp = (a) => 1 / Math.tan((a + 7.31 / (a + 4.4)) * D) / 60;
export const refrTrue = (h) => (h < -2 ? 0 : 1.02 / Math.tan((h + 10.3 / (h + 5.11)) * D) / 60);
// 고도·방위 → 월드 방향
export function dir(alt, az, out) {
  const a = alt * D, p = (az - SITE.heading) * D;
  return out.set(Math.cos(a) * Math.sin(p), Math.sin(a), -Math.cos(a) * Math.cos(p));
}
export function newYearMs(now = new Date()) {
  const k = new Date(now.getTime() + 9 * 3600e3); // 한국 시각
  const y = k.getUTCMonth() >= 10 ? k.getUTCFullYear() + 1 : k.getUTCFullYear();
  return { year: y, ms: Date.UTC(y, 0, 1) - 9 * 3600e3 };
}
// 해돋이(윗변이 수평선에 닿는 순간) 찾기
export function sunriseMs(midnight) {
  let a = midnight + 6 * 3600e3, b = midnight + 9 * 3600e3;
  for (let i = 0; i < 40; i++) { const m = (a + b) / 2; if (sun(m).alt < -0.8333) a = m; else b = m; }
  return a;
}
const STEM = ['경', '신', '임', '계', '갑', '을', '병', '정', '무', '기'], BR = ['신', '유', '술', '해', '자', '축', '인', '묘', '진', '사', '오', '미'];
const COLOR = ['흰', '흰', '검은', '검은', '푸른', '푸른', '붉은', '붉은', '황금', '황금'];
const ANI = ['원숭이', '닭', '개', '돼지', '쥐', '소', '호랑이', '토끼', '용', '뱀', '말', '양'];
export const zodiac = (y) => ({ name: STEM[y % 10] + BR[y % 12] + '년', animal: COLOR[y % 10] + ' ' + ANI[y % 12] });
