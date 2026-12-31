shader_type spatial;
#include "relight.gdshaderinc"
uniform vec3 deep : source_color = vec3(0.10, 0.25, 0.4);
uniform float glow = 0.25; uniform float rough = 0.12;
varying vec3 wp; varying vec3 op;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; op = VERTEX; }
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5); vec3 add;
	vec3 r = refract(-VIEW, NORMAL, 0.72); vec3 q = op * 3.1 + (INV_VIEW_MATRIX * vec4(r, 0.0)).xyz * 1.6;
	float v = sin(q.x * 2.1 + sin(q.y * 1.7)) * sin(q.y * 2.3 + sin(q.z * 1.9)) * sin(q.z * 2.0 + q.x); v = smoothstep(0.05, 0.75, abs(v));
	vec3 c = mix(deep, COLOR.rgb * 0.5, 0.25 + 0.55 * v); ALBEDO = relight(c, wp, add) * COLOR.a;
	float k = lit_at(wp); EMISSION = COLOR.rgb * (f * 0.45 + v * glow * 0.5 + glow * 0.12) * mix(0.55, 1.0, k) + add * 0.4;
	ROUGHNESS = rough; METALLIC = 0.0; SPECULAR = 0.8;
}
