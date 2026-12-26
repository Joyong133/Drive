// 손에 든 컨트롤러, 레이저, 순간이동 표시
shader_type spatial;
render_mode unshaded, shadows_disabled, depth_draw_always;           // ALPHA 를 써서 투명 차례에 그린다: 메뉴 판(깊이 검사 없음)보다 나중에 그려야 손과 레이저가 판 앞에 보인다
uniform vec4 col : source_color = vec4(1.);
uniform float lit = 1.;
uniform float bright = 1.;
varying vec3 n;
void vertex() { n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.)).xyz); }
void fragment() { float s = .42 + .30 * (n.y * .5 + .5) + .42 * max(0., dot(normalize(n), vec3(.4648, .7193, .5162))); ALBEDO = col.rgb * COLOR.rgb * mix(1., s, lit) * bright; ALPHA = 1.; }
