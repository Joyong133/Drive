shader_type spatial;
render_mode unshaded, depth_draw_never, depth_test_disabled, cull_front, fog_disabled;
// comfort tunnel, hurt flash and fade, drawn on a sphere around the head so both eyes agree
uniform float vig = 0.0; uniform float hurt = 0.0; uniform float fade = 1.0; uniform vec3 tint : source_color = vec3(0.7, 0.05, 0.03); uniform vec3 fade_col : source_color = vec3(0.0);
varying vec3 d;
void vertex() { d = VERTEX; }
void fragment() {
	float a = acos(clamp(-normalize(d).z, -1.0, 1.0)); float v = smoothstep(mix(1.6, 0.52, vig), mix(1.9, 0.86, vig), a) * step(0.01, vig); float h = smoothstep(0.35, 1.05, a) * hurt; vec3 c = mix(vec3(0.0), tint, h / max(0.001, h + v)); float al = max(v, h * 0.75); ALBEDO = mix(c, fade_col, fade); ALPHA = clamp(max(al, fade), 0.0, 1.0);
}
