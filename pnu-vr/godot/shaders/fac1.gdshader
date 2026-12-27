shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// LOD1: 칸마다 구운 텍스처
#include "common.gdshaderinc"
#include "fac_core.gdshaderinc"
uniform sampler2DArray ba : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2DArray bn : filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 wp; varying vec3 wn; varying flat vec3 cd;
void vertex() { wp = VERTEX; wn = NORMAL; vec4 k = floor(COLOR * 255.0 + 0.5); cd = vec3(k.r + k.a * 256.0, k.gb); }
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn); vec4 L = lmap(UV2); vec2 u = vec2(UV.x, 1.0 - UV.y);
	vec2 dx = dFdx(u) * 0.5; vec2 dy = dFdy(u) * 0.5; vec2 h = clamp(max(abs(dx), abs(dy)) * 0.5, 0.00196, 0.06); int id = int(cd.x + 0.5); vec3 tc = vec3(clamp(u * 0.5, h, 0.5 - h) + vec2(float(id & 1), float((id >> 1) & 1)) * 0.5, float(id >> 2));          // 그림 한 장에 모듈 넷(배열 256 장 한도 안에 들게)
	vec3 a = textureGrad(ba, tc, dx, dy).rgb; vec3 q = textureGrad(bn, tc, dx, dy).rgb; a *= a; float g = 1.0 - smoothstep(0.03, 0.20, q.z); vec3 rt = normalize(cross(-N, vec3(0.0, 1.0, 0.0))); vec2 t = q.xy * 2.0 - 1.0; vec3 n = normalize(N * sqrt(max(1.0 - dot(t, t), 0.1)) + rt * t.x + vec3(0.0, t.y, 0.0));
	vec3 c = lit(stain(a, wp, N, 0.0), 0.0, max(q.z, 0.4), n, -vd, L.rgb, L.a, clamp(L.g * 1.2, 0.05, 0.7));
	if (g > 0.01) { vec3 k = glass(N, vd, UV, vec2(4.0, 3.6), int(cd.z), 0, cd.y, L.rgb * 0.8, L.a, true); c = mix(c, k * (0.35 + a), g); }
	ALBEDO = tonemap(haze(c, vd, dist));
}
