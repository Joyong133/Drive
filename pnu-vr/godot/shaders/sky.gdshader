shader_type sky;
#include "tone.gdshaderinc"
uniform sampler2D tex : filter_linear, repeat_enable;
void sky() {
	float az = atan(EYEDIR.x, -EYEDIR.z) / TAU; float el = acos(clamp(EYEDIR.y, -1.0, 1.0)) / PI;
	vec3 c = textureLod(tex, vec2(az, min(el * 2048.0 / 1160.0, 0.999)), 0.0).rgb; c = c * c * 4.0 * 1.22; c = mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, 0.88); float h = clamp(1.0 - EYEDIR.y * 7.0, 0.0, 1.0);
	COLOR = tonemap(mix(c, HAZE, h * h * 0.55));
}
