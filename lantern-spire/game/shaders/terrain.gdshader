shader_type spatial;
#include "relight.gdshaderinc"
uniform sampler2D g_a : source_color, filter_linear_mipmap, repeat_enable; uniform sampler2D g_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D p_a : source_color, filter_linear_mipmap, repeat_enable; uniform sampler2D p_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D w_a : source_color, filter_linear_mipmap, repeat_enable; uniform sampler2D w_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform sampler2D t_light : filter_linear, repeat_disable;
uniform sampler2D t_glow : filter_linear, repeat_disable; uniform vec3 gcol;
uniform vec4 l_map;   // xz origin, 1/size
uniform vec3 g_t; uniform vec3 p_t; uniform vec3 w_t;   // linear tint * texture gain
uniform vec3 sat = vec3(0.7); uniform vec3 scl = vec3(0.30, 0.34, 0.26); uniform vec3 rgh = vec3(0.92, 0.8, 0.9);
uniform float wet = 0.0; uniform float sunk = 0.0;
varying vec3 wp; varying vec3 wn; varying float sunv;
vec3 tone(vec3 c, vec3 t, float s) { return min(mix(vec3(dot(c, vec3(0.3, 0.59, 0.11))), c, s) * t, vec3(1.3)); }
void vertex() { wp = VERTEX; wn = NORMAL; TANGENT = vec3(1.0, 0.0, 0.0); BINORMAL = vec3(0.0, 0.0, -1.0); }
void fragment() {
	vec3 n = normalize(wn); float up = smoothstep(0.52, 0.80, n.y); vec3 li = texture(t_light, (wp.xz - l_map.xy) * l_map.zw).rgb;
	float macro = 0.80 + 0.40 * texture(g_a, wp.xz * 0.031).g / max(0.05, textureLod(g_a, vec2(0.5), 9.0).g) * 0.5;
	vec3 c = vec3(0.0); vec3 nn = vec3(0.0); float r = 0.0;
	if (up > 0.01) {
		vec2 u = wp.xz * scl.x; vec3 a = texture(g_a, u).rgb; vec3 b = texture(g_n, u).rgb * 2.0 - 1.0; float k = li.b;
		vec3 q = tone(a, g_t, sat.x); r = rgh.x;
		if (k > 0.02) { vec2 v = wp.xz * scl.y; vec3 a2 = texture(p_a, v).rgb; float e = smoothstep(0.25, 0.75, k + (a2.g * p_t.g - 0.4) * 0.35); q = mix(q, tone(a2, p_t, sat.y), e); b = mix(b, texture(p_n, v).rgb * 2.0 - 1.0, e); r = mix(r, rgh.y, e); }
		c += q * up; nn += vec3(b.x, 0.0, -b.y) * up * vec3(1.0, 1.0, 1.0);
	}
	if (up < 0.99) {
		float s = 1.0 - up; float ax = smoothstep(0.35, 0.65, abs(n.x) / (abs(n.x) + abs(n.z) + 0.001)); vec3 q = vec3(0.0); vec3 b = vec3(0.0);
		if (ax < 0.98) { vec2 v = vec2(wp.x, -wp.y) * scl.z; q += texture(w_a, v).rgb * (1.0 - ax); vec3 m = texture(w_n, v).rgb * 2.0 - 1.0; b += vec3(m.x, m.y, 0.0) * (1.0 - ax); }
		if (ax > 0.02) { vec2 v = vec2(wp.z, -wp.y) * scl.z; q += texture(w_a, v).rgb * ax; vec3 m = texture(w_n, v).rgb * 2.0 - 1.0; b += vec3(0.0, m.y, m.x) * ax; }
		c += tone(q, w_t, sat.z) * s; nn += b * s; r += rgh.z * s;
	}
	float inw = (1.0 - COLOR.b) * up; float ao = mix(COLOR.r, li.g * 0.75 + 0.25 * COLOR.r, inw); sunv = mix(COLOR.g, li.r, inw);
	vec3 add; ALBEDO = relight(c * mix(1.0, macro, 0.65) * (0.45 + 0.55 * ao), wp, add); vec3 gl = texture(t_glow, (wp.xz - l_map.xy) * l_map.zw).rgb; float k2 = lit_at(wp);
	vec3 gw = vec3(1.0, 0.58, 0.24) * (gl.r * gl.r * k2 + gl.g * gl.g * 0.8) + gcol * gl.b * gl.b * 0.8; EMISSION = add * 0.7 + c * gw * (0.6 + 0.4 * ao) * 1.7;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + nn * 0.75), 0.0)).xyz);
	ROUGHNESS = clamp(r - wet * up * 0.55, 0.08, 1.0); SPECULAR = 0.35 + wet * 0.3; AO = ao;
}
void light() {
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0); float at = ATTENUATION * (LIGHT_IS_DIRECTIONAL ? sunv : 1.0);
	DIFFUSE_LIGHT += LIGHT_COLOR * at * nl / PI;
	if (ROUGHNESS < 0.6) { vec3 h = normalize(VIEW + LIGHT); SPECULAR_LIGHT += LIGHT_COLOR * at * nl * pow(clamp(dot(NORMAL, h), 0.0, 1.0), mix(180.0, 12.0, ROUGHNESS)) * (1.0 - ROUGHNESS) * 0.8; }
}
