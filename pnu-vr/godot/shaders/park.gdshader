shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// 지하주차장 안. 정점 색: r = 바닥 재질 층(255 = 무늬 없는 칠), g = 종류(0 콘크리트, 1 에폭시 바닥, 2 골판 천장, 3 켜진 등, 4 반들반들하게 칠한 면, 5 흰 수성페인트), a = 색
#include "common.gdshaderinc"
#include "park.gdshaderinc"
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tn : filter_linear_mipmap, repeat_enable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform sampler2D g_pal : filter_nearest, repeat_disable;
varying vec3 wp; varying vec3 wn; varying float vl; varying flat ivec2 lf; varying flat vec3 tint;
void vertex() { wp = VERTEX; wn = NORMAL; vl = UV2.x; lf = ivec2(floor(COLOR.rg * 255.0 + 0.5)); tint = texelFetch(g_pal, ivec2(int(COLOR.a * 255.0 + 0.5), 0), 0).rgb * 2.0; }
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn); vec3 c;
	if (lf.y == 1) {                                 // 에폭시 바닥: 등과 천장이 길게 비친다
		vec2 ab = pab(wp.xz); float L = pfloor(ab); vec4 m = texture(noise, wp.xz * 0.043), m2 = texture(noise, wp.xz * 0.31); float worn = smoothstep(0.45, 0.8, m.r) * 0.35 + m2.g * 0.12;
		vec3 alb = tint * (0.88 + 0.20 * m.g) * (1.0 - 0.12 * worn); vec3 n = normalize(vec3((m2.r - 0.5) * 0.010, 1.0, (m2.g - 0.5) * 0.010)); vec3 r = reflect(vd, n); r.y = abs(r.y);
		float F = 0.045 + 0.955 * pow(1.0 - max(-vd.y, 0.0), 5.0); float open = smoothstep(0.03, 0.30, L); c = alb * PLC * L + parkenv(wp, r, 0.035 + 0.05 * worn) * min(F * 1.25, 0.75) * (0.15 + 0.85 * open);
	} else if (lf.y == 2) {                          // 골판 데크 천장: 골 간격 0.2 m, 멀면 고르게
		float L = pceil(pab(wp.xz)); float u = UV.y / 0.2; float w = fwidth(u); float f = fract(u); float up = smoothstep(0.10, 0.18, f) * smoothstep(0.62, 0.54, f), sl = step(0.10, f) * step(f, 0.18) + step(0.54, f) * step(f, 0.62); float rib = mix(0.62 + 0.38 * up - 0.18 * sl, 0.80, smoothstep(0.25, 0.9, w)); c = tint * PLC * L * rib * (0.9 + 0.2 * texture(noise, wp.xz * 0.05).r);
	} else if (lf.y == 3) c = PLC * vl;
	else {
		vec3 alb = tint; if (lf.x < 255) { vec3 a = texture(ta, vec3(UV, float(lf.x))).rgb; alb *= a * a; if (dist < 20.0) { vec3 q = texture(tn, vec3(UV, float(lf.x))).rgb; N = bump(N, wp, UV, (q.xy * 2.0 - 1.0) * 0.7); } }
		if (lf.y == 5) alb *= 0.86 + 0.20 * texture(noise, vec2(wp.x + wp.z, wp.y * 1.3) * 0.11).r + 0.05 * texture(noise, vec2(wp.x - wp.z, wp.y) * 0.9).g;
		float sh = 1.0 + 0.25 * dot(N - normalize(wn), vec3(0.3, 0.9, 0.3)); c = alb * PLC * vl * sh;
		if (lf.y == 4) { float F = 0.04 + 0.96 * pow(1.0 - max(dot(N, -vd), 0.0), 5.0); c += parkenv(wp, reflect(vd, N), 0.20) * F * 0.6 * clamp(vl * 3.0, 0.0, 1.0); }
	}
	ALBEDO = tonemap(c);
}
