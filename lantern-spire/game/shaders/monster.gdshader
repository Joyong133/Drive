shader_type spatial;
render_mode blend_mix, depth_draw_opaque, cull_back;
uniform sampler2D t_albedo : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t_normal : hint_normal, filter_linear_mipmap, repeat_disable;
uniform sampler2D t_orm : filter_linear_mipmap, repeat_disable;
uniform sampler2D t_emis : source_color, hint_default_black, filter_linear_mipmap, repeat_disable;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 emis_tint : source_color = vec3(1.0);
uniform float tint_amt = 0.0;
uniform float emis_mul = 2.2;
uniform vec3 rim_col : source_color = vec3(0.55, 0.7, 1.0);
uniform float rim = 0.35;
uniform float flash = 0.0;       // hit flash
uniform vec3 flash_col : source_color = vec3(1.0, 0.85, 0.6);
uniform float dissolve = 0.0;    // 0 solid .. 1 gone (burns away into embers)
uniform float charge = 0.0;      // attack telegraph glow
varying vec3 mpos; varying vec3 wpos; global uniform vec4 g_hand; uniform float fill = 0.22; uniform float far = 1.0;
float h31(vec3 p) { p = fract(p * vec3(127.1, 311.7, 74.7)); p += dot(p, p.yzx + 19.19); return fract((p.x + p.y) * p.z); }
float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + vec3(1,1,1)), f.x), f.y), f.z); }
void vertex() { mpos = VERTEX; wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 a = texture(t_albedo, UV); vec3 orm = texture(t_orm, UV).rgb;
	vec3 c = a.rgb; float l = dot(c, vec3(0.3, 0.59, 0.11));
	c = mix(c, tint * (l * 1.6 + 0.02), tint_amt);
	vec3 e = texture(t_emis, UV).rgb * emis_tint * emis_mul * (1.0 + charge * 2.5);
	if (dissolve > 0.0) {
		float n = n3(mpos * 9.0) * 0.65 + n3(mpos * 27.0) * 0.35;
		float d = n - dissolve * 1.08 + 0.04;
		if (d < 0.0) discard;
		e += mix(vec3(3.5, 1.1, 0.18), vec3(0.0), smoothstep(0.0, 0.10, d));
		c *= smoothstep(0.0, 0.22, d);
	}
	ALBEDO = c; NORMAL_MAP = texture(t_normal, UV).rgb; NORMAL_MAP_DEPTH = 1.0;
	AO = orm.r; AO_LIGHT_AFFECT = 0.35; ROUGHNESS = orm.g; METALLIC = orm.b; SPECULAR = 0.45;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	// the player's lantern: a warm half-lambert light, so creatures always read against a dark floor
	vec3 to = (VIEW_MATRIX * vec4(g_hand.xyz, 1.0)).xyz - VERTEX; float hd = clamp(1.0 - length(to) / max(g_hand.w * far, 0.01), 0.0, 1.0); float hl = dot(NORMAL, normalize(to)) * 0.5 + 0.5; vec3 lamp = (c + 0.018) * (1.0 - 0.5 * orm.b) * orm.r * (vec3(1.0, 0.74, 0.46) * hd * hl * hl * 1.6 + fill * (0.72 + 0.28 * hl));
	EMISSION = e + lamp + rim_col * f * rim * orm.r + flash_col * flash * (0.10 + 0.55 * f) + emis_tint * vec3(1.0, 0.35, 0.1) * charge * f * 0.7;
}
