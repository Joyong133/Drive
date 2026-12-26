shader_type spatial;
render_mode unshaded, fog_disabled, shadows_disabled;
#include "common.gdshaderinc"
uniform sampler2DArray ta : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tn : filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wp; varying vec3 wn; varying flat float la; varying flat vec4 ic; varying float ht;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); la = floor(COLOR.r * 255.0 + 0.5); ic = INSTANCE_CUSTOM; ht = VERTEX.y; }
void fragment() {
	vec3 vd = wp - CAMERA_POSITION_WORLD; float dist = length(vd); vd /= dist; vec3 a = texture(ta, vec3(UV, la)).rgb; vec3 q = texture(tn, vec3(UV, la)).rgb; a *= a; vec3 N = normalize(wn); vec3 n = dist < 30.0 ? bump(N, wp, UV, (q.xy * 2.0 - 1.0) * 1.3) : N;
	vec3 ind = SKYL * ic.y * (0.62 + 0.25 * n.y) * smoothstep(-0.25, 0.7, ht); ALBEDO = tonemap(haze(lit(a, 0.0, max(q.z, 0.6), n, -vd, ind, ic.z, 0.2), vd, dist));
}
