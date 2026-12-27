// 외벽 공통: 유리(반사 + 창 너머 방 + 블라인드), 벽 얼룩
uniform sampler2DArray rm : filter_linear_mipmap, repeat_disable;     // 창 너머 방 그림
uniform sampler2D lm : filter_linear, repeat_disable;                // 밝기 제곱근 + 햇빛(A)
uniform sampler2D lc : filter_linear, repeat_disable;                // 빛의 색 / 밝기 / 2 (4분의 1 크기)
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
const vec2 LMS = vec2(4096.0, 4096.0);
// 유리 색: 맑은, 청록, 파랑, 갈색, 짙은 회색, 진한 파랑, 에메랄드, 적갈색 (baytex.py 의 TINT 와 같다)
const vec3 TINT[8] = { vec3(.80, .86, .84), vec3(.52, .74, .66), vec3(.42, .58, .74), vec3(.50, .41, .33), vec3(.30, .33, .37), vec3(.20, .42, .80), vec3(.22, .62, .50), vec3(.30, .12, .12) };
// 방 그림 번호: [종류 * 4 + 칸수 - 1]. blender/winview.py 의 VIEW 순서와 같다
const int RL[56] = { 13, 13, 13, 13, 1, 4, 5, 5, 0, 2, 3, 3, 6, 6, 7, 7, 8, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 11, 15, 15, 15, 12, 12, 12, 12, 15, 15, 15, 15, 15, 15, 15, 15, 16, 16, 16, 16, 17, 17, 17, 17, 18, 18, 18, 18 };
const float RD[19] = { 5.1, 5.1, 5.1, 6.5, 5.1, 5.1, 5.1, 6.5, 2.3, 5.1, 5.1, 4.9, 6.3, 5.1, 6.5, 6.5, 6.5, 5.7, 5.1 };
float h11(float x) { return fract(sin(x * 12.9898) * 43758.5453); }
vec4 lmap(vec2 uv) { vec4 l = textureLod(lm, uv, 0.0); return vec4(textureLod(lc, uv, 0.0).rgb * (l.g * l.g * 3.0), l.a); }
// n: 벽 법선, v: 카메라->표면, bp: 칸 안 위치(0..1), size: 칸 크기 m, code: 방 그림 + 16*칸번호 + 64*(칸수-1)
vec3 glass(vec3 n, vec3 v, vec2 bp, vec2 size, int code, int tint, float sd, vec3 ind, float sun, bool far) {
	bool sp = tint >= 16; vec3 tc = TINT[tint & 15]; float nv = clamp(dot(n, -v), 0.0, 1.0);
	float f0 = 0.09 + 0.07 * float(min(tint & 15, 5)) * 0.5; float F = f0 + (1.0 - f0) * pow(1.0 - nv, 5.0);
	vec3 r = reflect(v, n + vec3(h11(sd + 3.0) - 0.5, h11(sd + 5.0) - 0.5, h11(sd + 7.0) - 0.5) * 0.012); float az = atan(r.x, -r.z); float hz = 0.10 + 0.17 * textureLod(noise, vec2(az * 0.35 + n.x * 0.3, 0.3 + n.z * 0.17), 2.0).r; vec3 e = env(r, 0.05);
	e = mix(vec3(0.17, 0.19, 0.15) * (0.6 + 0.8 * textureLod(noise, vec2(az * 1.7, r.y * 2.0), 1.0).g), e, smoothstep(hz - 0.03, hz + 0.05, r.y));
	vec3 sunin = ind * 0.8 + SUNL * max(dot(n, SUN), 0.0) * sun; vec3 c;
	if (sp) c = tc * 0.13 * (ind + SUNL * max(dot(n, SUN), 0.0) * sun);
	else {
		vec3 rt = normalize(cross(-n, vec3(0.0, 1.0, 0.0))); vec3 d = vec3(dot(v, rt), v.y, max(dot(v, -n), 0.03)); float nb = float((code >> 6) + 1), q = float((code >> 4) & 3); int kd = min(code & 15, 13); int nk = kd * 4 + (code >> 6); int rl = RL[nk]; bool one = nk % 4 == 0; if (one && (rl == 13 || rl == 0) && h11(sd + 17.0) > 0.5) rl = 1; vec3 S = vec3(size.x * nb, size.y * 0.78, RD[rl]);
		vec3 o = vec3((q + bp.x) * size.x, clamp(bp.y * size.y, 0.02, S.y - 0.02), 0.0); vec3 t3 = (step(vec3(0.0), d) * S - o) / (d + vec3(1e-4)); float t = min(min(t3.x, t3.y), t3.z); vec3 h = o + d * t; float k = 5.0 / (5.0 + h.z); vec2 uv = (h.xy / S.xy - 0.5) * k + 0.5;
		if (one && h11(sd + 21.0) > 0.5) uv.x = 1.0 - uv.x; vec3 a = texture(rm, vec3(uv.x, 1.0 - uv.y, float(rl))).rgb; a *= a; float lit = kd > 9 ? 1.6 : step(0.55, h11(sd + 11.0)), lp = smoothstep(0.55, 0.85, a.g) * (1.0 - smoothstep(0.05, 0.25, a.r - a.b));
		a *= 1.0 - 0.8 * lp * (1.0 - min(lit, 1.0)); c = a * (0.10 + 0.42 * exp(-h.z * 0.40) * (ind.g * 1.6 + 0.6 * sun)) + lit * (a * 0.16 + vec3(0.42, 0.41, 0.38) * lp);
		float bl = kd > 9 ? 0.0 : h11(sd + 1.0); float top = bl < 0.45 ? 0.0 : (bl - 0.45) * 1.15; float edge = 0.93 - top; if (bl > 0.90) edge = -1.0; float b = smoothstep(edge - 0.004, edge + 0.004, bp.y); float slat = 0.90 + 0.10 * sin(bp.y * size.y * 180.0) * (far ? 0.0 : 1.0); c = mix(c, vec3(0.62, 0.60, 0.55) * sunin * 0.42 * slat + 0.02, b * step(0.45, bl));
		c *= tc;
	}
	return c * (1.0 - F) + e * F * clamp(ind.g * 2.0, 0.25, 1.0) + SUNL * sun * F * pow(max(dot(r, SUN), 0.0), 1800.0) * 14.0;
}
vec3 stain(vec3 a, vec3 p, vec3 n, float down) {     // 빗물 자국 + 넓은 얼룩
	float u = dot(p.xz, vec2(-n.z, n.x)); float s = texture(noise, vec2(u * 0.23, p.y * 0.016)).g; float g = texture(noise, vec2(u * 0.031, p.y * 0.043)).r; return a * (0.80 + 0.24 * g + 0.14 * s - 0.10 * down);
}
