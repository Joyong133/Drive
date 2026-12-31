shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled;
uniform vec3 col : source_color = vec3(1.0, 0.45, 0.1); uniform float k = 0.0;
float h2(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void fragment() { float f = clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0); float n = n2(vec2(UV.x * 10.0, UV.y * 4.0 + TIME * 5.0)); float y = 1.0 - UV.y; float a = smoothstep(1.0, 0.1, y + n * 0.5) * (1.0 - k) * f; ALBEDO = (col * a * 1.8 + vec3(1.0, 0.9, 0.7) * pow(a, 4.0)); ALPHA = 1.0; }
