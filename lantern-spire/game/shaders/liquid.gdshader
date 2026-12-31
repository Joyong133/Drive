shader_type spatial;
render_mode cull_disabled;
#include "relight.gdshaderinc"
uniform int kind = 0;  // 0 water 1 cloud sea 2 lava 3 glowing pond
uniform vec3 a : source_color; uniform vec3 b : source_color; uniform sampler2D t_n : hint_normal, filter_linear_mipmap, repeat_enable; uniform sampler2D t_noise : filter_linear_mipmap, repeat_enable;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec2 p = wp.xz; float t = TIME; vec3 add;
	if (kind == 2) {
		vec2 q = p * 0.07; vec2 w = vec2(texture(t_noise, q * 0.6 + t * 0.006).r, texture(t_noise, q * 0.6 + 0.37 - t * 0.005).r); float n = texture(t_noise, q + w * 0.55 + vec2(t * 0.008, 0.0)).r; float n2 = texture(t_noise, q * 3.1 - w * 0.4).r;
		float crust = smoothstep(0.42, 0.62, n * 0.75 + n2 * 0.3); ALBEDO = mix(vec3(0.5, 0.12, 0.02), vec3(0.035, 0.026, 0.024), crust);
		float h = 1.0 - crust; EMISSION = (vec3(1.0, 0.30, 0.04) * h * 2.1 + vec3(1.0, 0.75, 0.25) * pow(h, 5.0) * 1.8) * mix(0.75, 1.0, lit_at(wp)); ROUGHNESS = 0.8;
	} else if (kind == 1) {
		vec2 q = p * 0.011; float n = texture(t_noise, q + t * 0.0014).r * 0.6 + texture(t_noise, q * 2.7 - t * 0.0022).r * 0.4; n = smoothstep(0.25, 0.8, n); vec3 c = mix(a, b, n); ALBEDO = relight(c, wp, add); EMISSION = ALBEDO * 0.25; ROUGHNESS = 1.0; SPECULAR = 0.0;
	} else {
		vec3 n = texture(t_n, p * 0.11 + vec2(t * 0.012, t * 0.009)).rgb + texture(t_n, p * 0.17 - vec2(t * 0.010, -t * 0.013)).rgb; vec2 d = (n.xy - 1.0) * 0.35;
		NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(d.x, 1.0, d.y)), 0.0)).xyz); float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
		float ca = pow(1.0 - abs(texture(t_noise, p * 0.13 + d * 0.3 + t * 0.01).r * 2.0 - 1.0), 6.0); ALBEDO = relight(mix(a, b, f), wp, add); ROUGHNESS = 0.08; SPECULAR = 0.7; METALLIC = 0.1;
		EMISSION = (kind == 3 ? b * (0.35 + ca * 1.3) : b * ca * 0.30) * mix(0.6, 1.0, lit_at(wp)) + add * 0.3;
	}
}
