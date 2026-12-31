// The heart of the game: an unlit floor is cold and drained of colour; when its great lantern is
// rekindled a wave of warmth sweeps outwards from g_wave.xyz with radius g_wave.w.
global uniform float g_lit;
global uniform vec4 g_wave;
global uniform vec4 g_hand;   // player's hand lantern: xyz, w = radius
float lit_at(vec3 wp) {
	float d = distance(wp, g_wave.xyz);
	return max(g_lit, 1.0 - smoothstep(g_wave.w - 7.0, g_wave.w, d));
}
vec3 relight(vec3 c, vec3 wp, out vec3 add) {
	float k = lit_at(wp); float l = dot(c, vec3(0.3, 0.59, 0.11));
	float h = clamp(1.0 - distance(wp, g_hand.xyz) / max(g_hand.w, 0.01), 0.0, 1.0); h *= h;
	vec3 cold = mix(vec3(l), c, 0.42) * vec3(0.62, 0.74, 0.98);
	float d = distance(wp, g_wave.xyz) - g_wave.w; float ring = exp(-d * d * 0.12) * step(0.01, g_wave.w) * (1.0 - g_lit);
	add = vec3(1.0, 0.55, 0.18) * ring * (0.25 + l) * 1.6 + c * vec3(1.0, 0.62, 0.30) * h * 0.9;
	return mix(cold, c * vec3(1.06, 1.0, 0.94), max(k, h * 0.8));
}
