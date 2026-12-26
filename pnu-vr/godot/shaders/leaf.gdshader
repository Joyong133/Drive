shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, cull_disabled, alpha_to_coverage;
#include "common.gdshaderinc"
uniform sampler2DArray leaf : filter_linear_mipmap, repeat_disable;
varying vec3 wp; varying vec3 wn; varying flat float la; varying float ao; varying flat vec4 ic;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float t = TIME * 1.1 + o.x * 0.11 + o.z * 0.07; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	w += vec3(sin(t + w.y * 0.35) * 0.045, sin(t * 2.7 + w.x * 1.9) * 0.012, cos(t * 0.8 + w.z * 0.4) * 0.035) * COLOR.b; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz;
	wp = w; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); la = floor(COLOR.r * 255.0 + 0.5); ao = COLOR.g; ic = INSTANCE_CUSTOM;
}
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec4 c = texture(leaf, vec3(UV.x, 1.0 - UV.y, la)); vec3 a = c.rgb * c.rgb; vec3 N = normalize(wn);
	float hu = fract(ic.w * 7.31); a *= mix(vec3(0.84, 0.93, 0.92), vec3(1.14, 1.05, 0.96), hu); float nl = dot(N, SUN); float sun = ic.x * smoothstep(0.25, 0.85, ao);
	float tr = pow(max(dot(vd, SUN), 0.0), 3.0) * 0.75 + 0.18; vec3 L = SKYL * (0.55 + 0.45 * N.y) * ao * ic.y * 1.25 + SUNL * sun * (max(nl * 0.8 + 0.2, 0.0) * 0.85); vec3 col = a * L + a * vec3(1.20, 1.30, 0.55) * SUNL * sun * tr * 0.44;
	vec3 h = normalize(SUN - vd); col += vec3(0.05) * SUNL * sun * pow(max(dot(N, h), 0.0), 12.0) + env(reflect(vd, N), 0.6) * 0.025 * ao * ic.y;
	ALBEDO = tonemap(haze(col, vd, dist)); ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = 0.35; ALPHA_ANTIALIASING_EDGE = 0.25; ALPHA_TEXTURE_COORDINATE = UV * 512.0;
}
