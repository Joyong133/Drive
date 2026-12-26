// 화면 가림: 멀미 줄이기(가장자리 어둡게)와 이동할 때 깜빡임. 고리 모양 메시라서 어두워지는 가장자리만 그린다.
// 정점 = (cos, sin, 0 안쪽..1 바깥쪽). 시선에서 벌어진 각도로 놓으므로 두 눈에서 같은 자리가 가려진다.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, depth_test_disabled, cull_disabled, shadows_disabled, skip_vertex_transform;
uniform float k = 0.;
uniform float fade = 0.;
varying vec3 v;
void vertex() { float a = mix(fade > 0. ? 0. : mix(1.25, .40, k), 1.38, VERTEX.z); v = vec3(VERTEX.xy * sin(a), -cos(a)); vec4 q = PROJECTION_MATRIX * vec4(v, 1.); POSITION = vec4(q.xy, -.999 * q.w, q.w); }
void fragment() { float a = atan(length(v.xy), -v.z); ALBEDO = vec3(0.); ALPHA = max(fade, smoothstep(mix(1.25, .40, k), mix(1.35, .66, k), a) * step(.001, k)); }
