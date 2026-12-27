// 야외 소품: 실내 재질 배열 + 야외 빛. 인스턴스 값 = (해, 하늘, 색 번호/이름 칸, 난수)
#include "common.gdshaderinc"
#ifdef PARK
#include "park.gdshaderinc"
#endif
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tn : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray od : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray ga : filter_linear_mipmap_anisotropic, repeat_enable;      // 바깥 바닥 재질: 돌로 된 상징물이 같이 쓴다(층 60+)
uniform sampler2DArray gn : filter_linear_mipmap, repeat_enable;
global uniform sampler2D g_pal : filter_nearest, repeat_disable;
const float SZ[20] = { 3.0, 2.4, 2.4, 2.4, 2.4, 1.8, 2.4, 2.4, 1.2, 2.0, 1.6, 1.6, 1.8, 1.5, 1.5, 1.0, 1.0, 2.4, 3.0, 1.0 };
const vec3 CARC[12] = { vec3(.72, .72, .71), vec3(.010, .010, .012), vec3(.42, .43, .45), vec3(.10, .105, .115), vec3(.012, .03, .11), vec3(.33, .015, .015), vec3(.45, .40, .32), vec3(.03, .10, .16), vec3(.55, .53, .47), vec3(.02, .07, .05), vec3(.20, .09, .05), vec3(.60, .33, .03) };
varying vec3 wp; varying vec3 wn; varying float ao; varying flat vec3 tint; varying flat ivec2 lf; varying flat vec4 ic;
vec3 plate(float id, vec2 u) {                       // 차 번호판: 숫자 셋, 한글, 숫자 넷. 번호는 인스턴스 난수에서
	float x = (u.x - 0.085) / 0.108; if (x > 4.0) x = max(4.0, x - 0.35); float k = floor(clamp(x, 0.0, 7.0)); uint n = uint(id * 65521.0) * 2654435761u + uint(k) * 40503u; n ^= n >> 15u; n *= 2246822519u; n ^= n >> 13u;
	uint g = k == 3.0 ? 10u + n % 14u : k == 0.0 ? 1u + n % 3u : n % 10u; vec2 q = vec2(x - k, (u.y - 0.14) / 0.72); vec2 s = vec2(42.0 / 1024.0, 62.0 / 1024.0); vec2 gx = dFdx(u) * vec2(s.x / 0.108, s.y / 0.72) * 0.6, gy = dFdy(u) * vec2(s.x / 0.108, s.y / 0.72) * 0.6;
	vec3 c = textureLod(od, vec3((float(g) + clamp(q.x, 0.02, 0.98)) * s.x, 961.0 / 1024.0 + (1.0 - clamp(q.y, 0.0, 1.0)) * s.y, 10.0), max(0.0, 0.5 * log2(length(gx) * length(gy) * 1048576.0 + 1e-6))).rgb; c = mix(c, vec3(0.894), x < 0.0 || x > 8.0 ? 1.0 : smoothstep(0.41, 0.47, abs(q.x - 0.5)));
	vec2 e = min(u, 1.0 - u) * vec2(0.52, 0.115); float w = max(fwidth(u.y) * 0.115, 0.0004); return mix(vec3(0.12), c, smoothstep(0.0035 - w, 0.0035 + w, min(e.x, e.y)));
}
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); ao = UV2.x; ic = INSTANCE_CUSTOM; lf = ivec2(floor(COLOR.rg * 255.0 + 0.5)); int p = int(COLOR.a * 255.0 + 0.5);
	tint = p == 220 ? CARC[int(ic.z + 0.5) % 12] : texelFetch(g_pal, ivec2(p, 1), 0).rgb * 2.0;
	if (p == 220) lf.y = 4;                          // 차 도장
}
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn); vec3 c; float metal = 0.0, rough = 0.5; vec3 alb;
#ifdef PARK
	vec3 ind = PLC * (0.72 + 0.28 * N.y) * ic.y * (0.15 + 0.85 * ao); float sun = 0.0;      // 지하주차장: 등불만
#else
	vec3 ind = mix(vec3(.30, .28, .235) * (0.25 + 0.75 * ic.x), SKYL, N.y * 0.5 + 0.5) * ic.y * ao; float sun = ic.x * smoothstep(0.04, 0.30, ao);
#endif
#ifdef NET
	if (lf.y == 7) {                                 // 승강기탑·난간의 유리: 옅은 색 + 하늘 비침
		float F = 0.04 + 0.96 * pow(1.0 - abs(dot(N, vd)), 5.0); vec3 n2 = dot(N, vd) > 0.0 ? -N : N; vec3 r = reflect(vd, n2); vec3 e = env(vec3(r.x, abs(r.y) * 0.9 + 0.04, r.z), 0.04) * ic.y; float a = 0.20 + 0.80 * F;
		c = (tint * 0.032 * (ind + SUNL * sun * 0.3) + e * F + SUNL * ic.x * F * pow(max(dot(r, SUN), 0.0), 900.0) * 20.0) / a; ALPHA = a;
	} else if (lf.y >= 11) {                         // 못(11)과 개울(12)의 물: 잔물결, 하늘 비침
		bool fl = lf.y == 12; float t = TIME; vec2 q = fl ? UV - vec2(t * 0.6, 0.0) : UV; float k = (fl ? 0.13 : 0.030) * clamp(1.5 - dist * 0.03, 0.2, 1.0);
		vec2 g = vec2(cos(q.x * 6.1 + 1.7 * sin(q.y * 3.3 + t * 0.7)), cos(q.y * 7.3 + 1.5 * sin(q.x * 2.9 - t * 0.6))) + 0.6 * vec2(cos(q.x * 15.0 + q.y * 9.0 + t * 1.9), cos(q.y * 17.0 - q.x * 6.0 - t * 1.6));
		vec3 n2 = normalize(vec3(g.x * k, 1.0, g.y * k)); float F = 0.02 + 0.98 * pow(1.0 - max(dot(n2, -vd), 0.0), 5.0); vec3 r = reflect(vd, n2); vec3 e = env(vec3(r.x, abs(r.y) * 0.95 + 0.03, r.z), 0.03) * (0.25 + 0.75 * ic.y); float b = fl ? 0.18 : 0.46; float a = mix(b, 1.0, F);
		c = (tint * 0.30 * b * (ind + SUNL * sun * 0.4) + e * F + SUNL * ic.x * F * pow(max(dot(r, SUN), 0.0), 420.0) * 14.0) / a; ALPHA = a;
	} else {
		float cs = lf.y == 9 ? 0.11 : lf.y == 10 ? 0.045 : 0.065; vec2 u = UV / cs; vec2 q = lf.y >= 9 ? u : vec2(0.707 * (u.x - u.y), 0.707 * (u.x + u.y)); vec2 g = abs(fract(q) - 0.5); float w = max(fwidth(u.x), fwidth(u.y)); float th = lf.y == 9 ? 0.045 : lf.y == 10 ? 0.09 : 0.05; float ln = max(smoothstep(0.5 - th - w, 0.5 - th + w, g.x), smoothstep(0.5 - th - w, 0.5 - th + w, g.y)); float av = 4.0 * th * 0.9;
		alb = lf.y >= 9 ? tint * 0.7 : vec3(.03, .09, .05); c = alb * (ind + SUNL * abs(dot(N, SUN)) * sun * 0.7); ALPHA = mix(ln, av, smoothstep(0.25, 0.8, w)) * 0.95;
	}
#else
#ifdef PARK
	if (lf.y == 5) c = vec3(0.012, 0.014, 0.015) + parkenv(wp, reflect(vd, N), 0.02) * (0.05 + 0.95 * pow(1.0 - max(dot(N, -vd), 0.0), 5.0));
#else
	if (lf.y == 5) { float F = 0.05 + 0.95 * pow(1.0 - max(dot(N, -vd), 0.0), 5.0); vec3 r = reflect(vd, N); vec3 e = env(vec3(r.x, abs(r.y) * 0.9 + 0.04, r.z), 0.05) * smoothstep(-0.25, 0.25, r.y); c = vec3(0.012, 0.014, 0.015) + e * F * (0.35 + 0.65 * ic.y) + SUNL * ic.x * F * pow(max(dot(r, SUN), 0.0), 900.0) * 20.0; }
#endif
	else {
		if (lf.x >= 100) {
			vec2 u = UV; float l = float(lf.x - 100); if (lf.y == 7) { int i = int(ic.z + 0.5); l = float(i / 22); i %= 22; u = vec2((float(i % 2) + clamp(u.x, .003, .997)) * 0.5, 1.0 - (float(i / 2) + 1.0 - clamp(u.y, .01, .99)) / 11.0); }
			if (lf.y == 6) alb = plate(ic.w, (UV - vec2(0.502, 0.604)) / vec2(0.246, 0.060)); else alb = texture(od, vec3(u.x, 1.0 - u.y, l)).rgb;
			alb *= alb; rough = 0.45;
		} else {
			vec2 u; vec3 q;
			if (lf.x >= 60) { float l = float(lf.x - 60); u = UV / (lf.x == 73 || lf.x == 76 ? 2.0 : 2.6); alb = texture(ga, vec3(u, l)).rgb; q = texture(gn, vec3(u, l)).rgb; }
			else { u = UV / SZ[lf.x]; alb = texture(ta, vec3(u, float(lf.x))).rgb; q = texture(tn, vec3(u, float(lf.x))).rgb; }
			alb *= alb; alb *= tint; rough = clamp(q.z, 0.2, 1.0); metal = lf.x == 13 ? 0.55 : 0.0; if (dist < 14.0 && lf.y != 4) N = bump(N, wp, u, q.xy * 2.0 - 1.0);
			if (lf.y == 4) { alb = tint; rough = 0.42; }
		}
#ifdef PARK
		c = alb * ind + parkenv(wp, reflect(vd, N), lf.y == 4 ? 0.045 : 0.22) * (0.04 + 0.96 * pow(1.0 - max(dot(N, -vd), 0.0), 5.0)) * (lf.y == 4 ? 1.0 : 0.4) * clamp(ao * 1.2, 0.0, 1.0); if (lf.y == 2) c += alb * 1.6;
#else
		c = lit(alb, metal, rough, N, -vd, ind, sun, clamp(ao * ic.y, 0.0, 0.9)); if (lf.y == 2) c += alb * 0.35;
		if (lf.y == 4) { float F = 0.04 + 0.96 * pow(1.0 - max(dot(N, -vd), 0.0), 5.0); vec3 r = reflect(vd, N); vec3 e = r.y > 0.0 ? env(r, 0.08) : vec3(.16, .155, .14); e = mix(vec3(.13, .14, .11), e, smoothstep(0.02, 0.22, r.y)); c += e * F * clamp(ao * 1.2, 0.0, 1.0) * ic.y + SUNL * sun * F * sunspec(N, -vd, 0.10) * 0.25; }
#endif
	}
#endif
	ALBEDO = tonemap(haze(c, vd, dist));
}
