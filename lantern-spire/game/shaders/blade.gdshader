shader_type spatial;
render_mode cull_disabled;
// COLOR: r fuller, g length, b edge
uniform vec3 steel : source_color = vec3(0.6); uniform vec3 core : source_color = vec3(1.0, 0.5, 0.1); uniform vec3 edge : source_color = vec3(0.95);
uniform float core_e = 1.2; uniform int pat = 0; uniform float rough = 0.24; uniform float metal = 0.95;
uniform float charge = 0.0; uniform vec3 charge_col : source_color = vec3(1.0, 0.6, 0.2); uniform float dissolve = 0.0; uniform float flash = 0.0; uniform vec3 flash_col : source_color = vec3(1.0);
varying vec3 op;
float h2(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() { op = VERTEX; }
void fragment() {
	vec2 u = UV; float n = n2(vec2(u.x * 14.0, u.y * 6.0)); vec3 c = steel; float r = rough; vec3 e = vec3(0.0); float m = metal;
	if (pat == 0) { float w = sin((u.y * 22.0 + n * 3.2 + sin(u.x * 9.0) * 1.2)) * 0.5 + 0.5; c *= mix(0.82, 1.08, w); r += w * 0.08; }              // folded steel
	else if (pat == 1) { float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0); c = mix(c * 0.45, vec3(1.0), f * 0.6); e += steel * (0.10 + 0.35 * f + 0.25 * smoothstep(0.55, 0.9, n2(op.xy * 26.0 + VIEW.xy * 2.0))); m = 0.15; r = 0.08; }   // crystal, ice, glass
	else if (pat == 2) { vec2 q = vec2(u.x * 5.0, u.y * 9.0); q.x += 0.5 * mod(floor(q.y), 2.0); vec2 f = fract(q) - vec2(0.5, 0.0); float s = length(f * vec2(1.0, 0.8)); c *= mix(0.35, 1.25, smoothstep(0.75, 0.2, s)); r += 0.2; }        // scales
	else if (pat == 3) { vec2 q = op.xy * 95.0; float s = step(0.955, h2(floor(q))) * smoothstep(0.5, 0.05, length(fract(q) - 0.5)); e += vec3(0.8, 0.88, 1.0) * s * (0.8 + 0.6 * sin(TIME * 3.0 + h2(floor(q) + 3.0) * 40.0)); c = mix(c, c * vec3(0.6, 0.7, 1.7), n); }      // stars
	else if (pat == 4) { c *= mix(0.75, 1.15, n2(vec2(u.x * 60.0, u.y * 1.4))); }                                           // brushed
	float ed = smoothstep(0.45, 0.98, COLOR.b); c = mix(c, edge, ed * 0.85); r = mix(r, 0.10, ed);
	float pulse = 0.75 + 0.25 * sin(u.y * 5.0 - TIME * 3.2); e += core * COLOR.r * core_e * pulse;
	float f2 = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.0); float sweep = smoothstep(0.0, 0.12, charge * 1.12 - COLOR.g); e += charge_col * charge * sweep * (0.35 + 1.4 * ed + f2 + COLOR.r * 1.2) * (0.85 + 0.15 * sin(TIME * 31.0));
	ALBEDO = c * (1.0 - COLOR.r * 0.7); METALLIC = m; ROUGHNESS = clamp(r, 0.05, 1.0); SPECULAR = 0.6; EMISSION = e + flash_col * flash * 1.5; if (!FRONT_FACING) NORMAL = -NORMAL;
}
