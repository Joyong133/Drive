class_name Lounge
extends Node3D
## 정거장 라운지: 거대한 창, 키오스크, 로봇 승무원, 홀로그램 은하
const HX := 7.0
const Z0 := -5.0
const Z1 := 6.0
var kiosks: Array = []
var bots: Array = []
var holo: Node3D
var _t := 0.0
const TALK := ["어서 오세요. 오늘의 추천 메뉴는 합성 떡볶이입니다.", "창밖 풍경은 무료예요. 우주에서 제일 비싼 풍경이지만요.", "블랙홀에 들어갔던 손님이요? 다른 하늘에서 엽서를 보내셨어요.", "저는 청소 로봇이지만 별 이름은 14,631개를 외웁니다.", "소행성 지대의 드론이 또 말썽이래요. 게시판을 보세요.", "연료가 없어도 당황하지 마세요. 별에 가까이 가면 됩니다.", "얼음 행성에서는 밤에 하늘을 꼭 보세요. 오로라가 춤춥니다.", "토성 고리 사이에서 결혼식을 올린 손님도 있었죠."]

func build(mats: Array, nm: String) -> void:
	var m := MB.new(); var w := Color(.86, .88, .92); var d := Color(.2, .22, .28); var g := Color(.5, .54, .6); var o := Color(.95, .5, .15)
	m.box(Vector3(0, -.1, .5), Vector3(14.4, .2, 11.4), d); for i in 13: for j in 10: if (i + j) % 2 == 0: m.box(Vector3(-6.5 + i * 1.08, .004, -4.4 + j * 1.1), Vector3(1.04, .008, 1.06), Color(.26, .28, .34))
	m.box(Vector3(0, 4.1, .5), Vector3(14.4, .2, 11.4), w); for s in [-1, 1]: m.box(Vector3(s * 7.1, 2, .5), Vector3(.2, 4.2, 11.4), w); for i in 5: m.box(Vector3(s * 6.9, 2, -4 + i * 2.4), Vector3(.25, 4.2, .3), g, Basis.IDENTITY, .06)
	m.box(Vector3(0, 2, 6.1), Vector3(14.4, 4.2, .2), w); m.box(Vector3(0, 1.2, 5.98), Vector3(1.8, 2.4, .1), g, Basis.IDENTITY, .05); m.box(Vector3(0, 1.2, 5.92), Vector3(.05, 2.2, .02), d)
	m.box(Vector3(0, .25, -5.1), Vector3(14.4, .6, .3), g, Basis.IDENTITY, .05); m.box(Vector3(0, 3.85, -5.1), Vector3(14.4, .4, .3), g, Basis.IDENTITY, .05); for i in 6: m.box(Vector3(-7 + i * 2.8, 2.1, -5.1), Vector3(.1, 3.4, .16), d, Basis.IDENTITY, .02)
	for s in [-1, 1]: # 소파, 화분, 탁자
		m.box(Vector3(s * 3.2, .25, -3.6), Vector3(2.6, .4, .9), Color(.25, .3, .5), Basis.IDENTITY, .1); m.box(Vector3(s * 3.2, .62, -3.15), Vector3(2.6, .5, .2), Color(.25, .3, .5), Basis.IDENTITY, .08); m.cyl(Vector3(s * 3.2, 0, -4.4), Vector3(s * 3.2, .42, -4.4), .32, 16, g); m.cone(Vector3(s * 6.2, 0, -4.2), Vector3(s * 6.2, .6, -4.2), .28, .36, 12, w)
		for i in 14: var a := i * 2.4; var h := .6 + i * .1; var q := Vector3(s * 6.2, h, -4.2); m.quad2(q, q + Vector3(cos(a) * .3, .16, sin(a) * .3), q + Vector3(cos(a) * .6, .02, sin(a) * .6), q + Vector3(cos(a + .4) * .3, .1, sin(a + .4) * .3), Color(.18, .5, .24))
	m.cyl(Vector3(0, 0, .2), Vector3(0, .75, .2), .7, 28, g); m.cyl(Vector3(0, .75, .2), Vector3(0, .8, .2), .85, 28, d)
	m.box(Vector3(5.2, .55, 3.6), Vector3(.6, 1.1, 3.6), Color(.35, .22, .14), Basis.IDENTITY, .05); m.box(Vector3(5.2, 1.13, 3.6), Vector3(.8, .06, 3.8), d); for i in 8: m.cyl(Vector3(6.75, 1.5 + .5 * (i / 4), 2.4 + (i % 4) * .6), Vector3(6.75, 1.8 + .5 * (i / 4), 2.4 + (i % 4) * .6), .06, 8, Color.from_hsv(i * .13, .6, .9)); m.box(Vector3(6.85, 1.48, 3.3), Vector3(.3, .04, 2.6), g); m.box(Vector3(6.85, 1.98, 3.3), Vector3(.3, .04, 2.6), g)
	for k in [["mission", "의뢰 게시판", -4.6], ["cargo", "거래소", -1.6], ["up", "함선 개조", 1.6]]:
		var x: float = k[2]; m.box(Vector3(x, .5, 4.9), Vector3(.7, 1.0, .5), d, Basis.IDENTITY, .06); kiosks.append({"id": k[0], "label": k[1], "pos": Vector3(x, 0, 4.4)})
	m.cur = 1
	for i in 3: m.box(Vector3(-4.6 + i * 4.6, 3.98, .5), Vector3(.12, .02, 9), Color(1, .92, .8)); 
	for s in [-1, 1]: m.box(Vector3(s * 6.95, .2, .5), Vector3(.02, .05, 11), Color(.3, .7, 1))
	m.torus(Vector3(0, .81, .2), Basis(Vector3.RIGHT, PI / 2), .8, .012, 40, 4, Color(.4, .85, 1)); for k in kiosks: m.box(k.pos + Vector3(0, 1.02, .5), Vector3(.62, .02, .42), Color(.15, .5, .7)); m.box(Vector3(0, 2.6, 5.95), Vector3(1.2, .2, .02), Color(.15, .85, .4))
	m.add_to(self, mats, false)
	for k in kiosks: U.label(self, k.label, .22, k.pos + Vector3(0, 1.75, .8), Color(1, .85, .5)).rotation.y = PI
	U.label(self, nm, .42, Vector3(0, 3.35, 5.85), Color(.8, .95, 1)).rotation.y = PI; U.label(self, "출항", .15, Vector3(0, 2.6, 5.9), Color(0, .1, .05)).rotation.y = PI
	holo = Node3D.new(); holo.position = Vector3(0, 1.45, .2); add_child(holo); var v := PackedVector3Array(); var c := PackedColorArray(); var u := PackedVector2Array(); var r := U.rng(4)
	for i in 2600: var a := r.randf_range(0, 7.5); var q := .06 + a * .085; var th := a + (PI if i % 2 else 0.0) + r.randfn(0, .28); v.append(Vector3(cos(th) * q, r.randfn(0, .02) * (1.2 - q), sin(th) * q)); c.append(Color(1, .85, .6).lerp(Color(.45, .65, 1), q / .7)); u.append(Vector2.ZERO)
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_COLOR] = c; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, arr); var pm := StandardMaterial3D.new(); pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; pm.vertex_color_use_as_albedo = true; pm.use_point_size = true; pm.point_size = 2.5; pm.albedo_color = Color(.3, .3, .3); pm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; U.inst(holo, am, pm)
	for i in 3:
		var b := MB.new(); var bc: Color = [Color(.95, .95, .97), Color(.95, .6, .25), Color(.4, .7, .9)][i]; b.sphere(Vector3(0, .55, 0), Vector3(.27, .33, .25), bc, 9); b.sphere(Vector3(0, 1.02, 0), Vector3(.24, .2, .21), bc, 9); b.sphere(Vector3(0, 1.02, -.07), Vector3(.2, .14, .16), Color(.05, .06, .09), 8); b.cyl(Vector3(0, 1.2, 0), Vector3(0, 1.34, 0), .01, 5, g); for s in [-1, 1]: b.path([Vector3(s * .26, .65, 0), Vector3(s * .37, .48, -.05), Vector3(s * .33, .32, -.2)], .035, 6, d)
		b.cur = 1; b.sphere(Vector3(0, 1.36, 0), Vector3.ONE * .03, Color(1, .5, .2), 4); for s in [-1, 1]: b.sphere(Vector3(s * .07, 1.03, -.215), Vector3(.028, .04, .02), Color(.4, .95, 1), 5)
		b.cone(Vector3(0, .24, 0), Vector3(0, .1, 0), .16, .05, 12, Color(.3, .7, 1), false); var n := Node3D.new(); add_child(n); b.add_to(n, mats, false); n.position = [Vector3(5.9, 0, 3.2), Vector3(-2.5, 0, 0), Vector3(2, 0, 2)][i]; bots.append({"n": n, "to": n.position, "fix": i == 0, "talk": 0.0})
	for p in [Vector3(-3.5, 3.3, 1.5), Vector3(3.5, 3.3, 1.5)]: var l := OmniLight3D.new(); l.position = p; l.light_color = Color(1, .92, .82); l.light_energy = .9; l.omni_range = 8; add_child(l)

func tick(dt: float, head: Vector3) -> void:
	_t += dt; holo.rotation.y = _t * .12; holo.rotation.x = .25
	for b in bots:
		var n: Node3D = b.n; var d := head - n.position; d.y = 0; b.talk = maxf(b.talk - dt, 0)
		if d.length() < 1.9:
			n.rotation.y = lerp_angle(n.rotation.y, atan2(-d.x, -d.z), minf(dt * 4, 1)); if b.talk <= 0: b.talk = 14.0; G.say("로봇: " + TALK[randi() % TALK.size()], Color(.7, 1, .9)); Sfx.play("scan", -14, 1.8)
		elif not b.fix:
			var e: Vector3 = b.to - n.position; e.y = 0
			if e.length() < .2: b.to = Vector3(randf_range(-5.5, 4), 0, randf_range(-2, 3.6)); if Vector2(b.to.x, b.to.z - .2).length() < 1.5: b.to.x += 2.5
			else: n.position += e.normalized() * dt * .6; n.rotation.y = lerp_angle(n.rotation.y, atan2(-e.x, -e.z), minf(dt * 2, 1))
		n.position.y = .05 + sin(_t * 2 + n.position.x) * .03
