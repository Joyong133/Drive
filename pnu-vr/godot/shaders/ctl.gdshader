// 손에 든 컨트롤러, 레이저, 순간이동 표시
shader_type spatial;
render_mode unshaded, shadows_disabled;
uniform vec4 col : source_color = vec4(1.);
uniform float lit = 1.;
uniform float bright = 1.;
varying vec3 n;
void vertex() { n = normalize((MODEL_MATRIX * vec4(NORMAL, 0.)).xyz); }
void fragment() { float s = .42 + .30 * (n.y * .5 + .5) + .42 * max(0., dot(normalize(n), vec3(.4648, .7193, .5162))); ALBEDO = col.rgb * COLOR.rgb * mix(1., s, lit) * bright; }
