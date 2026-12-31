class_name Ship
extends Node3D
## 함선 "나래호": 조종석 + 객실 + 외부 모델. 앞 = -Z, 바닥 y=0, 좌석 머리 (0,1.25,0)
const SEAT := Vector3(0, 1.22, .02)
const THR := Vector3(-.47, .74, -.34)
const STK := Vector3(.45, .74, -.34)
var mats: Array = []
var body_mat: StandardMaterial3D
var throttle_node: Node3D
var stick_node: Node3D
var throttle := 0.0                # -0.2..1
var stick := Vector3.ZERO          # pitch, yaw, roll (-1..1)
var buttons: Array = []            # {node,pos,id,label,t,mesh}
var dash: VRPanel
var orrery: Node3D
var _orb: Array = []
var ambient: OmniLight3D
var cabin_light: OmniLight3D
var lamp_on := false
var toys: Array = []
var gear: Node3D
var flames: Array = []
var boost := 0.0
var zero_g := true
var shelf: Node3D
var ext: Node3D
const PAINT := [Color(.93, .94, .97), Color(.95, .5, .15), Color(.12, .14, .2), Color(.85, .2, .25), Color(.2, .6, .9), Color(.95, .8, .3)]

func _ready() -> void:
	body_mat = StandardMaterial3D.new(); body_mat.vertex_color_use_as_albedo = true; body_mat.vertex_color_is_srgb = true; body_mat.roughness = .62; body_mat.metallic = .12; body_mat.albedo_texture = load("res://assets/tex/metal.png"); body_mat.uv1_triplanar = true; body_mat.uv1_scale = Vector3.ONE * .7; body_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var em := StandardMaterial3D.new(); em.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; em.vertex_color_use_as_albedo = true; em.vertex_color_is_srgb = true; em.cull_mode = BaseMaterial3D.CULL_DISABLED
	mats = [body_mat, em, U.shader_mat("res://shaders/glass.gdshader", 8)]; rebuild(); _controls(); _toys()
	ambient = OmniLight3D.new(); ambient.position = Vector3(0, 1.35, -.75); ambient.light_color = Color(.55, .8, 1); ambient.light_energy = .38; ambient.omni_range = 2.2; add_child(ambient)
	cabin_light = OmniLight3D.new(); cabin_light.position = Vector3(0, 2.0, 3); cabin_light.light_color = Color(1, .86, .68); cabin_light.light_energy = .8; cabin_light.omni_range = 4.2; add_child(cabin_light)

func rebuild() -> void:
	if ext: ext.queue_free()
	ext = Node3D.new(); add_child(ext); var m := MB.new(); var w: Color = PAINT[0]; var ac: Color = PAINT[1 + int(G.d.paint) % (PAINT.size() - 1)]; var d := Color(.20, .22, .27); var dd := Color(.11, .12, .15); var g := Color(.55, .58, .63)
	# ---- 바닥/객실 벽 (두꺼운 상자라 안팎이 모두 보인다)
	m.box(Vector3(0, -.06, 2.1), Vector3(2.7, .12, 6.4), d); for i in 9: m.box(Vector3(0, .006, .9 + i * .52), Vector3(1.5, .012, .44), Color(.27, .29, .34), Basis.IDENTITY, .01)
	for s in [-1, 1]:
		var x: float = s * 1.36
		m.box(Vector3(x, .5, 2.95), Vector3(.14, 1.1, 4.7), w, Basis.IDENTITY, .03); m.box(Vector3(x * .985, .95, 2.95), Vector3(.1, .1, 4.6), ac); m.box(Vector3(s * 1.27, .13, 2.95), Vector3(.06, .1, 4.6), dd)
		for z in [.68, 2.1, 3.55, 5.22]: m.box(Vector3(x, 1.4, z), Vector3(.14, .84, .3), w, Basis.IDENTITY, .04)
		m.box(Vector3(s * 1.18, 1.98, 2.95), Vector3(.12, .55, 4.7), w, Basis(Vector3(0, 0, 1), s * .75), .03); m.box(Vector3(x, 1.4, 4.4), Vector3(.12, .84, 1.5), w)
		for z in [1.4, 2.83]: for q in [[.0, .41, 1.2, .05], [.0, -.39, 1.2, .05]]: m.box(Vector3(s * 1.3, 1.4 + q[1], z), Vector3(.1, q[3], q[2]), g, Basis.IDENTITY, .015)
		# 조종석 옆벽 + 콘솔
		m.box(Vector3(s * 1.02, .4, -.35), Vector3(.12, .9, 1.9), w, Basis.IDENTITY, .03); m.box(Vector3(s * 1.0, .87, -.35), Vector3(.2, .06, 1.9), dd, Basis.IDENTITY, .02); m.box(Vector3(s * 1.19, .5, .62), Vector3(.45, 1.1, .12), w)
		m.box(Vector3(s * .47, .32, -.3), Vector3(.26, .66, .62), d, Basis.IDENTITY, .04); m.box(Vector3(s * .47, .665, -.3), Vector3(.24, .03, .6), dd, Basis.IDENTITY, .01)
		m.box(Vector3(s * .8, .62, -.4), Vector3(.3, .05, 1.1), d, Basis(Vector3(0, 0, 1), s * .2), .02)
	m.box(Vector3(0, 2.2, 1.0), Vector3(1.75, .1, .9), w); m.box(Vector3(0, 2.2, 4.0), Vector3(1.75, .1, 2.7), w)
	for s in [-1, 1]: m.box(Vector3(s * .68, 2.2, 2.05), Vector3(.4, .1, 1.3), w)
	# 조종석-객실 문틀
	for s in [-1, 1]: m.box(Vector3(s * .95, 1.5, .62), Vector3(.5, 1.5, .1), d, Basis.IDENTITY, .03); m.box(Vector3(s * .69, 1.1, .56), Vector3(.03, 1.9, .02), ac)
	m.box(Vector3(0, 2.12, .62), Vector3(1.5, .2, .1), d, Basis.IDENTITY, .03)
	# 뒷벽 + 에어록
	m.box(Vector3(-.98, 1.05, 5.3), Vector3(.75, 2.3, .14), w); m.box(Vector3(.98, 1.05, 5.3), Vector3(.75, 2.3, .14), w); m.box(Vector3(0, 2.05, 5.3), Vector3(1.3, .4, .14), w); m.box(Vector3(0, .95, 5.34), Vector3(1.22, 1.85, .08), g, Basis.IDENTITY, .05); m.box(Vector3(0, 1.0, 5.29), Vector3(.05, 1.6, .02), dd)
	for i in 6: m.box(Vector3(-.5 + i * .2, .12, 5.285), Vector3(.1, .12, .02), Color(.95, .75, .1) if i % 2 else dd, Basis(Vector3(0, 0, 1), .5))
	# ---- 좌석
	m.box(Vector3(0, .42, .1), Vector3(.52, .14, .5), d, Basis.IDENTITY, .06); m.box(Vector3(0, .82, .38), Vector3(.5, .78, .13), d, Basis(Vector3.RIGHT, .12), .06); m.box(Vector3(0, 1.3, .46), Vector3(.28, .2, .1), ac, Basis(Vector3.RIGHT, .12), .04); m.cone(Vector3(0, 0, .15), Vector3(0, .38, .12), .24, .12, 10, dd)
	for s in [-1, 1]: m.box(Vector3(s * .27, .5, .12), Vector3(.08, .16, .46), dd, Basis.IDENTITY, .03); m.box(Vector3(s * .14, .86, .305), Vector3(.05, .62, .02), Color(.6, .15, .12), Basis(Vector3.RIGHT, .12))
	# ---- 대시보드
	m.box(Vector3(0, .62, -.98), Vector3(1.9, .42, .2), d, Basis.IDENTITY, .05); m.box(Vector3(0, .80, -.86), Vector3(1.02, .04, .34), dd, Basis(Vector3.RIGHT, .62), .015); m.box(Vector3(0, .935, -1.03), Vector3(1.95, .05, .28), d, Basis.IDENTITY, .02)
	for s in [-1, 1]: m.box(Vector3(s * .74, .80, -.78), Vector3(.5, .04, .34), dd, Basis(Vector3.UP, -s * .45) * Basis(Vector3.RIGHT, .55), .015)
	for i in 26: m.box(Vector3(-.9 + .072 * i, .967, -.95 - .04 * (i % 2)), Vector3(.03, .008, .012), g)
	m.box(Vector3(0, .3, -.9), Vector3(.9, .5, .1), dd); for s in [-1, 1]: m.box(Vector3(s * .17, .14, -.72), Vector3(.15, .04, .24), g, Basis(Vector3.RIGHT, .5), .01)
	# ---- 캐노피 뼈대
	var arc := func(z: float, rx: float, y0: float, ry: float, r: float, c: Color) -> void:
		var pts := []; for i in 13: var a := PI * i / 12.0; pts.append(Vector3(cos(a) * rx, y0 + sin(a) * ry, z))
		m.path(pts, r, 6, c)
	arc.call(.5, 1.06, .88, 1.25, .055, d); arc.call(-.45, 1.04, .88, 1.08, .024, g)
	for s in [-1, 1]:
		var pts := []; for i in 9: var u := i / 8.0; pts.append(Vector3(s * lerpf(.62, .5, u), .88 + sqrt(maxf(1.0 - u * u, 0)) * 1.02 + .02, lerpf(.5, -1.95, u)))
		m.path(pts, .026, 6, d); m.path([Vector3(s * 1.06, .9, .5), Vector3(s * 1.04, .9, -.9), Vector3(s * .52, .9, -1.95)], .035, 6, d)
	m.path([Vector3(-.52, .9, -1.95), Vector3(.52, .9, -1.95)], .035, 6, d)
	# ---- 기수/동체 외부
	var ring := func(z: float, w2: float, y0: float, y1: float) -> PackedVector3Array:
		return PackedVector3Array([Vector3(w2, y0 + .12, z), Vector3(w2, y1 - .1, z), Vector3(w2 * .8, y1, z), Vector3(-w2 * .8, y1, z), Vector3(-w2, y1 - .1, z), Vector3(-w2, y0 + .12, z), Vector3(-w2 * .7, y0, z), Vector3(w2 * .7, y0, z)])
	m.loft([ring.call(-1.28, 1.08, -.12, .86), ring.call(-2.2, .95, -.1, .8), ring.call(-3.4, .62, .0, .66), ring.call(-4.4, .25, .16, .5), ring.call(-4.9, .06, .28, .4)], [w, w, ac, w, dd]); m.loft([ring.call(5.3, 1.42, -.5, -.05), ring.call(1.5, 1.5, -.62, -.05), ring.call(-1.28, 1.08, -.3, -.05), ring.call(-2.4, .7, -.15, -.02)], [d, d, d, d])
	for s in [-1, 1]:
		var A := Vector3(s * 1.42, .15, .9); var B := Vector3(s * 1.42, .15, 5.0); var C := Vector3(s * 5.6, -.12, 5.4); var D := Vector3(s * 5.6, -.12, 4.3); var u := Vector3(0, .1, 0)
		m.quad2(A + u, B + u, C + u * .3, D + u * .3, w); m.quad2(A - u, B - u, C - u * .3, D - u * .3, d); m.quad2(A + u, A - u, D - u * .3, D + u * .3, ac); m.quad2(B + u, B - u, C - u * .3, C + u * .3, ac); m.quad2(D + u * .3, D - u * .3, C - u * .3, C + u * .3, ac)
		m.quad2(Vector3(s * 5.55, -.1, 4.4), Vector3(s * 5.55, -.1, 5.4), Vector3(s * 5.8, 1.0, 5.9), Vector3(s * 5.8, 1.0, 5.4), ac); m.quad2(Vector3(s * 2.1, .32, 2.9), Vector3(s * 3.6, .22, 3.8), Vector3(s * 3.6, .22, 4.1), Vector3(s * 2.1, .32, 3.4), ac)
		m.cone(Vector3(s * 2.0, .75, 2.7), Vector3(s * 2.0, .75, 3.4), .36, .55, 16, g); m.cyl(Vector3(s * 2.0, .75, 3.4), Vector3(s * 2.0, .75, 5.6), .55, 16, w); m.cone(Vector3(s * 2.0, .75, 5.6), Vector3(s * 2.0, .75, 6.3), .55, .42, 16, dd, false); m.torus(Vector3(s * 2.0, .75, 4.2), Basis.IDENTITY, .56, .05, 18, 5, ac); m.box(Vector3(s * 1.62, .72, 4.4), Vector3(.5, .3, 1.8), d)
		m.quad2(Vector3(s * .9, 2.2, 3.9), Vector3(s * .9, 2.2, 5.4), Vector3(s * 1.5, 3.4, 6.1), Vector3(s * 1.5, 3.4, 5.5), w)
	m.cyl(Vector3(0, 2.25, 3.4), Vector3(0, 2.7, 3.5), .03, 6, g); m.box(Vector3(0, -.45, 6.1), Vector3(1.2, .06, 2.0), g, Basis(Vector3.RIGHT, .52))
	# ---- 객실 가구
	m.box(Vector3(-.86, .38, 4.2), Vector3(.8, .3, 1.9), g, Basis.IDENTITY, .04); m.box(Vector3(-.86, .57, 4.2), Vector3(.74, .1, 1.84), Color(.25, .35, .55), Basis.IDENTITY, .04); m.box(Vector3(-.86, .66, 4.95), Vector3(.5, .1, .3), Color(.9, .9, .92), Basis.IDENTITY, .04)
	m.box(Vector3(1.05, .45, 4.1), Vector3(.5, .9, 2.0), d, Basis.IDENTITY, .03); m.box(Vector3(1.05, .92, 4.1), Vector3(.54, .04, 2.04), g); for i in 4: m.box(Vector3(.795, .45, 3.35 + i * .5), Vector3(.02, .7, .46), Color(.3, .33, .4), Basis.IDENTITY, .008)
	m.box(Vector3(1.12, 1.1, 4.75), Vector3(.3, .34, .3), dd, Basis.IDENTITY, .03); m.cyl(Vector3(.95, .95, 4.75), Vector3(.95, 1.03, 4.75), .035, 10, Color(.9, .9, .9)); m.box(Vector3(1.28, 1.35, 4.1), Vector3(.12, .03, 1.2), g)
	m.cone(Vector3(-1.1, .0, 1.05), Vector3(-1.1, .3, 1.05), .12, .16, 10, Color(.8, .45, .3)); for i in 9: var a := TAU * i / 9; var q := Vector3(-1.1, .3, 1.05); var e := Vector3(cos(a) * .16, .28 + .14 * (i % 3), sin(a) * .16); m.quad2(q, q + e * .5 + Vector3(.03, 0, .03), q + e, q + e * .5 - Vector3(.03, 0, .03), Color(.2, .55, .25))
	# ---- 발광
	m.cur = 1
	for s in [-1, 1]: m.box(Vector3(s * 1.21, .2, 2.95), Vector3(.012, .025, 4.5), Color(.3, .7, 1)); m.box(Vector3(s * .93, 2.12, 2.95), Vector3(.05, .012, 4.4), Color(1, .87, .7)); m.box(Vector3(s * .905, .9, -.35), Vector3(.008, .012, 1.75), Color(.25, .75, 1)); m.sphere(Vector3(s * 5.82, 1.0, 5.65), Vector3.ONE * .07, Color(1, .15, .1) if s < 0 else Color(.15, 1, .3), 4)
	m.box(Vector3(0, .913, -.885), Vector3(1.7, .006, .008), ac); m.box(Vector3(1.12, 1.16, 4.59), Vector3(.18, .05, .01), Color(.2, 1, .6)); m.box(Vector3(0, 1.9, 5.225), Vector3(.5, .1, .01), Color(.15, .8, .35)); m.box(Vector3(0, .5, -4.72), Vector3(.14, .03, .1), Color(1, .97, .9))
	for s in [-1, 1]: for i in 7: m.box(Vector3(s * (.66 + .05 * (i % 4)), .84 + .03 * (i / 4), -.7), Vector3(.018, .006, .018), [Color(1, .4, .2), Color(.3, 1, .5), Color(.3, .7, 1), Color(1, .85, .3)][(i + (1 if s > 0 else 0)) % 4])
	m.cur = 2
	m.sphere(Vector3(0, .88, .5), Vector3(1.05, 1.23, 1.0), Color.WHITE, 8, 0, .5); for s in [-1, 1]: for z in [1.4, 2.83]: m.quad(Vector3(s * 1.36, 1.0, z - .6), Vector3(s * 1.36, 1.8, z - .6), Vector3(s * 1.36, 1.8, z + .6), Vector3(s * 1.36, 1.0, z + .6), Color.WHITE)
	m.quad(Vector3(-.5, 2.2, 1.4), Vector3(.5, 2.2, 1.4), Vector3(.5, 2.2, 2.7), Vector3(-.5, 2.2, 2.7), Color.WHITE)
	m.add_to(ext, mats); flames.clear()
	for s in [-1, 1]:
		var f := MB.new(); f.cone(Vector3.ZERO, Vector3(0, 0, .8), .4, .3, 14, Color(.5, .8, 1), false, Color(.15, .3, .9)); f.cone(Vector3(0, 0, .8), Vector3(0, 0, 4), .3, 0, 14, Color(.15, .3, .9), false, Color(0, 0, 0)); var fm := StandardMaterial3D.new(); fm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; fm.blend_mode = BaseMaterial3D.BLEND_MODE_ADD; fm.vertex_color_use_as_albedo = true; fm.cull_mode = BaseMaterial3D.CULL_DISABLED; fm.no_depth_test = false; var mi := U.inst(ext, f.build(), fm, Vector3(s * 2.0, .75, 6.1)); flames.append(mi)
	gear = Node3D.new(); ext.add_child(gear); m = MB.new(); for p in [Vector3(0, 0, -2.2), Vector3(1.9, 0, 4), Vector3(-1.9, 0, 4)]: m.cyl(p + Vector3(0, .2, 0), p - Vector3(0, 1.0, 0), .09, 8, g); m.cyl(p - Vector3(0, .95, 0), p - Vector3(0, 1.1, 0), .32, 12, dd)
	m.add_to(gear, mats)

func _controls() -> void:
	var m := MB.new(); var dd := Color(.13, .14, .17); throttle_node = Node3D.new(); add_child(throttle_node); m.cyl(Vector3(0, -.08, 0), Vector3(0, .02, 0), .014, 8, Color(.6, .6, .65)); m.box(Vector3(0, .05, 0), Vector3(.06, .1, .085), dd, Basis.IDENTITY, .02); m.box(Vector3(0, .105, 0), Vector3(.05, .012, .06), Color(.95, .5, .15)); m.add_to(throttle_node, mats, false)
	m = MB.new(); stick_node = Node3D.new(); add_child(stick_node); stick_node.position = STK - Vector3(0, .08, 0); m.cone(Vector3.ZERO, Vector3(0, .04, 0), .05, .03, 12, dd); m.cyl(Vector3(0, .02, 0), Vector3(0, .08, 0), .014, 8, Color(.6, .6, .65)); m.cone(Vector3(0, .07, .003), Vector3(0, .17, -.008), .026, .03, 10, dd); m.box(Vector3(0, .185, -.01), Vector3(.058, .04, .06), dd, Basis.IDENTITY, .012); m.box(Vector3(0, .165, -.04), Vector3(.02, .035, .02), Color(.9, .2, .15)); m.cur = 1; m.box(Vector3(0, .207, -.01), Vector3(.02, .004, .02), Color(1, .6, .2)); m.add_to(stick_node, mats, false)
	# 물리 버튼: 손끝으로 누르거나 레이저+트리거
	var defs := [["auto", "자동항법", Color(.3, .8, 1)], ["action", "실행", Color(1, .7, .2)], ["jump", "점프", Color(.7, .45, 1)], ["menu", "메뉴", Color(.4, 1, .6)], ["scan", "스캔", Color(.3, .9, .9)], ["lamp", "전조등", Color(1, .95, .7)], ["music", "음악", Color(1, .5, .75)], ["stand", "일어서기", Color(.8, .85, .9)]]
	for i in defs.size():
		var side := -1 if i < 4 else 1; var k := i % 4; var b := Basis(Vector3.UP, -side * .45) * Basis(Vector3.RIGHT, .55); var p := Vector3(side * .74, .826, -.78) + b * Vector3((k % 2 - .5) * .2, 0, (k / 2 - .5) * .15); _button(defs[i][0], defs[i][1], defs[i][2], Transform3D(b, p), .055)
	_button("exit", "하선", Color(.3, 1, .5), Transform3D(Basis(Vector3.RIGHT, PI / 2), Vector3(.98, 1.2, 5.2)), .09); _button("coffee", "커피", Color(.9, .6, .3), Transform3D(Basis(Vector3(0, 0, 1), PI / 2), Vector3(.95, 1.17, 4.68)), .03); _button("sit", "조종석 앉기", Color(.3, .8, 1), Transform3D(Basis(Vector3.RIGHT, PI / 2) * Basis(Vector3(0, 1, 0), PI), Vector3(.45, 1.35, .69)), .07)
	dash = VRPanel.make(Vector2i(900, 300), Vector2(.93, .31)); add_child(dash); dash.clickable = false; dash.transform = Transform3D(Basis(Vector3.RIGHT, -.95), Vector3(0, .795, -.772)); dash.quad.material_override.render_priority = 9
	orrery = Node3D.new(); orrery.position = Vector3(0, 1.02, -1.02); add_child(orrery); shelf = Node3D.new(); add_child(shelf)

func _button(id: String, text: String, c: Color, t: Transform3D, r: float) -> void:
	var n := Node3D.new(); n.transform = t; add_child(n); var m := MB.new(); m.cyl(Vector3(0, -.01, 0), Vector3(0, .004, 0), r * .8, 16, Color(.1, .1, .12)); m.cur = 1; m.cyl(Vector3(0, .004, 0), Vector3(0, .014, 0), r * .62, 16, c.darkened(.35)); m.torus(Vector3(0, .01, 0), Basis(Vector3.RIGHT, PI / 2), r * .7, .003, 20, 4, c)
	var mi := m.add_to(n, mats, false); var l := U.label(n, text, .021 if r < .08 else .05, Vector3(0, .017, r * 1.15 if r >= .05 else .05), Color(.85, .95, 1)); l.rotation.x = -PI / 2; l.render_priority = 9; buttons.append({"node": n, "id": id, "r": r, "t": 0.0, "mesh": mi})

func _toys() -> void:
	## 객실 무중력 장난감. 잡아서 던질 수 있다
	for i in 7:
		var m := MB.new(); var r := .07
		match i:
			0: m.sphere(Vector3.ZERO, Vector3.ONE * .09, Color(.2, .45, .85), 8, 0, 1, false, Color(.3, .7, .35))
			1: m.sphere(Vector3.ZERO, Vector3(.07, .055, .08), Color(1, .85, .15), 7); m.sphere(Vector3(0, .07, -.045), Vector3.ONE * .042, Color(1, .85, .15), 6); m.box(Vector3(0, .065, -.095), Vector3(.03, .012, .03), Color(1, .45, .1)); for s in [-1, 1]: m.sphere(Vector3(s * .02, .085, -.08), Vector3.ONE * .007, Color(.02, .02, .02), 3)
			2: m.sphere(Vector3.ZERO, Vector3(.045, .055, .035), Color(.95, .95, .97), 6); m.sphere(Vector3(0, .085, 0), Vector3.ONE * .045, Color(.95, .95, .97), 7); m.sphere(Vector3(0, .085, -.018), Vector3(.034, .03, .032), Color(.95, .7, .2), 6); for s in [-1, 1]: m.cyl(Vector3(s * .045, .03, 0), Vector3(s * .095, .0, -.02), .016, 6, Color(.95, .95, .97)); m.cyl(Vector3(s * .022, -.04, 0), Vector3(s * .03, -.11, 0), .019, 6, Color(.95, .95, .97))
			3: m.box(Vector3.ZERO, Vector3.ONE * .09, Color(.08, .08, .09), Basis.IDENTITY, .004); for f in 6: var ax: Vector3 = [Vector3.RIGHT, Vector3.LEFT, Vector3.UP, Vector3.DOWN, Vector3.BACK, Vector3.FORWARD][f]; var b := m.frame(Vector3.ZERO, ax); for q in 9: m.box(ax * .046 + b * Vector3((q % 3 - 1) * .029, (q / 3 - 1) * .029, 0), Vector3(.025, .025, .004), [Color(.9, .1, .1), Color(1, .5, .05), Color(.95, .95, .95), Color(1, .9, .1), Color(.1, .35, .9), Color(.1, .7, .25)][f], b)
			4: m.cone(Vector3(0, -.09, 0), Vector3(0, .05, 0), .035, .035, 10, Color(.92, .92, .95)); m.cone(Vector3(0, .05, 0), Vector3(0, .12, 0), .035, 0, 10, Color(.85, .15, .15)); for f in 3: var a := TAU * f / 3; m.quad2(Vector3(cos(a), 0, sin(a)) * .034 + Vector3(0, -.02, 0), Vector3(cos(a), 0, sin(a)) * .034 + Vector3(0, -.09, 0), Vector3(cos(a), 0, sin(a)) * .08 + Vector3(0, -.11, 0), Vector3(cos(a), 0, sin(a)) * .07 + Vector3(0, -.07, 0), Color(.85, .15, .15))
			5: m.rock(Vector3.ZERO, Vector3.ONE * .06, 5, Color(.55, .52, .5), 6, .5)
			6: # 우주 고양이
				m.sphere(Vector3.ZERO, Vector3(.085, .08, .14), Color(.92, .6, .3), 8); m.sphere(Vector3(0, .06, -.15), Vector3(.075, .068, .068), Color(.94, .64, .35), 8); r = .13
				for s in [-1, 1]: m.cone(Vector3(s * .042, .11, -.15), Vector3(s * .055, .165, -.15), .024, 0, 4, Color(.9, .55, .28)); m.sphere(Vector3(s * .028, .07, -.212), Vector3(.013, .016, .008), Color(.15, .4, .2), 5); for z in [-.08, .09]: m.cyl(Vector3(s * .05, -.03, z), Vector3(s * .06, -.12, z - .02), .02, 6, Color(.95, .9, .85))
				m.sphere(Vector3(0, .05, -.215), Vector3(.012, .008, .008), Color(.9, .5, .5), 4); m.path([Vector3(0, .02, .13), Vector3(.03, .09, .2), Vector3(.0, .17, .23), Vector3(-.03, .22, .21)], .017, 6, Color(.88, .55, .27))
		var n := Node3D.new(); add_child(n); m.add_to(n, mats, false); n.position = Vector3((-1.0 if i % 2 else 1.0) * randf_range(.5, .8), randf_range(1.0, 1.7), randf_range(1.6, 3.6)); toys.append({"node": n, "v": Vector3(randf(), randf(), randf()) * .06 - Vector3.ONE * .03, "w": Vector3(randf(), randf(), randf()) * .6 - Vector3.ONE * .3, "r": r, "held": false, "cat": i == 6})

func tick_toys(dt: float, acc: Vector3, g: float) -> void:
	for t in toys:
		if t.held: continue
		var n: Node3D = t.node; t.v += (acc + Vector3(0, -g, 0)) * dt; var p := n.position + (t.v as Vector3) * dt; var lo := Vector3(-1.2 + t.r, .03 + t.r, .72 + t.r); var hi := Vector3(1.2 - t.r, 2.1 - t.r, 5.18 - t.r)
		if p.x > .75 and p.z > 3.05 and p.y < .97 + t.r: p.y = .97 + t.r; t.v.y = absf(t.v.y) * .4; t.v *= .97
		for i in 3:
			if p[i] < lo[i]: p[i] = lo[i]; _hit(t, i); 
			elif p[i] > hi[i]: p[i] = hi[i]; _hit(t, i)
		n.position = p
		if (t.w as Vector3).length() > .001: n.rotate((t.w as Vector3).normalized(), (t.w as Vector3).length() * dt)
		if g > .1 and p.y <= lo.y + .01: t.v *= pow(.05, dt); t.w *= pow(.03, dt)

func _hit(t: Dictionary, i: int) -> void:
	if absf(t.v[i]) > .5: Sfx.play("meow" if t.cat else "bounce", -10)
	t.v[i] = -t.v[i] * .55; t.w = (t.w + Vector3(randf() - .5, randf() - .5, randf() - .5) * absf(t.v[i]) * 3.0) * .9

func set_orrery(bodies: Array[Body], cur: Body) -> void:
	for c in orrery.get_children(): c.queue_free()
	_orb.clear(); if bodies.is_empty(): return
	var hm := U.shader_mat("res://shaders/holo.gdshader", 9); var mx := 0.0; for b in bodies: if b.parent and b.parent.is_star(): mx = maxf(mx, b.a)
	var sm := MB.new(); sm.sphere(Vector3.ZERO, Vector3.ONE * .016, Color.WHITE, 6); var mesh := sm.build(); var st := U.shader_mat("res://shaders/holo.gdshader", 9); st.set_shader_parameter("color", Color(1, .8, .4, 1)); U.inst(orrery, mesh, st); var i := 0
	for b in bodies:
		if b.parent == null or not b.parent.is_star(): continue
		var r := .035 + .16 * pow(b.a / mx, .45); var rm := MB.new(); rm.torus(Vector3.ZERO, Basis(Vector3.RIGHT, PI / 2), r, .0006, 40, 3, Color.WHITE); var a := U.inst(orrery, rm.build(), hm); a.rotation.x = b.inc
		var pm := U.shader_mat("res://shaders/holo.gdshader", 10); pm.set_shader_parameter("color", Color(1, .5, .2, 1) if b == cur else Color(b.atm_col.r, b.atm_col.g, b.atm_col.b, 1) if b.atm > .1 else Color(.7, .75, .8, 1)); var o := U.inst(orrery, mesh, pm); o.scale = Vector3.ONE * (.7 if b.is_gas() else .4) * (1.5 if b == cur else 1.0); _orb.append([o, b, r]); i += 1

func update_orrery(fr: Basis) -> void:
	orrery.basis = Basis(Vector3.RIGHT, .35); if _orb.is_empty(): return
	for o in _orb: var b: Body = o[1]; var d := Vector3(b.x - b.parent.x, 0, b.z - b.parent.z).normalized(); o[0].position = d * o[2]

func set_shelf() -> void:
	for c in shelf.get_children(): c.queue_free()
	var i := 0
	for k in G.d.cargo:
		if int(G.d.cargo[k]) > 0 and i < 6: var n := U.inst(shelf, Flora.ore_mesh(k, hash(k)), Structs.mat(), Vector3(1.24, 1.37, 3.6 + i * .19)); n.scale = Vector3.ONE * .09; i += 1

func update_controls(dt: float, thrust: float) -> void:
	throttle_node.position = THR + Vector3(0, 0, .12 - throttle * .24); stick_node.basis = Basis.from_euler(Vector3(stick.x * .35, -stick.y * .4, -stick.z * .35))
	for f in flames.size(): var s := .15 + thrust * (.9 + randf() * .15) + boost * .6; flames[f].scale = Vector3(.8 + thrust * .25, .8 + thrust * .25, maxf(s, .01)); flames[f].visible = thrust > .01
	for b in buttons: b.t = maxf(b.t - dt * 5.0, 0); b.mesh.position.y = -.008 * b.t
