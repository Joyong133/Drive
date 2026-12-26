// 실내 공통. 변형: INNER(방 안) FRONT(복도 쪽 앞벽) PANEL(외벽 안쪽 판) CORR(복도 고정 메시) PROP(큰 공간 가구) LEAF(문짝)
#include "common.gdshaderinc"
#include "winhole.gdshaderinc"
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tn : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray da : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray lm : filter_linear, repeat_disable;
global uniform sampler2D g_pal : filter_nearest, repeat_disable;
uniform float zmode = 0.0;      // 1 = 계단(높이 전체 비례)
const vec3 LAMPC = vec3(1.62, 1.56, 1.47);
const vec3 WINC = vec3(0.52, 0.60, 0.72);
const float SZ[20] = { 3.0, 2.4, 2.4, 2.4, 2.4, 1.8, 2.4, 2.4, 1.2, 2.0, 1.6, 1.6, 1.8, 1.5, 1.5, 1.0, 1.0, 2.4, 3.0, 1.0 };
const float QS[8] = { 20.0, 12.0, 8.0, 6.0, 5.0, 4.0, 16.0, 10.0 };
varying vec3 wp; varying vec3 wn; varying vec2 lu; varying flat vec4 op; varying flat vec3 tint; varying flat ivec2 lf;
varying vec3 lp; varying flat vec4 ia; varying flat vec3 ex; varying flat vec3 ez; varying flat vec4 ib;
vec2 lmpage(vec2 u, float p) { p = floor(p + 0.5) * 2.0; vec2 l = vec2(texture(lm, vec3(u, p)).r, texture(lm, vec3(u, p + 1.0)).r); return l * l * 1.2; }
float corrlamp(float lat, float p, float tr, float z, float hc, vec3 n) {
	float e = 0.0; float i0 = floor(lat);
	for (int k = -1; k <= 1; k++) { vec3 d = vec3((i0 + float(k) + 0.5 - lat) * p, -tr, hc - z); float r2 = dot(d, d) + 0.04; e += max(dot(n, d), 0.0) * max(d.z, 0.0) / (r2 * r2); }
	return e * 0.92;
}
float boxblur(vec2 q, vec2 h, float b) { vec2 e = smoothstep(vec2(-b), vec2(b), h - abs(q)); return e.x * e.y; }
float hole(vec2 q, vec4 h, float b) { return smoothstep(-b, b, q.x - h.x) * smoothstep(-b, b, h.y - q.x) * smoothstep(-b, b, q.y - h.z) * smoothstep(-b, b, h.w - q.y); }
vec4 surf(vec2 uv, int l) { vec3 a = texture(ta, vec3(uv / SZ[l], float(l))).rgb; return vec4(a * a, 1.0); }
vec3 sign_tex(vec2 u, int nm, int num) {
	vec3 bg = vec3(0.92, 0.92, 0.90); vec2 g;
	if (u.y > 0.46) {
		float s = (u.x - 0.14) / 0.72 * 3.0; int dg = int(floor(s)); if (num >= 1000) { s = (u.x - 0.05) / 0.9 * 4.0; dg = int(floor(s)) - 1; }
		if (s < 0.0 || dg > 2) return bg; int v = dg == -1 ? num / 1000 : dg == 0 ? (num / 100) % 10 : dg == 1 ? (num / 10) % 10 : num % 10; g = vec2(fract(s), (u.y - 0.46) / 0.54); if (g.y < 0.05 || g.y > 0.95) return bg;
		vec3 c = textureGrad(da, vec3((float(v % 8) + g.x) / 8.0, (float(v / 8) + 1.0 - g.y) / 4.0, 9.0), dFdx(u) * 0.3, dFdy(u) * 0.3).rgb; return c * c;
	}
	if (u.y < 0.06) return bg; g = vec2(u.x, (u.y - 0.06) / 0.38); vec3 c = textureGrad(da, vec3((float(nm % 4) + g.x) / 4.0, (float(nm / 4) + 1.0 - g.y) / 16.0, 8.0), dFdx(u) * 0.25, dFdy(u) * 0.25).rgb; return c * c;
}
