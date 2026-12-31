class_name Structs
## 유적, 역사적 착륙지, 정거장, 기지 모듈, 소행성, 드론 모델 (코드 생성)
static var _m: ShaderMaterial
static func mat() -> ShaderMaterial:
	if _m == null: _m = U.shader_mat("res://shaders/prop.gdshader"); _m.set_shader_parameter("fade_d", 40000.0); _m.set_shader_parameter("glow", 1.3)
	return _m
static var _w := {}
static func world(ac := Color(.95, .5, .15)) -> ShaderMaterial:
	var k := ac.to_html()
	if not _w.has(k): var m := U.shader_mat("res://shaders/world.gdshader"); m.set_shader_parameter("hull", U.tex_arr("res://assets/tex/hull.webp")); m.set_shader_parameter("accent", ac); _w[k] = m
	return _w[k]
static func relic(metal: bool) -> ShaderMaterial:
	var k := "metal" if metal else "stone"
	if not _w.has(k):
		var m := U.shader_mat("res://shaders/relic.gdshader"); m.set_shader_parameter("ta", U.tex_arr("res://assets/tex/ground_a.webp")); m.set_shader_parameter("tn", U.tex_arr("res://assets/tex/hull.webp" if metal else "res://assets/tex/ground_n.webp")); m.set_shader_parameter("metal", 1.0 if metal else 0.0); m.set_shader_parameter("layer", 6.0 if metal else 7.0); m.set_shader_parameter("scale", .35 if metal else .22); _w[k] = m
	return _w[k]
static var _dm: ShaderMaterial
static func model(nm: String, p: Node3D = null, ac := Color(.95, .5, .15)) -> Node3D:
	## tools/build_world.py 가 만든 모델
	var n: Node3D = p if p else Node3D.new(); U.inst(n, load("res://assets/mesh/%s.res" % nm), world(ac)).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if ResourceLoader.exists("res://assets/mesh/%s_d.res" % nm):
		if _dm == null: _dm = Ship.decal(); _dm.set_shader_parameter("split", -1e6)
		U.inst(n, load("res://assets/mesh/%s_d.res" % nm), _dm).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return n
static func g(c: Color, k := .8) -> Color: return Color(c.r, c.g, c.b, 1.0 - k)
static func node(m: MB, mt: Material = null) -> Node3D:
	var n := Node3D.new(); U.inst(n, m.build(), mt if mt else mat()); return n
static func tag(n: Node3D, t: String, y: float, s := .22) -> void:
	var l := U.label(n, t, s, Vector3(0, y, 0), Color(.8, .95, 1)); l.billboard = BaseMaterial3D.BILLBOARD_ENABLED

const LORE := ["\"우리는 별을 떠난 것이 아니다. 별이 우리를 보낸 것이다.\"", "\"세 번째 태양이 식던 날, 우리는 노래를 돌에 새겼다.\"", "\"이 길을 걷는 자여, 너 또한 언젠가 누군가의 고대인이 되리라.\"", "\"문은 어둠의 중심에 있다. 빛이 돌아오지 않는 곳에서 다른 하늘이 열린다.\"", "\"우리는 1만 개의 세계를 세었고, 그중 푸른 점 하나를 비워 두었다.\"", "\"기억하라. 침묵도 하나의 신호다.\"", "\"아이들이 물었다. 우주의 끝에는 무엇이 있나요. 우리는 답했다. 다음 우주.\"", "\"마지막 도시는 가라앉지 않았다. 떠올랐을 뿐이다.\"", "\"별의 이름을 부르면 별도 너의 이름을 안다.\"", "\"시간은 이곳에서 천천히 흐르도록 허락받았다.\""]

static func poi(t: String, sd: int) -> Array:
	var r := U.rng(sd); var m := MB.new(); var st := Color(.42, .4, .38); var gl := Color.from_hsv(r.randf(), .6, 1); var lore: String = LORE[r.randi() % LORE.size()]
	match t:
		"monolith":
			for i in 9: var a := TAU * i / 9; var h := r.randf_range(4, 9) * (.4 if r.randf() < .25 else 1.0); m.box(Vector3(cos(a) * 14, h * .5 - .4, sin(a) * 14), Vector3(2.2, h, 1.1), st.darkened(r.randf() * .25), Basis(Vector3.UP, -a + PI / 2) * Basis(Vector3.RIGHT, r.randfn(0, .05)), .15); if h > 4: m.box(Vector3(cos(a) * 13.4, h * .5, sin(a) * 13.4), Vector3(.25, h * .6, .06), g(gl), Basis(Vector3.UP, -a + PI / 2))
			m.cyl(Vector3(0, -.5, 0), Vector3(0, .5, 0), 5, 24, st); m.torus(Vector3(0, .52, 0), Basis(Vector3.RIGHT, PI / 2), 4, .1, 32, 4, g(gl)); m.sphere(Vector3(0, 2.6, 0), Vector3.ONE * .9, g(gl, .9), 8); return [node(m, relic(false)), "고대 환상열석", lore]
		"obelisk":
			m.box(Vector3(0, .4, 0), Vector3(7, 1.6, 7), st, Basis.IDENTITY, .3); m.cone(Vector3(0, 1, 0), Vector3(0, 17, 0), 1.7, .9, 4, st.darkened(.3)); m.cone(Vector3(0, 17, 0), Vector3(0, 19, 0), .9, 0, 4, g(gl))
			for i in 9: m.box(Vector3(0, 2.5 + i * 1.5, 0), Vector3(2.75 - i * .13, .12, 2.75 - i * .13).rotated(Vector3.UP, 0), g(gl, .7), Basis(Vector3.UP, PI / 4))
			return [node(m, relic(false)), "노래하는 오벨리스크", lore]
		"wreck":
			for i in 5: m.torus(Vector3(0, 1.4 - i * .25, i * 3.2 - 6), Basis(Vector3.RIGHT, .1), 3.2 - i * .2, .16, 16, 5, Color(.35, .33, .32), r.randf() * 2, 4.2 + r.randf())
			for i in 16: var a := r.randf_range(-.4, 3.5); m.box(Vector3(cos(a) * 3.1, 1.2 + sin(a) * 3.1, r.randf_range(-6, 6)), Vector3(.1, 1.8, 2.8), Color(.5, .48, .45).darkened(r.randf() * .5), Basis(Vector3(0, 0, 1), a))
			m.cone(Vector3(0, .8, -7), Vector3(.6, -.6, -12), 2.9, .5, 10, Color(.55, .3, .2)); m.box(Vector3(6, .1, 2), Vector3(6, .3, 3), Color(.45, .44, .42), Basis(Vector3(0, 0, 1), -.18)); m.sphere(Vector3(1, .4, 5), Vector3.ONE * .35, g(Color(1, .3, .1)), 5); return [node(m, relic(true)), "난파선 " + Gen.star_name(sd), "항해일지 마지막 줄: \"연료 0. 하지만 이런 노을을 보고 죽는다면 나쁘지 않다. 이 배를 찾는 사람은 화물을 가져가 주길.\""]
		"cache":
			for i in 5: m.box(Vector3(r.randf_range(-2.4, 2.4), .45, r.randf_range(-2.4, 2.4)), Vector3(1.1, .95, 1.5), [Color(.85, .5, .15), Color(.3, .45, .6), Color(.6, .6, .62)][r.randi() % 3], Basis(Vector3.UP, r.randf() * 3), .08)
			m.cyl(Vector3.ZERO, Vector3(0, 5, 0), .06, 6, Color(.7, .7, .7)); m.sphere(Vector3(0, 5, 0), Vector3.ONE * .22, g(Color(.2, 1, .5), 1), 5); return [node(m, relic(true)), "보급품 투하지", "누군가 다음 여행자를 위해 두고 간 상자들. 쪽지에는 \"좋은 여행 되세요\"라고 적혀 있다."]
		"bones":
			var c := Color(.82, .78, .68); var p := Vector3(0, 2.6, -10)
			for i in 18:
				var q := Vector3(sin(i * .25) * 1.5, 2.8 + sin(i * .3) * .6 - i * .1, -10 + i * 1.3); m.cone(p, q, .4 - i * .015, .38 - i * .015, 6, c); p = q
				if i > 2 and i < 13: for s in [-1, 1]: var w := 2.6 * sin((i - 1) / 13.0 * PI); m.path([q, q + Vector3(s * w, -.3, 0), q + Vector3(s * w * 1.1, -2, .2), q + Vector3(s * w * .5, -3.1, .3)], .13, 5, c)
			m.rock(Vector3(0, 2.4, -12.5), Vector3(1.3, 1.1, 2.4), sd, c, 6, .3); for s in [-1, 1]: m.cone(Vector3(s * .8, 3, -12), Vector3(s * 2.4, 5, -10.5), .3, .02, 6, c)
			return [node(m, relic(false)), "거대 생물의 화석", "길이 25미터. 이 행성이 지금과 전혀 달랐던 시절, 하늘을 헤엄치던 생물로 추정된다."]
		"geyser":
			for i in 5: m.torus(Vector3(0, .25 * i - .3, 0), Basis(Vector3.RIGHT, PI / 2), 3.6 - i * .5, .5, 18, 6, Color(.55, .5, .42).lerp(Color(.9, .75, .3), i / 5.0))
			m.cyl(Vector3(0, .3, 0), Vector3(0, .5, 0), 1.7, 16, g(Color(.3, .9, .9), .5)); var n := node(m, relic(false)); var jet := U.inst(n, _jet(), U.shader_mat("res://shaders/jet.gdshader", 6)); jet.extra_cull_margin = 30; return [n, "간헐천", "지하의 바다가 숨을 쉬는 구멍. 성분 분석 결과 유기 분자가 검출되었다."]
		"dish":
			m.cyl(Vector3(0, -1, 0), Vector3(0, 7, 0), .9, 8, Color(.5, .52, .55)); var b := Basis(Vector3.RIGHT, -.7)
			for i in 6:
				var a0 := i / 6.0; var a1 := (i + 1) / 6.0
				for j in 24:
					var t0 := TAU * j / 24; var t1 := TAU * (j + 1) / 24
					if U.hf(sd, i, j) < .12: continue
					var f := func(a: float, th: float) -> Vector3: return Vector3(0, 8, 0) + b * Vector3(cos(th) * a * 7, a * a * 2.6, sin(th) * a * 7)
					m.quad2(f.call(a0, t0), f.call(a1, t0), f.call(a1, t1), f.call(a0, t1), Color(.72, .72, .7).darkened(U.hf(sd, i, j) * .25))
			m.cyl(Vector3(0, 8, 0), Vector3(0, 8, 0) + b * Vector3(0, 5, 0), .12, 6, Color(.5, .5, .5)); m.sphere(Vector3(0, 8, 0) + b * Vector3(0, 5, 0), Vector3.ONE * .35, g(gl), 5); return [node(m, relic(true)), "버려진 전파 망원경", "아직도 수신 중이다. 녹음된 마지막 신호: 1420MHz, 72초, 반복 없음."]
		"apollo": return [model("p_apollo"), "아폴로 11호 착륙지", "\"여기 행성 지구에서 온 인간들이 달에 첫발을 디디다. 서기 1969년 7월. 우리는 모든 인류의 평화를 위해 왔다.\" 착륙선 이글의 하강단과 암스트롱, 올드린의 발자국이 그대로 남아 있다."]
		"rover": return [model("p_rover"), "퍼서비어런스와 인제뉴이티", "2021년 예제로 크레이터에 내린 탐사 로버, 그리고 지구 밖에서 처음으로 동력 비행한 헬리콥터. 인제뉴이티는 5번 날 계획이었지만 72번 날았다."]
		"io": m.cone(Vector3.ZERO, Vector3(0, 9, 0), 16, 4, 18, Color(.5, .35, .15)); m.cyl(Vector3(0, 8.6, 0), Vector3(0, 9, 0), 3.8, 18, g(Color(1, .35, .05), 1)); return [node(m, relic(false)), "로키 화산의 새끼 화구", "이오의 화산은 용암을 우주로 400km까지 뿜어 올린다."]
		"europa": m.box(Vector3(0, .5, 0), Vector3(5, 1, 5), Color(.6, .65, .7), Basis.IDENTITY, .2); m.cyl(Vector3(0, 1, 0), Vector3(0, 9, 0), 1.2, 12, Color(.75, .78, .8)); m.torus(Vector3(0, 9, 0), Basis(Vector3.RIGHT, PI / 2), 1.4, .15, 20, 5, g(Color(.3, .7, 1), 1)); return [node(m, relic(true)), "유로파 시추 기지", "얼음 21km 아래에서 수중 마이크가 녹음한 소리: 규칙적인 딸깍임, 그리고 대답."]
	return [node(m, relic(true)), "미확인 물체", lore]

static func _jet() -> ArrayMesh:
	var v := PackedVector3Array(); var u := PackedVector2Array(); var r := U.rng(3)
	for i in 500: v.append(Vector3(r.randf(), r.randf(), r.randf())); u.append(Vector2.ZERO)
	var a := []; a.resize(Mesh.ARRAY_MAX); a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = u; var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, a); return m

const BASES := {"flag": ["깃발", {}, 0, "이 땅의 첫 방문자임을 남긴다"], "light": ["조명탑", {"철": 3}, 100, "밤을 밝히는 등대"], "habitat": ["거주 돔", {"철": 12, "티타늄": 2}, 600, "반투명 돔이 있는 집"], "green": ["온실", {"철": 8, "니켈": 6}, 500, "지구 식물이 자란다"], "solar": ["태양광 패널", {"니켈": 6}, 300, "연료를 천천히 채운다"], "drill": ["자동 채굴기", {"철": 15, "니켈": 8}, 1500, "시간이 지나면 광물이 쌓인다"], "pad": ["착륙장", {"철": 10}, 300, "불 켜진 착륙 패드"], "antenna": ["통신탑", {"니켈": 8, "티타늄": 3}, 900, "10분마다 크레딧 수입"], "statue": ["기념비", {"금": 5}, 2000, "당신의 여행을 기리는 동상"]}
static func base(t: String) -> Node3D: return model("b_" + t)

static func station(iss: bool, sd: int) -> Node3D:
	if iss: return model("iss")
	var ac := Color.from_hsv(U.hf(sd, 3), .72, .95); var n := model("st_core", null, ac); var ring := model("st_wheel", null, ac); ring.name = "ring"; ring.position.z = 0; n.add_child(ring); return n

static func asteroid(k: int) -> ArrayMesh: return load("res://assets/mesh/ast_%d.res" % (k % 3))
static func drone() -> Node3D: return model("drone")
static func bike() -> Node3D: return model("bike")
