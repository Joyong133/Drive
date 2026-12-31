shader_type spatial;
render_mode unshaded, depth_draw_never, cull_disabled, fog_disabled, depth_test_disabled;
// health bar. rows: 1 (monster) or 3 (player: health, wick, ward)
uniform float a = 1.0; uniform float a_lag = 1.0; uniform float b = 0.5; uniform float c = 1.0; uniform int rows = 1; uniform float alpha = 1.0; uniform float aspect = 8.0; uniform vec3 ca : source_color = vec3(0.95, 0.25, 0.18); uniform vec3 cb : source_color = vec3(1.0, 0.65, 0.2); uniform vec3 cc : source_color = vec3(0.45, 0.75, 1.0); uniform bool bill = true;
void vertex() { if (bill) { mat4 m = MODEL_MATRIX; MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * length(m[0]), INV_VIEW_MATRIX[1] * length(m[1]), INV_VIEW_MATRIX[2], m[3]); } }
vec4 bar(vec2 uv, float asp, float v, float lag, vec3 col) {
	float h = 0.5; vec2 p = vec2(uv.x * asp, uv.y) - vec2(asp * 0.5, 0.5); vec2 q = abs(p) - vec2(asp * 0.5 - h, 0.0); float d = length(max(q, 0.0)) - h; float in_ = smoothstep(0.02, -0.06, d + 0.20); float fr = smoothstep(0.0, -0.05, d);
	float x = (uv.x * asp - 0.2) / (asp - 0.4); vec3 c0 = mix(vec3(0.02, 0.02, 0.04), vec3(0.9, 0.8, 0.6) * 0.35, fr - in_ < 0.5 ? 0.0 : 1.0); vec3 f = x < v ? col * (0.75 + 0.45 * uv.y * uv.y + 0.25 * smoothstep(0.03, 0.0, v - x)) : (x < lag ? vec3(1.0, 0.9, 0.75) : vec3(0.05, 0.05, 0.08)); return vec4(mix(c0, f, in_), fr * (0.65 + 0.35 * in_));
}
void fragment() {
	vec4 o; vec2 u = vec2(UV.x, 1.0 - UV.y);
	if (rows == 1) o = bar(u, aspect, a, a_lag, ca);
	else { if (u.y > 0.52) o = bar(vec2(u.x, (u.y - 0.52) / 0.48), aspect / 0.48, a, a_lag, ca); else if (u.y > 0.24 && u.y < 0.48 && u.x < 0.86) o = bar(vec2(u.x / 0.86, (u.y - 0.24) / 0.24), aspect * 0.86 / 0.24, b, b, cb); else if (u.y < 0.20 && u.x < 0.72) o = bar(vec2(u.x / 0.72, u.y / 0.20), aspect * 0.72 / 0.20, c, c, cc); else o = vec4(0.0); }
	ALBEDO = o.rgb; ALPHA = o.a * alpha;
}
