shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
// 캠퍼스 밖 땅: 실측 고도 메시 + 실제 길/건물/숲으로 그린 항공 그림 세 겹(1 m, 4 m, 18 m)
#include "common.gdshaderinc"
uniform sampler2D t0 : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t1 : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D t2 : filter_linear_mipmap, repeat_disable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 wp; varying vec3 wn;
void vertex() { wp = VERTEX; wn = NORMAL; }
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 N = normalize(wn); vec2 p = wp.xz; vec2 dx = dFdx(p), dy = dFdy(p); float m = max(abs(p.x), abs(p.y)); vec3 a;
	if (m < 1010.0) a = textureGrad(t0, p / 2048.0 + 0.5, dx / 2048.0, dy / 2048.0).rgb; else if (m < 4060.0) a = textureGrad(t1, p / 8192.0 + 0.5, dx / 8192.0, dy / 8192.0).rgb; else a = textureGrad(t2, p / 18432.0 + 0.5, dx / 18432.0, dy / 18432.0).rgb;
	a *= a; float fo = smoothstep(1.15, 1.45, a.g / (a.r + 0.002)); vec2 n1 = texture(noise, p * 0.0113).rg, n2 = texture(noise, p * 0.0031 + 0.4).rg, n3 = texture(noise, p * 0.09).rg;
	a *= mix(1.0, 0.62 + 0.46 * n1.r + 0.30 * n2.r, 0.35 + 0.65 * fo) * mix(1.0, 0.72 + 0.56 * n3.r, clamp(1.0 - dist / 260.0, 0.0, 1.0));
	N = normalize(N + vec3(n1.r - 0.5, 0.0, n1.g - 0.5) * fo * 1.5 + vec3(n2.r - 0.5, 0.0, n2.g - 0.5) * fo * 0.7);
	vec3 c = a * (SKYL * (0.42 + 0.58 * N.y) * mix(0.92, 0.75, fo) + SUNL * max(dot(N, SUN), 0.0) * mix(0.95, 0.80, fo));
	ALBEDO = tonemap(haze(c, vd, dist));
}
