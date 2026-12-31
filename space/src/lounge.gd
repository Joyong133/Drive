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

func build(_mats: Array, nm: String) -> void:
	## 모델은 tools/build_lounge.py 가 만들고 조명을 구워 둔 것
	var hm := Ship.hull(); hm.set_shader_parameter("strip", Vector4(4.0, 4.6, .08, 0.0)); hm.set_shader_parameter("strip_z", Vector2(-4.7, 5.7)); hm.set_shader_parameter("split", -99.0); hm.set_shader_parameter("lamp", 1.55); hm.set_shader_parameter("gloss", .55)
	var dm := Ship.decal(); dm.set_shader_parameter("split", -99.0); dm.set_shader_parameter("lamp", 1.25)
	var lm := U.shader_mat("res://shaders/lit.gdshader"); lm.set_shader_parameter("split", -99.0); lm.set_shader_parameter("lamp", 1.1); lm.set_shader_parameter("rough", .3)
	var em := StandardMaterial3D.new(); em.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; em.vertex_color_use_as_albedo = true; em.vertex_color_is_srgb = true
	var part := func(p: Node3D, n: String, mt: Material) -> MeshInstance3D: var mi := U.inst(p, load("res://assets/mesh/%s.res" % n), mt); mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return mi
	part.call(self, "lounge", hm); part.call(self, "lounge_d", dm); (part.call(self, "lounge_shadow", hm) as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	for k in [["mission", "의뢰 게시판", -4.6], ["cargo", "거래소", -1.6], ["up", "함선 개조", 1.6]]: kiosks.append({"id": k[0], "label": k[1], "pos": Vector3(k[2], 0, 4.4)}); U.label(self, k[1], .15, Vector3(k[2], 1.98, 5.085), Color(1, .85, .5)).rotation.y = PI
	U.label(self, nm, .30, Vector3(0, 3.48, 5.95), Color(.8, .95, 1)).rotation.y = PI
	for q in [["potted_plant_04", Vector3(-6.35, .5, -4.15), 3.6], ["calathea_orbifolia_01", Vector3(6.35, .25, -4.15), 2.0], ["anthurium_botany_01", Vector3(-6.3, .25, 5.35), 2.0], ["calathea_orbifolia_01", Vector3(6.35, .22, .9), 1.7]]:
		var pm := U.shader_mat("res://shaders/potted.gdshader"); pm.set_shader_parameter("tex", U.tex2("res://assets/tex/pl_%s.webp" % q[0])); var pi: MeshInstance3D = part.call(self, q[0] + "_0", pm); pi.position = q[1]; pi.scale = Vector3.ONE * q[2]
	holo = Node3D.new(); holo.position = Vector3(0, 1.45, .2); add_child(holo); var v := PackedVector3Array(); var c := PackedColorArray(); var u := PackedVector2Array(); var r := U.rng(4)
	for i in 2600: var a := r.randf_range(0, 7.5); var q := .06 + a * .085; var th := a + (PI if i % 2 else 0.0) + r.randfn(0, .28); v.append(Vector3(cos(th) * q, r.randfn(0, .02) * (1.2 - q), sin(th) * q)); c.append(Color(1, .85, .6).lerp(Color(.45, .65, 1), q / .7)); u.append(Vector2.ZERO)
	var arr := []; arr.resize(Mesh.ARRAY_MAX); arr[Mesh.ARRAY_VERTEX] = v; arr[Mesh.ARRAY_COLOR] = c; var am := ArrayMesh.new(); am.add_surface_from_arrays(Mesh.PRIMITIVE_POINTS, arr); var pm := StandardMaterial3D.new(); pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; pm.vertex_color_use_as_albedo = true; pm.use_point_size = true; pm.point_size = 2.5; pm.albedo_color = Color(.15, .15, .15); pm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; U.inst(holo, am, pm)
	for i in 3:
		var n := Node3D.new(); add_child(n); part.call(n, "bot_%d" % i, lm); part.call(n, "bot_%d_e" % i, em); n.position = [Vector3(5.9, 0, 3.2), Vector3(-2.5, 0, 0), Vector3(2, 0, 2)][i]; bots.append({"n": n, "to": n.position, "fix": i == 0, "talk": 0.0})

func tick(dt: float, head: Vector3) -> void:
	_t += dt; holo.rotation.y = _t * .12; holo.rotation.x = .25
	for b in bots:
		var n: Node3D = b.n; var d := head - n.position; d.y = 0; b.talk = maxf(b.talk - dt, 0)
		if d.length() < 1.9:
			n.rotation.y = lerp_angle(n.rotation.y, atan2(-d.x, -d.z), minf(dt * 4, 1)); if b.talk <= 0: b.talk = 14.0; G.say("로봇: " + TALK[randi() % TALK.size()], Color(.7, 1, .9)); Sfx.play("scan", -14, 1.8)
		elif not b.fix:
			var e: Vector3 = b.to - n.position; e.y = 0
			if e.length() < .2:
				b.to = Vector3(randf_range(-5.5, 4), 0, randf_range(-2, 3.6)); if Vector2(b.to.x, b.to.z - .2).length() < 1.5: b.to.x += 2.5
			else: n.position += e.normalized() * dt * .6; n.rotation.y = lerp_angle(n.rotation.y, atan2(-e.x, -e.z), minf(dt * 2, 1))
		n.position.y = .05 + sin(_t * 2 + n.position.x) * .03
