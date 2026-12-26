// 화면 가림: 멀미 줄이기(가장자리 어둡게)와 이동할 때 깜빡임. 두 눈 모두 시선 각도로 계산한다.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, skip_vertex_transform;
uniform float k = 0.;
uniform float fade = 0.;
varying vec3 v;
void vertex() { vec4 c = vec4(VERTEX.xy * 2., -1., 1.); vec4 q = INV_PROJECTION_MATRIX * vec4(c.xy, 0., 1.); v = q.xyz / q.w; POSITION = vec4(c.xy, -.999, 1.); }
void fragment() { float a = atan(length(v.xy), -v.z); ALBEDO = vec3(0.); ALPHA = max(fade, smoothstep(mix(1.25, .40, k), mix(1.35, .66, k), a) * step(.001, k)); }
