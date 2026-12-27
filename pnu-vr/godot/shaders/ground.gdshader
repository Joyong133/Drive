shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
#include "common.gdshaderinc"
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tn : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D lm : filter_linear_mipmap, repeat_disable;                       // 밝기 제곱근, 햇빛
uniform sampler2D lc : filter_linear_mipmap, repeat_disable;                       // 빛의 색(밝기로 나눈 값 / 2)
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 wp; varying vec3 wn; varying flat vec2 la; varying flat vec2 rd;
global uniform sampler2D g_pal : filter_nearest, repeat_disable;
varying flat vec3 tint; varying float tl;                                         // tl: 지하주차장 굴과 계단의 등불 밝기(UV2.x)
void vertex() {
	wp = VERTEX; wn = NORMAL; tl = UV2.x; la = floor(COLOR.xy * 255.0 + 0.5); tint = texelFetch(g_pal, ivec2(int(COLOR.a * 255.0 + 0.5), 0), 0).rgb * 2.0;
}
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn);
	vec3 a = texture(ta, vec3(UV, la.x)).rgb; vec3 q = texture(tn, vec3(UV, la.x)).rgb; float w = COLOR.b;
	vec4 m1 = texture(noise, wp.xz * 0.021); vec4 m2 = texture(noise, wp.xz * 0.0047 + 0.37);
	if (w > 0.01) { vec3 a2 = texture(ta, vec3(UV.yx * 0.83 + 0.31, la.y)).rgb; vec3 q2 = texture(tn, vec3(UV.yx * 0.83 + 0.31, la.y)).rgb; float k = smoothstep(0.0, 1.0, clamp((w - 0.5) * 2.2 + 0.5 + (dot(a2 - a, vec3(1.2)) + (m1.g - 0.5) * 1.4) * min(1.0, 6.0 * w * (1.0 - w)), 0.0, 1.0)); a = mix(a, a2, k); q = mix(q, q2.yxz, k); }
	a *= a; vec3 alb = a * tint * (0.70 + 0.36 * m1.r + 0.30 * m2.r); alb = mix(alb, alb * vec3(1.10, 1.0, 0.86), (m2.g - 0.5));
	vec3 n = dist < 60.0 ? bump(N, wp, UV, (q.xy * 2.0 - 1.0) * 1.1) : N;
	vec2 gu = vec2((wp.x + N.x * 0.45 + 560.0) / 1120.0, (wp.z + N.z * 0.45 + 560.0) / 1000.0);       // 선 면은 바로 앞바닥의 빛을 받는다
	 vec4 L = texture(lm, gu); vec3 ind = L.g * L.g * 3.0 * texture(lc, gu).rgb; if (tl > 0.001) { ind = vec3(0.97, 1.0, 0.95) * tl; L.a = 0.0; }
	vec3 c = lit(alb, 0.0, max(q.z, 0.45), n, -vd, ind, L.a, clamp(ind.g * 1.4, 0.0, 0.7));
	ALBEDO = tonemap(haze(c, vd, dist));
}
