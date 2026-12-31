shader_type spatial;
// emissive surfaces. kind 0 = always on, 1 = lamp (dark until the floor is relit)
#include "relight.gdshaderinc"
uniform vec3 col : source_color = vec3(1.0, 0.6, 0.2); uniform float energy = 2.0; uniform float lamp = 0.0; uniform float power = 1.0;
varying vec3 wp; varying vec3 op;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; op = VERTEX; }
void fragment() {
	float k = mix(1.0, max(lit_at(wp), power - 1.0), lamp); float n = sin(op.x * 2.3 + TIME * 1.1 + wp.x) * sin(op.y * 2.9 - TIME * 1.5) * sin(op.z * 2.1 + TIME * 0.9); float f = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = mix(vec3(0.05, 0.06, 0.08), col * 0.3, k); ROUGHNESS = 0.25; SPECULAR = 0.6;
	EMISSION = (col * (0.55 + 0.45 * f + 0.25 * n) + vec3(1.0, 0.85, 0.6) * pow(f, 4.0) * 0.18) * energy * 0.55 * k * mix(0.6 + 0.4 * f, 1.0, 0.5) + col * 0.03;
}
