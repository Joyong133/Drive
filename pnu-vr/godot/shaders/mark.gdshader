shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled, blend_mix, depth_draw_never, world_vertex_coords;
// 노면 표시: 바닥에 붙은 얇은 면. 깊이 싸움을 막으려고 카메라 쪽으로 조금 당긴다.
#include "common.gdshaderinc"
uniform sampler2DArray od : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D lm : filter_linear_mipmap, repeat_disable;
uniform sampler2D lc : filter_linear_mipmap, repeat_disable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
global uniform sampler2D g_pal : filter_nearest, repeat_disable;
varying vec3 wp; varying vec3 wn; varying flat vec3 tint; varying flat ivec2 lf;
void vertex() {
	wp = VERTEX; wn = NORMAL; lf = ivec2(floor(COLOR.rg * 255.0 + 0.5)); tint = texelFetch(g_pal, ivec2(int(COLOR.a * 255.0 + 0.5), 0), 0).rgb * 2.0; vec3 d = CAMERA_POSITION_WORLD - VERTEX; float l = length(d); VERTEX += d / l * min(l * 0.0035, 0.5);
}
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn); vec3 a; float al = 1.0;
	vec4 m = texture(noise, wp.xz * 0.37), m2 = texture(noise, wp.xz * 0.061); float wear = smoothstep(0.16, 0.42, m.r * 0.6 + m2.g * 0.55) * 0.35 + 0.65 * smoothstep(0.02, 0.3, m.g + m2.r * 0.4);
	if (lf.x < 100) a = tint * 0.52;
	else {
		vec3 c = texture(od, vec3(UV.x, 1.0 - UV.y, float(lf.x - 100))).rgb; a = c * c;
		if (lf.y == 1) { float l = max(c.r, c.g); al = smoothstep(0.25, 0.6, l); a = a / max(l * l, 0.1) * 0.55; }
		else if (lf.y == 2) { vec2 q = (vec2(UV.x * 1024.0 - 896.0, mod((1.0 - UV.y) * 1024.0 - 512.0, 256.0) - 128.0)) / 119.0; al = 1.0 - smoothstep(0.96, 1.0, length(q)); wear = 1.0; }
		else wear = 0.93;
	}
	vec2 gu = vec2((wp.x + 560.0) / 1120.0, (wp.z + 560.0) / 1000.0); vec4 L = texture(lm, gu); vec3 ind = L.g * L.g * 3.0 * texture(lc, gu).rgb; a *= 0.78 + 0.3 * m2.r;
	vec3 c = lit(a, 0.0, 0.62, N, -vd, ind, L.a, clamp(ind.g * 1.4, 0.0, 0.7)); ALBEDO = tonemap(haze(c, vd, dist)); ALPHA = al * wear;
}
