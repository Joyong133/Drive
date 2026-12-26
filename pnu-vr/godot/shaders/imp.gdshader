shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled, alpha_to_coverage;
// 먼 나무: 카메라를 보는 판. INSTANCE_CUSTOM = (해, 하늘, 폭 m, 종류 + 난수/100)
#include "common.gdshaderinc"
uniform sampler2DArray imp : filter_linear_mipmap, repeat_disable;
varying vec3 wp; varying vec3 rt; varying vec3 fw; varying flat vec4 ic;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 d = CAMERA_POSITION_WORLD - o; d.y = 0.0; d = normalize(d); vec3 r = vec3(d.z, 0.0, -d.x); ic = INSTANCE_CUSTOM; vec2 q = UV - vec2(0.5, 0.0);
	vec3 w = o + r * q.x * ic.z + vec3(0.0, UV.y * ic.z, 0.0); wp = w; rt = r; fw = d; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
}
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; float k = floor(ic.w); float rn = fract(ic.w); vec2 u = vec2(rn > 0.5 ? 1.0 - UV.x : UV.x, 1.0 - UV.y); vec4 c = texture(imp, vec3(u, k)); vec3 a = c.rgb * c.rgb;
	vec2 q = (UV - vec2(0.5, 0.55)) * vec2(2.1, 1.9); vec3 N = normalize(rt * q.x + vec3(0.0, q.y + 0.25, 0.0) + fw * sqrt(max(0.15, 1.0 - dot(q, q)))); a *= mix(vec3(0.84, 0.93, 0.92), vec3(1.14, 1.05, 0.96), fract(rn * 7.31));
	float tr = pow(max(dot(vd, SUN), 0.0), 3.0) * 0.5 + 0.12; float up = smoothstep(0.05, 0.6, UV.y); vec3 col = a * (SKYL * (0.55 + 0.45 * N.y) * ic.y * 1.3 + SUNL * ic.x * up * (max(dot(N, SUN) * 0.8 + 0.2, 0.0) * 0.95 + tr * 0.5));
	ALBEDO = tonemap(haze(col, vd, dist)); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = 0.35; ALPHA_ANTIALIASING_EDGE = 0.25; ALPHA_TEXTURE_COORDINATE = UV * 256.0;
}
