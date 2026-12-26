shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// 캠퍼스 밖 건물: 창문은 수식으로 그린다. UV = (벽을 따라 m, 땅에서 높이 m), COLOR = (색 sqrt, 종류/4: 0 빌라·상가, 1 아파트, 2 유리, 3 지붕)
#include "common.gdshaderinc"
varying vec3 wp; varying flat vec3 wn; varying flat vec4 vc;
void vertex() { wp = VERTEX; wn = NORMAL; vc = COLOR; }
float h21(vec2 p) { vec3 q = fract(p.xyx * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float cover(vec2 f, vec2 lo, vec2 hi, vec2 w) { vec2 a = clamp((f - lo) / w + 0.5, 0.0, 1.0) * clamp((hi - f) / w + 0.5, 0.0, 1.0); return a.x * a.y; }
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn); vec3 a = vc.rgb * vc.rgb; int k = int(vc.a * 4.0 + 0.5); float g = 0.0, ao = 1.0; vec3 gl = vec3(0.0);
	if (k < 3) {
		vec2 cell = k == 0 ? vec2(3.2, 2.9) : k == 1 ? vec2(4.4, 2.9) : vec2(1.6, 2.9); vec2 q = vec2(UV.x, UV.y - 0.35) / cell; vec2 id = floor(q), f = q - id; vec2 w = max(fwidth(q), vec2(0.002));
		vec2 lo = k == 0 ? vec2(0.20, 0.30) : k == 1 ? vec2(0.10, 0.20) : vec2(0.03, 0.05), hi = k == 0 ? vec2(0.80, 0.80) : k == 1 ? vec2(0.90, 0.84) : vec2(0.97, 0.95);
		float r = h21(id + floor(vc.rg * 91.0)), r2 = h21(id * 1.7 + 11.0 + floor(vc.gb * 57.0)); float mean = (hi.x - lo.x) * (hi.y - lo.y); float far = smoothstep(0.35, 0.9, max(w.x, w.y)); g = mix(cover(f, lo, hi, w), mean, far);
		if (k == 0) g *= mix(step(0.16, r2), 0.84, far);
		if (id.y < 0.0) { g = 0.0; } ao = mix(0.42, 1.0, smoothstep(-1.0, 11.0, UV.y));
		float mull = (1.0 - far) * cover(vec2(abs(fract(f.x * (k == 1 ? 3.0 : 2.0)) - 0.5) * 2.0, 0.5), vec2(0.93, 0.0), vec2(1.2, 1.0), vec2(w.x * 4.0, 1.0)); g *= 1.0 - mull * 0.8;
		vec3 inr = mix(vec3(0.020, 0.022, 0.026), vec3(0.30, 0.28, 0.25), mix(step(0.62, r) * (0.3 + 0.7 * r2), 0.22, far)) * (SKYL * 0.9 + SUNL * 0.18); float nv = max(dot(N, -vd), 0.0); float fr = 0.06 + 0.94 * pow(1.0 - nv, 5.0); vec3 rn = normalize(N + (vec3(h21(id + 3.1), h21(id + 7.7), h21(id + 5.3)) - 0.5) * 0.035 * (1.0 - far)); gl = inr + env(reflect(vd, rn), 0.12) * (k == 2 ? fr + 0.22 : fr + 0.05);
		if (k == 1) a *= 1.0 - 0.10 * (1.0 - far) * step(0.93, f.y); if (k == 0) a *= 1.0 - 0.16 * (1.0 - far) * step(0.94, f.y);
	}
	vec3 c = a * (SKYL * (0.60 + 0.40 * N.y) * ao + SUNL * max(dot(N, SUN), 0.0) * mix(0.35, 1.0, ao));
	ALBEDO = tonemap(haze(mix(c, gl * mix(0.6, 1.0, ao), g), vd, dist));
}
