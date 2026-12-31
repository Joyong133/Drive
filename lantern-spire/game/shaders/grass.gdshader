shader_type spatial;
render_mode cull_disabled, specular_disabled;
#include "relight.gdshaderinc"
uniform vec3 a : source_color; uniform vec3 b : source_color; uniform float glow = 0.0; uniform float tall = 1.0;
global uniform vec4 g_feet;
varying vec3 wp; varying vec4 cc;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float k = UV.y; float w = sin(TIME * 1.6 + o.x * 0.35 + o.z * 0.28) * 0.5 + sin(TIME * 2.9 + o.x * 0.9) * 0.2;
	vec3 v = (MODEL_MATRIX * vec4(VERTEX * vec3(1.0, tall, 1.0), 1.0)).xyz; v.x += w * 0.16 * k * k; v.z += w * 0.09 * k * k; vec2 d = v.xz - g_feet.xz; float l = length(d); v.xz += d / max(l, 0.05) * smoothstep(1.0, 0.0, l) * 0.35 * k; v.y -= smoothstep(1.0, 0.0, l) * 0.18 * k;
	wp = v; VERTEX = (inverse(MODEL_MATRIX) * vec4(v, 1.0)).xyz; NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.75)); cc = vec4(k, INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.y, 0.0);
}
void fragment() {
	vec3 add; vec3 c = mix(a, b, cc.x * 0.75 + cc.y * 0.35 - 0.1) * (0.30 + 0.85 * cc.x) * mix(0.55, 1.0, cc.z); ALBEDO = relight(c, wp, add); EMISSION = add * 0.6 + b * glow * cc.x * cc.x * step(0.7, cc.y) * 1.6; ROUGHNESS = 1.0; if (!FRONT_FACING) NORMAL = -NORMAL;
}
