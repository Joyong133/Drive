shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, blend_mix, depth_draw_never;
// 유리문: 비침 + 반사. INSTANCE_CUSTOM.x = 1 이면 바깥문(멀면 불투명한 어두운 유리)
#include "common.gdshaderinc"
varying vec3 wp; varying vec3 wn; varying flat float ext;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); ext = INSTANCE_CUSTOM.x; }
void fragment() {
	vec3 v = wp - CAMERA_POSITION_WORLD; float d = length(v); v /= d; vec3 n = normalize(wn); if (dot(n, v) > 0.0) n = -n; float nv = clamp(dot(n, -v), 0.0, 1.0); float F = 0.05 + 0.95 * pow(1.0 - nv, 5.0); vec3 r = reflect(v, n);
	vec3 e = ext > 0.5 ? env(r, 0.05) : vec3(0.10, 0.11, 0.12); if (ext > 0.5) e = mix(vec3(0.12, 0.13, 0.11), e, smoothstep(0.05, 0.25, r.y));
	float a = clamp(F * 1.2 + 0.10, 0.0, 1.0); vec3 c = mix(vec3(0.03, 0.04, 0.04), e, F / a); if (ext > 0.5) { float k = smoothstep(16.0, 21.0, d); c = mix(c, vec3(0.03, 0.035, 0.035) + e * F, k); a = mix(a, 1.0, k); }
	ALBEDO = tonemap(c); ALPHA = a;
}
