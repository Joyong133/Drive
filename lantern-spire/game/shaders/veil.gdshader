shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled;
// the dark curtain that closes a guardian's gate; also the lantern ward (kind 1)
uniform vec3 col : source_color = vec3(0.35, 0.25, 0.7); uniform float open = 0.0; uniform int kind = 0; uniform float pulse = 0.0;
float h2(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 u = UV;
	if (kind == 0) { float n = n2(vec2(u.x * 5.0, u.y * 3.0 + TIME * 0.35) + n2(u * 6.0 - TIME * 0.2) * 1.4); float e = smoothstep(0.0, 0.16, u.x) * smoothstep(1.0, 0.84, u.x) * smoothstep(0.0, 0.12, u.y); float a = smoothstep(open * 1.3 - 0.25, open * 1.3 + 0.05, n) * e; ALBEDO = mix(vec3(0.01, 0.01, 0.03), col, pow(n, 3.0) * 1.5) + col * smoothstep(0.62, 0.72, n) * 0.8; ALPHA = a * 0.92; }
	else { vec2 p = u * 2.0 - 1.0; float r = length(p); float hexa = abs(sin(p.x * 14.0 + p.y * 8.0) * sin(p.y * 16.0) * sin(p.x * 14.0 - p.y * 8.0)); float a = smoothstep(0.80, 0.97, r) * smoothstep(1.0, 0.985, r) + (0.10 + 0.22 * hexa) * smoothstep(1.0, 0.9, r) * (0.7 + 0.3 * sin(TIME * 5.0 - r * 9.0)); ALBEDO = mix(col, vec3(1.0), pulse * 0.7) * (1.0 + pulse * 2.0); ALPHA = clamp(a * (0.75 + pulse), 0.0, 1.0) * (1.0 - open); }
}
