#include "tone.gdshaderinc"
uniform sampler2D env_tex : filter_linear_mipmap, repeat_disable;
vec3 haze(vec3 c, vec3 vdir, float dist) {   // vdir: 카메라->표면(월드)
	float f = 1.0 - exp(-dist * 0.00028); float s = max(dot(vdir, SUN), 0.0); s *= s;
	return mix(c, HAZE + vec3(0.22, 0.17, 0.10) * s * s, f);
}
vec3 bump(vec3 N, vec3 p, vec2 uv, vec2 nxy) {   // 접선 없이 노멀맵 적용(화면 미분)
	vec3 a = dFdx(p), b = dFdy(p); vec2 c = dFdx(uv), d = dFdy(uv); vec3 q = cross(b, N), r = cross(N, a);
	vec3 T = q * c.x + r * d.x, B = q * c.y + r * d.y; float m = max(dot(T, T), dot(B, B)); if (m < 2e-17) return N; float k = inversesqrt(m) * sign(dot(cross(a, b), N));          // UV 가 한 점이면(m = 0) 요철 없음
	return normalize(T * (nxy.x * k) + B * (nxy.y * k) + N);
}
vec2 oct(vec3 d) { d /= abs(d.x) + abs(d.y) + abs(d.z); vec2 e = vec2(d.x, -d.z); if (d.y < 0.0) e = (1.0 - abs(e.yx)) * vec2(e.x < 0.0 ? -1.0 : 1.0, e.y < 0.0 ? -1.0 : 1.0); return e * 0.5 + 0.5; }
vec3 env(vec3 r, float rough) { float m = rough * 5.0; float t = exp2(m) / 256.0; vec3 c = textureLod(env_tex, clamp(oct(r), vec2(t), vec2(1.0 - t)), m).rgb; return c * c * 4.0; }
vec2 envbrdf(float rough, float nv) { vec4 r = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04); float a = min(r.x * r.x, exp2(-9.28 * nv)) * r.x + r.y; return vec2(-1.04, 1.04) * a + r.zw; }
float sunspec(vec3 n, vec3 v, float rough) { vec3 h = normalize(v + SUN); float a = rough * rough; float a2 = a * a; float nh = max(dot(n, h), 0.0); float lh = max(dot(SUN, h), 0.0); float d = nh * nh * (a2 - 1.0) + 1.0; return min(a2 / (d * d * max(0.1, lh * lh) * (rough * 4.0 + 2.0)), 24.0); }
// 야외 표면 하나. v: 표면->카메라. ind: 간접광, sun: 해 보임 정도, occ: 반사 가림
vec3 lit(vec3 alb, float metal, float rough, vec3 n, vec3 v, vec3 ind, float sun, float occ) {
	float nl = max(dot(n, SUN), 0.0) * sun; vec3 f0 = mix(vec3(0.04), alb, metal); vec2 e = envbrdf(rough, max(dot(n, v), 0.0));
	vec3 sp = f0 * e.x + e.y; return alb * (1.0 - metal) * (ind + SUNL * nl) + sp * env(reflect(-v, n), rough) * occ + f0 * SUNL * (nl * sunspec(n, v, rough));
}
