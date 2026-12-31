class_name Structs
## 유적, 역사적 착륙지, 정거장, 기지 모듈, 소행성, 드론 모델 (코드 생성)
static var _m: ShaderMaterial
static func mat() -> ShaderMaterial:
	if _m == null: _m = U.shader_mat("res://shaders/prop.gdshader"); _m.set_shader_parameter("fade_d", 40000.0); _m.set_shader_parameter("glow", 1.3)
	return _m
static func g(c: Color, k := .8) -> Color: return Color(c.r, c.g, c.b, 1.0 - k)
static func node(m: MB, p: Node3D = null) -> Node3D:
	var n: Node3D = p if p else Node3D.new(); U.inst(n, m.build(), mat()); return n
static func tag(n: Node3D, t: String, y: float, s := .22) -> void:
	var l := U.label(n, t, s, Vector3(0, y, 0), Color(.8, .95, 1)); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED

const LORE := ["\"우리는 별을 떠난 것이 아니다. 별이 우리를 보낸 것이다.\"", "\"세 번째 태양이 식던 날, 우리는 노래를 돌에 새겼다.\"", "\"이 길을 걷는 자여, 너 또한 언젠가 누군가의 고대인이 되리라.\"", "\"문은 어둠의 중심에 있다. 빛이 돌아오지 않는 곳에서 다른 하늘이 열린다.\"", "\"우리는 1만 개의 세계를 세었고, 그중 푸른 점 하나를 비워 두었다.\"", "\"기억하라. 침묵도 하나의 신호다.\"", "\"아이들이 물었다. 우주의 끝에는 무엇이 있나요. 우리는 답했다. 다음 우주.\"", "\"마지막 도시는 가라앉지 않았다. 떠올랐을 뿐이다.\"", "\"별의 이름을 부르면 별도 너의 이름을 안다.\"", "\"시간은 이곳에서 천천히 흐르도록 허락받았다.\""]

static func poi(t: String, sd: int) -> Array:
	var r := U.rng(sd); var m := MB.new(); var st := Color(.42, .4, .38); var gl := Color.from_hsv(r.randf(), .6, 1); var lore: String = LORE[r.randi() % LORE.size()]
	match t:
		"monolith":
			for i in 9: var a := TAU * i / 9; var h := r.randf_range(4, 9) * (.4 if r.randf() < .25 else 1.0); m.box(Vector3(cos(a) * 14, h * .5 - .4, sin(a) * 14), Vector3(2.2, h, 1.1), st.darkened(r.randf() * .25), Basis(Vector3.UP, -a + PI / 2) * Basis(Vector3.RIGHT, r.randfn(0, .05)), .15); if h > 4: m.box(Vector3(cos(a) * 13.4, h * .5, sin(a) * 13.4), Vector3(.25, h * .6, .06), g(gl), Basis(Vector3.UP, -a + PI / 2))
			m.cyl(Vector3(0, -.5, 0), Vector3(0, .5, 0), 5, 24, st); m.torus(Vector3(0, .52, 0), Basis(Vector3.RIGHT, PI / 2), 4, .1, 32, 4, g(gl)); m.sphere(Vector3(0, 2.6, 0), Vector3.ONE * .9, g(gl, .9), 8); return [node(m), "고대 환상열석", lore]
		"obelisk":
			m.box(Vector3(0, .4, 0), Vector3(7, 1.6, 7), st, Basis.IDENTITY, .3); m.cone(Vector3(0, 1, 0), Vector3(0, 17, 0), 1.7, .9, 4, st.darkened(.3)); m.cone(Vector3(0, 17, 0), Vector3(0, 19, 0), .9, 0, 4, g(gl))
			for i in 9: m.box(Vector3(0, 2.5 + i * 1.5, 0), Vector3(2.75 - i * .13, .12, 2.75 - i * .13).rotated(Vector3.UP, 0), g(gl, .7), Basis(Vector3.UP, PI / 4))
			return [node(m), "노래하는 오벨리스크", lore]
		"wreck":
			for i in 5: m.torus(Vector3(0, 1.4 - i * .25, i * 3.2 - 6), Basis(Vector3.RIGHT, .1), 3.2 - i * .2, .16, 16, 5, Color(.35, .33, .32), r.randf() * 2, 4.2 + r.randf())
			for i in 16: var a := r.randf_range(-.4, 3.5); m.box(Vector3(cos(a) * 3.1, 1.2 + sin(a) * 3.1, r.randf_range(-6, 6)), Vector3(.1, 1.8, 2.8), Color(.5, .48, .45).darkened(r.randf() * .5), Basis(Vector3(0, 0, 1), a))
			m.cone(Vector3(0, .8, -7), Vector3(.6, -.6, -12), 2.9, .5, 10, Color(.55, .3, .2)); m.box(Vector3(6, .1, 2), Vector3(6, .3, 3), Color(.45, .44, .42), Basis(Vector3(0, 0, 1), -.18)); m.sphere(Vector3(1, .4, 5), Vector3.ONE * .35, g(Color(1, .3, .1)), 5); return [node(m), "난파선 " + Gen.star_name(sd), "항해일지 마지막 줄: \"연료 0. 하지만 이런 노을을 보고 죽는다면 나쁘지 않다. 이 배를 찾는 사람은 화물을 가져가 주길.\""]
		"cache":
			for i in 5: m.box(Vector3(r.randf_range(-2.4, 2.4), .45, r.randf_range(-2.4, 2.4)), Vector3(1.1, .95, 1.5), [Color(.85, .5, .15), Color(.3, .45, .6), Color(.6, .6, .62)][r.randi() % 3], Basis(Vector3.UP, r.randf() * 3), .08)
			m.cyl(Vector3.ZERO, Vector3(0, 5, 0), .06, 6, Color(.7, .7, .7)); m.sphere(Vector3(0, 5, 0), Vector3.ONE * .22, g(Color(.2, 1, .5), 1), 5); return [node(m), "보급품 투하지", "누군가 다음 여행자를 위해 두고 간 상자들. 쪽지에는 \"좋은 여행 되세요\"라고 적혀 있다."]
		"bones":
			var c := Color(.82, .78, .68); var p := Vector3(0, 2.6, -10)
			for i in 18:
				var q := Vector3(sin(i * .25) * 1.5, 2.8 + sin(i * .3) * .6 - i * .1, -10 + i * 1.3); m.cone(p, q, .4 - i * .015, .38 - i * .015, 6, c); p = q
				if i > 2 and i < 13: for s in [-1, 1]: var w := 2.6 * sin((i - 1) / 13.0 * PI); m.path([q, q + Vector3(s * w, -.3, 0), q + Vector3(s * w * 1.1, -2, .2), q + Vector3(s * w * .5, -3.1, .3)], .13, 5, c)
			m.rock(Vector3(0, 2.4, -12.5), Vector3(1.3, 1.1, 2.4), sd, c, 6, .3); for s in [-1, 1]: m.cone(Vector3(s * .8, 3, -12), Vector3(s * 2.4, 5, -10.5), .3, .02, 6, c)
			return [node(m), "거대 생물의 화석", "길이 25미터. 이 행성이 지금과 전혀 달랐던 시절, 하늘을 헤엄치던 생물로 추정된다."]
		"geyser":
			for i in 5: m.torus(Vector3(0, .25 * i - .3, 0), Basis(Vector3.RIGHT, PI / 2), 3.6 - i * .5, .5, 18, 6, Color(.55, .5, .42).lerp(Color(.9, .75, .3), i / 5.0))
			m.cyl(Vector3(0, .3, 0), Vector3(0, .5, 0), 1.7, 16, g(Color(.3, .9, .9), .5)); var n := node(m); var jet := U.inst(n, _jet(), U.shader_mat("res://shaders/jet.gdshader", 6)); jet.extra_cull_margin = 30; return [n, "간헐천", "지하의 바다가 숨을 쉬는 구멍. 성분 분석 결과 유기 분자가 검출되었다."]
		"dish":
			m.cyl(Vector3(0, -1, 0), Vector3(0, 7, 0), .9, 8, Color(.5, .52, .55)); var b := Basis(Vector3.RIGHT, -.7)
			for i in 6:
				var a0 := i / 6.0; var a1 := (i + 1) / 6.0
				for j in 24:
					var t0 := TAU * j / 24; var t1 := TAU * (j + 1) / 24
					if U.hf(sd, i, j) < .12: continue
					var f := func(a: float, th: float) -> Vector3: return Vector3(0, 8, 0) + b * Vector3(cos(th) * a * 7, a * a * 2.6, sin(th) * a * 7)
					m.quad2(f.call(a0, t0), f.call(a1, t0), f.call(a1, t1), f.call(a0, t1), Color(.72, .72, .7).darkened(U.hf(sd, i, j) * .25))
			m.cyl(Vector3(0, 8, 0), Vector3(0, 8, 0) + b * Vector3(0, 5, 0), .12, 6, Color(.5, .5, .5)); m.sphere(Vector3(0, 8, 0) + b * Vector3(0, 5, 0), Vector3.ONE * .35, g(gl), 5); return [node(m), "버려진 전파 망원경", "아직도 수신 중이다. 녹음된 마지막 신호: 1420MHz, 72초, 반복 없음."]
		"apollo":
			var go := Color(.85, .65, .25); var gr := Color(.6, .6, .62)
			m.box(Vector3(0, 1.8, 0), Vector3(4.1, 1.6, 4.1), go, Basis(Vector3.UP, PI / 8), .5)
			for i in 4: var a := TAU * i / 4; var d := Vector3(cos(a), 0, sin(a)); m.cyl(d * 2 + Vector3(0, 2.2, 0), d * 4.4 + Vector3(0, .15, 0), .09, 6, go); m.cyl(d * 2 + Vector3(0, 1.1, 0), d * 3.6 + Vector3(0, .9, 0), .05, 5, gr); m.cyl(d * 4.4, d * 4.4 + Vector3(0, .12, 0), .5, 12, go)
			m.cone(Vector3(0, .9, 0), Vector3(0, .35, 0), .4, .75, 12, Color(.25, .25, .27)); for i in 9: m.box(Vector3(2.4 + i * .19, 2.3 - i * .24, 0), Vector3(.05, .04, .5), gr)
			m.box(Vector3(.6, .25, -7.5), Vector3(.6, .5, .5), Color(.8, .8, .8)); m.box(Vector3(6, .3, 4), Vector3(1.2, .1, .5), gr); m.cyl(Vector3(5, 0, -3), Vector3(5, 2.2, -3), .025, 5, Color(.85, .85, .85)); m.cyl(Vector3(5, 2.15, -3), Vector3(6.25, 2.15, -3), .015, 5, Color(.85, .85, .85))
			for i in 13: m.quad2(Vector3(5, 2.13 - i * .06, -3), Vector3(6.25, 2.13 - i * .06, -3 + .04 * sin(i)), Vector3(6.25, 2.07 - i * .06, -3 + .04 * sin(i + 1)), Vector3(5, 2.07 - i * .06, -3), Color(.75, .12, .15) if i % 2 == 0 else Color(.92, .92, .92))
			m.quad2(Vector3(5, 2.135, -3.01), Vector3(5.5, 2.135, -3.0), Vector3(5.5, 1.71, -3.0), Vector3(5, 1.71, -3.01), Color(.12, .16, .45))
			for i in 46: var a := r.randf() * TAU; var d := r.randf_range(3, 11); m.box(Vector3(cos(a) * d, .015, sin(a) * d), Vector3(.14, .02, .32), Color(.2, .2, .2), Basis(Vector3.UP, r.randf() * 6))
			return [node(m), "아폴로 11호 착륙지", "\"여기 행성 지구에서 온 인간들이 달에 첫발을 디디다. 서기 1969년 7월. 우리는 모든 인류의 평화를 위해 왔다.\" 착륙선 이글의 하강단과 암스트롱, 올드린의 발자국이 그대로 남아 있다."]
		"rover":
			var w := Color(.85, .84, .8); m.box(Vector3(0, 1.2, 0), Vector3(1.6, .5, 2.4), w, Basis.IDENTITY, .06); m.box(Vector3(0, 1.45, .9), Vector3(.7, .5, .7), Color(.3, .3, .32), Basis(Vector3.RIGHT, .5))
			for s in [-1, 1]: for i in 3: m.cyl(Vector3(s * 1.05, .28, -1.1 + i * 1.1), Vector3(s * 1.35, .28, -1.1 + i * 1.1), .28, 14, Color(.4, .4, .42))
			for s in [-1, 1]: m.path([Vector3(s * 1.15, .3, -1.1), Vector3(s * .95, .95, -.6), Vector3(s * .95, .95, .3), Vector3(s * 1.15, .3, 1.1)], .05, 5, Color(.5, .5, .5))
			m.cyl(Vector3(.5, 1.4, -1), Vector3(.5, 2.4, -1), .05, 6, w); m.box(Vector3(.5, 2.5, -1.05), Vector3(.6, .24, .25), w); m.cyl(Vector3(.62, 2.5, -1.16), Vector3(.62, 2.5, -1.22), .07, 10, Color(.05, .05, .08)); m.path([Vector3(-.5, 1.2, -1.2), Vector3(-.7, 1.6, -2), Vector3(-.4, .7, -2.7)], .05, 6, w); m.box(Vector3(-.4, .6, -2.75), Vector3(.35, .35, .3), Color(.35, .35, .38))
			var h := Vector3(-5, .7, -4); m.box(h, Vector3(.2, .16, .2), Color(.7, .6, .35)); for i in 4: var d := Vector3(cos(TAU * i / 4 + .7), 0, sin(TAU * i / 4 + .7)); m.path([h, h + d * .3, h + d * .5 - Vector3(0, .68, 0)], .012, 4, Color(.2, .2, .2))
			for i in 2: m.box(h + Vector3(0, .25 + i * .08, 0), Vector3(1.2, .01, .08), Color(.12, .12, .12), Basis(Vector3.UP, i * 1.4))
			return [node(m), "퍼서비어런스와 인제뉴이티", "2021년 예제로 크레이터에 내린 탐사 로버, 그리고 지구 밖에서 처음으로 동력 비행한 헬리콥터. 인제뉴이티는 5번 날 계획이었지만 72번 날았다."]
		"io": m.cone(Vector3.ZERO, Vector3(0, 9, 0), 16, 4, 18, Color(.5, .35, .15)); m.cyl(Vector3(0, 8.6, 0), Vector3(0, 9, 0), 3.8, 18, g(Color(1, .35, .05), 1)); return [node(m), "로키 화산의 새끼 화구", "이오의 화산은 용암을 우주로 400km까지 뿜어 올린다."]
		"europa": m.box(Vector3(0, .5, 0), Vector3(5, 1, 5), Color(.6, .65, .7), Basis.IDENTITY, .2); m.cyl(Vector3(0, 1, 0), Vector3(0, 9, 0), 1.2, 12, Color(.75, .78, .8)); m.torus(Vector3(0, 9, 0), Basis(Vector3.RIGHT, PI / 2), 1.4, .15, 20, 5, g(Color(.3, .7, 1), 1)); return [node(m), "유로파 시추 기지", "얼음 21km 아래에서 수중 마이크가 녹음한 소리: 규칙적인 딸깍임, 그리고 대답."]
	return [node(m), "미확인 물체", lore]

static func _jet() -> ArrayMesh:
	var v := PackedVector3Array(); var u := PackedVector2Array(); var r := U.rng(3)
	for i in 500: v.append(Vector3(r.randf(), r.randf(), r.randf())); u.append(Vector2.ZERO)
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = u; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, a); return m

const BASES := {"flag": ["깃발", {}, 0, "이 땅의 첫 방문자임을 남긴다"], "light": ["조명탑", {"철": 3}, 100, "밤을 밝히는 등대"], "habitat": ["거주 돔", {"철": 12, "티타늄": 2}, 600, "반투명 돔이 있는 집"], "green": ["온실", {"철": 8, "니켈": 6}, 500, "지구 식물이 자란다"], "solar": ["태양광 패널", {"니켈": 6}, 300, "연료를 천천히 채운다"], "drill": ["자동 채굴기", {"철": 15, "니켈": 8}, 1500, "시간이 지나면 광물이 쌓인다"], "pad": ["착륙장", {"철": 10}, 300, "불 켜진 착륙 패드"], "antenna": ["통신탑", {"니켈": 8, "티타늄": 3}, 900, "10분마다 크레딧 수입"], "statue": ["기념비", {"금": 5}, 2000, "당신의 여행을 기리는 동상"]}
static func base(t: String) -> Node3D:
	var m := MB.new(); var w := Color(.86, .87, .9); var d := Color(.35, .37, .42); var o := Color(.95, .5, .15); var c := Color(.35, .8, 1)
	match t:
		"flag":
			m.cyl(Vector3(0, -.3, 0), Vector3(0, 3, 0), .03, 6, w); m.quad2(Vector3(0, 2.95, 0), Vector3(1.6, 2.95, .1), Vector3(1.6, 1.9, -.05), Vector3(0, 1.9, 0), Color(.95, .95, .97))
			for i in 24: var a0 := TAU * i / 24; var a1 := TAU * (i + 1) / 24; var q := Vector3(.8, 2.42, .06); var red := i < 12; for z in [.012, -.06]: m.tri(q + Vector3(0, 0, z), q + Vector3(cos(a0) * .26, sin(a0) * .26, z), q + Vector3(cos(a1) * .26, sin(a1) * .26, z), Color(.8, .15, .2) if red else Color(.1, .25, .6)); m.tri(q + Vector3(0, 0, z), q + Vector3(cos(a1) * .26, sin(a1) * .26, z), q + Vector3(cos(a0) * .26, sin(a0) * .26, z), Color(.8, .15, .2) if red else Color(.1, .25, .6))
		"light": m.cone(Vector3(0, -.5, 0), Vector3(0, 6, 0), .22, .1, 8, d); m.sphere(Vector3(0, 6.2, 0), Vector3.ONE * .45, g(Color(1, .93, .75), 1), 8); m.torus(Vector3(0, 5.6, 0), Basis(Vector3.RIGHT, PI / 2), .5, .05, 16, 4, o)
		"habitat":
			m.cyl(Vector3(0, -1.5, 0), Vector3(0, .6, 0), 5.2, 24, d); m.sphere(Vector3(0, .6, 0), Vector3(5, 4, 5), w, 8, 0, .5); m.torus(Vector3(0, .7, 0), Basis(Vector3.RIGHT, PI / 2), 5.1, .16, 32, 5, o)
			for i in 6: var a := TAU * i / 6 + .5; m.sphere(Vector3(cos(a) * 4.35, 2.2, sin(a) * 4.35), Vector3.ONE * .75, g(Color(1, .85, .55), .55), 6)
			m.box(Vector3(5.6, 1.1, 0), Vector3(2.4, 2.4, 2), w, Basis.IDENTITY, .2); m.box(Vector3(6.82, 1, 0), Vector3(.05, 1.8, 1.2), g(c, .5))
		"green":
			m.box(Vector3(0, -.3, 0), Vector3(5, 1.4, 9), d, Basis.IDENTITY, .1)
			for i in 7: m.torus(Vector3(0, .4, -4.2 + i * 1.4), Basis.IDENTITY, 2.4, .07, 14, 4, w, 0, PI)
			for i in 26: var p := Vector3(U.hf(i, 1) * 4 - 2, .4, U.hf(i, 2) * 8 - 4); m.rock(p + Vector3(0, .3, 0), Vector3(.4, .5, .4), i, Color(.2, .55, .2), 3, .5); if i % 3 == 0: m.sphere(p + Vector3(0, .85, 0), Vector3.ONE * .12, Color(1, .3, .25), 3)
			m.box(Vector3(0, 2.7, 0), Vector3(.2, .06, 8.4), g(Color(1, .5, .9), .9))
		"solar": for i in 3: m.cyl(Vector3(i * 3 - 3, -.5, 0), Vector3(i * 3 - 3, 1.4, 0), .07, 6, d); m.box(Vector3(i * 3 - 3, 1.7, 0), Vector3(2.7, .06, 1.8), Color(.08, .12, .35), Basis(Vector3.RIGHT, .5)); m.box(Vector3(i * 3 - 3, 1.68, 0), Vector3(2.8, .05, 1.9), w, Basis(Vector3.RIGHT, .5))
		"drill":
			for i in 3: var a := TAU * i / 3; m.cyl(Vector3(cos(a) * 1.8, -.5, sin(a) * 1.8), Vector3(0, 4, 0), .12, 6, o)
			m.cone(Vector3(0, 3.4, 0), Vector3(0, -.6, 0), .45, .05, 8, d); m.box(Vector3(0, 4, 0), Vector3(1.1, 1, 1.1), w, Basis.IDENTITY, .15); m.box(Vector3(2, .4, 0), Vector3(1.2, 1, 1.6), d, Basis.IDENTITY, .1); m.sphere(Vector3(0, 4.7, 0), Vector3.ONE * .15, g(Color(.3, 1, .4), 1), 4)
		"pad":
			m.cyl(Vector3(0, -1, 0), Vector3(0, .12, 0), 9, 32, d); m.torus(Vector3(0, .13, 0), Basis(Vector3.RIGHT, PI / 2), 7.5, .1, 40, 4, g(c, 1)); for s in [-1, 1]: m.box(Vector3(s * 1.6, .13, 0), Vector3(.6, .04, 5), g(Color.WHITE, .5))
			m.box(Vector3(0, .13, 0), Vector3(2.8, .04, .6), g(Color.WHITE, .5))
		"antenna":
			for i in 7: m.cone(Vector3(0, i * 2.0, 0), Vector3(0, i * 2 + 2, 0), .3 - i * .035, .26 - i * .035, 4, o if i % 2 else w)
			m.sphere(Vector3(.6, 9, 0), Vector3(1.4, 1.4, 1.4), w, 6, .62, 1); m.sphere(Vector3(0, 14.2, 0), Vector3.ONE * .2, g(Color(1, .2, .2), 1), 4)
		"statue":
			var go := Color(.95, .75, .3); m.box(Vector3(0, .3, 0), Vector3(3, 1.6, 3), d, Basis.IDENTITY, .2); m.sphere(Vector3(0, 5.2, 0), Vector3(.7, .75, .7), go, 8); m.sphere(Vector3(0, 5.2, .2), Vector3(.5, .45, .55), Color(.15, .12, .08), 6); m.cone(Vector3(0, 2.6, 0), Vector3(0, 4.6, 0), .55, .75, 10, go)
			for s in [-1, 1]: m.cone(Vector3(s * .3, 1.1, 0), Vector3(s * .25, 2.7, 0), .28, .3, 8, go)
			m.cone(Vector3(-.75, 4.3, 0), Vector3(-1.1, 3, .1), .22, .18, 8, go); m.cone(Vector3(.75, 4.3, 0), Vector3(1.4, 6.3, 0), .22, .17, 8, go); m.sphere(Vector3(1.45, 6.8, 0), Vector3.ONE * .4, g(Color(1, .9, .5), .9), 6)
	return node(m)

static func station(iss: bool, sd: int) -> Node3D:
	var m := MB.new(); var w := Color(.82, .83, .86); var d := Color(.35, .37, .42); var r := U.rng(sd); var ac := Color.from_hsv(r.randf(), .6, .95); var n := Node3D.new()
	if iss:
		m.box(Vector3.ZERO, Vector3(108, 1.6, 1.6), Color(.65, .65, .66))
		for s in [-1, 1]: for i in 2: for q in [-1, 1]: var x: float = s * (36 + i * 15); m.box(Vector3(x, 0, q * 19), Vector3(11, .15, 34), Color(.42, .28, .1)); m.box(Vector3(x, .1, q * 19), Vector3(.4, .2, 34), w); for k in 8: m.box(Vector3(x, .1, q * (4 + k * 4.2)), Vector3(11, .06, .12), Color(.7, .55, .25))
		for i in 6: m.cyl(Vector3(0, -3, -24 + i * 9), Vector3(0, -3, -16.4 + i * 9), 2.1, 14, w.darkened(.05 * (i % 2)))
		for s in [-1, 1]: m.cyl(Vector3(s * 2, -3, -18), Vector3(s * 9, -3, -18), 2.1, 14, w); m.box(Vector3(s * 14, 0, 12), Vector3(3, .15, 18), Color(.9, .9, .9))
		m.sphere(Vector3(0, -5.6, -6), Vector3(1.5, 1, 1.5), g(Color(.6, .8, 1), .5), 6, .5, 1); for i in 3: m.sphere(Vector3(0, -3, -12 + i * 14), Vector3.ONE * .4, g(Color(1, .9, .6), 1), 4)
		node(m, n); return n
	m.cyl(Vector3(0, 0, -90), Vector3(0, 0, 70), 14, 16, w); m.cone(Vector3(0, 0, 70), Vector3(0, 0, 100), 14, 24, 16, d); m.cone(Vector3(0, 0, -90), Vector3(0, 0, -120), 14, 4, 16, d); m.cyl(Vector3(0, 0, 100), Vector3(0, 0, 100.5), 18, 16, g(Color(.4, .75, 1), .8))
	for i in 10: m.torus(Vector3(0, 0, -80 + i * 16), Basis.IDENTITY, 14.3, .7, 20, 4, g(ac, .9) if i % 3 == 0 else d)
	for i in 4: var a := TAU * i / 4 + .4; m.box(Vector3(cos(a) * 62, sin(a) * 62, -60), Vector3(80, .6, 26), Color(.1, .14, .4), Basis(Vector3(0, 0, 1), a)); m.box(Vector3(cos(a) * 60, sin(a) * 60, -60), Vector3(92, 1.4, 1.4), w, Basis(Vector3(0, 0, 1), a))
	node(m, n); var ring := Node3D.new(); ring.name = "ring"; n.add_child(ring); m = MB.new(); m.torus(Vector3.ZERO, Basis.IDENTITY, 125, 11, 64, 10, w, 0, TAU, Vector2(.8, 1.5)); m.torus(Vector3.ZERO, Basis.IDENTITY, 116.2, 1.0, 64, 4, g(ac, .9))
	for i in 6: var a := TAU * i / 6; m.cyl(Vector3(cos(a), sin(a), 0) * 13, Vector3(cos(a), sin(a), 0) * 118, 2.6, 8, w.darkened(.12))
	for i in 220: var a := TAU * i / 220; for z in [-9.0, -3.0, 3.0, 9.0]: if U.hf(i, int(z), sd) < .62: m.box(Vector3(cos(a) * (133.6 - absf(z) * .28), sin(a) * (133.6 - absf(z) * .28), z), Vector3(.7, 2.2, 1.6), g(Color(1, .88, .6), .95), Basis(Vector3(0, 0, 1), a))
	node(m, ring); return n

static func asteroid(sd: int) -> ArrayMesh:
	var m := MB.new(); m.rock(Vector3.ZERO, Vector3(1, .8, .9), sd, Color(.46, .42, .38), 11, .55); return m.build()

static func drone() -> Node3D:
	var m := MB.new(); m.sphere(Vector3.ZERO, Vector3(1.6, 1.2, 1.6), Color(.3, .3, .34), 6); m.sphere(Vector3(0, 0, -1.3), Vector3.ONE * .5, g(Color(1, .15, .1), 1), 5)
	for i in 4: var a := TAU * i / 4 + PI / 4; var p := Vector3(cos(a), sin(a), 0) * 2.8; m.cyl(p * .4, p, .16, 6, Color(.6, .5, .2)); m.cyl(p - Vector3(0, 0, .9), p + Vector3(0, 0, .9), .42, 8, Color(.4, .4, .45)); m.cyl(p + Vector3(0, 0, .9), p + Vector3(0, 0, 1), .34, 8, g(Color(1, .5, .2), 1))
	return node(m)

static func bike() -> Node3D:
	var m := MB.new(); var c := Color(.92, .45, .12); var d := Color(.18, .19, .22); m.box(Vector3(0, .55, .1), Vector3(.5, .3, 1.7), c, Basis.IDENTITY, .1); m.box(Vector3(0, .76, .35), Vector3(.36, .12, .8), d, Basis.IDENTITY, .05); m.cone(Vector3(0, .6, -.7), Vector3(0, .45, -1.6), .28, .1, 8, c); m.cyl(Vector3(0, .7, -.65), Vector3(0, 1.05, -.45), .04, 6, d); m.cyl(Vector3(-.4, 1.05, -.45), Vector3(.4, 1.05, -.45), .025, 6, d); for s in [-1, 1]: m.torus(Vector3(s * .62, .4, .1), Basis(Vector3.RIGHT, PI / 2), .3, .06, 18, 6, d); m.cyl(Vector3(s * .62, .38, .1), Vector3(s * .62, .4, .1), .26, 16, g(Color(.3, .8, 1), .8)); m.box(Vector3(s * .4, .45, .1), Vector3(.4, .06, .2), d)
	m.sphere(Vector3(0, .62, -1.35), Vector3.ONE * .12, g(Color(1, .95, .8), 1), 5); return node(m)
