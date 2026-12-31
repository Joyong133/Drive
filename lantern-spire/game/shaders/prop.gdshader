shader_type spatial;
render_mode cull_back;
#include "relight.gdshaderinc"
uniform sampler2D t_a : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D t_n : hint_normal, filter_linear_mipmap, repeat_enable;
uniform float metal = 0.0; uniform float rough = 0.86; uniform float nrm = 1.0; uniform float uvs = 1.0; uniform float sway = 0.0; uniform float gain = 1.0; uniform float sat = 1.0;
uniform vec3 tint : source_color = vec3(1.0);
varying vec3 wp;
void vertex() {
	if (sway > 0.0) { vec3 o = MODEL_MATRIX[3].xyz; float k = sway * clamp(VERTEX.y * 0.6, 0.0, 3.0); VERTEX.x += sin(TIME * 1.3 + o.x + VERTEX.y * 0.8) * 0.05 * k; VERTEX.z += cos(TIME * 1.1 + o.z + VERTEX.x) * 0.04 * k; }
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	vec4 a = texture(t_a, UV * uvs); vec3 add;
	float l = dot(a.rgb, vec3(0.3, 0.59, 0.11)); vec3 c = min(mix(vec3(l), a.rgb, sat) * gain, vec3(1.4)) * COLOR.rgb * tint; ALBEDO = relight(c, wp, add); EMISSION = add * (1.0 - metal * 0.5);
	NORMAL_MAP = texture(t_n, UV * uvs).rgb; NORMAL_MAP_DEPTH = nrm;
	ROUGHNESS = clamp(rough + (0.4 - a.g) * 0.35, 0.1, 1.0); METALLIC = metal; SPECULAR = 0.4; AO = COLOR.a; AO_LIGHT_AFFECT = 0.25;
}
