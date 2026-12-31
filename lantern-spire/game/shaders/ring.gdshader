shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled;
// ground marks. mode 0: expanding ring (k = age). mode 1: danger circle that fills up (k = progress)
uniform vec3 col : source_color = vec3(1.0, 0.5, 0.2); uniform int mode = 0; uniform float k = 0.0; uniform float alpha = 1.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float a = 0.0; float an = atan(p.y, p.x);
	if (mode == 0) { a = smoothstep(0.55, 0.92, r) * smoothstep(1.0, 0.95, r) * (1.0 - k); }
	else { float edge = smoothstep(0.88, 0.94, r) * smoothstep(1.0, 0.97, r); float fill = smoothstep(k + 0.02, k - 0.06, r) * (0.25 + 0.35 * r); float t = smoothstep(0.80, 0.84, r) * smoothstep(0.90, 0.87, r) * step(0.5, fract(an * 3.1831 + TIME * 0.6)); a = (edge * 1.1 + fill * 0.8 + t * 0.7) * smoothstep(0.0, 0.08, k) * alpha; }
	ALBEDO = col * a * 1.6; ALPHA = 1.0;
}
