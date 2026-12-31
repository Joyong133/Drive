shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled;
uniform vec3 col : source_color = vec3(1.0, 0.6, 0.25); uniform float power = 1.0;
void fragment() { float a = COLOR.a * (0.15 + pow(UV.y, 2.2) * 1.1); ALBEDO = mix(col, vec3(1.0), smoothstep(0.85, 1.0, UV.y) * 0.7) * a * power; ALPHA = 1.0; }
