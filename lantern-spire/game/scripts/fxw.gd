class_name FxW extends Node3D
## Pooled visual effects for one stage: sparks, rings, numbers, flashes, slash trail, ground marks.
var sp: Array[CPUParticles3D] = []; var si := 0; var nums: Array[Label3D] = []; var ni := 0; var fl: Array[MeshInstance3D] = []; var fi := 0; var rg: Array[MeshInstance3D] = []; var ri := 0
static var body: Font; static var title: Font
static func fonts() -> void:
	if body == null: body = load("res://assets/fonts/body.ttf"); title = load("res://assets/fonts/title.ttf")
static func label(s: int, px := .0022, f: Font = null, bill := true) -> Label3D:
	fonts(); var l := Label3D.new(); l.font = f if f else body; l.font_size = s; l.outline_size = maxi(4, s / 6); l.outline_modulate = Color(.03, .03, .06, .85); l.pixel_size = px; l.no_depth_test = true; l.render_priority = 20; l.outline_render_priority = 19; l.shaded = false; l.double_sided = true
	if bill: l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	return l
func _init() -> void:
	for k in 12:
		var p := CPUParticles3D.new(); p.emitting = false; p.one_shot = true; p.amount = 16; p.lifetime = .5; p.explosiveness = 1.0; p.local_coords = false; p.direction = Vector3.UP; p.spread = 70; p.gravity = Vector3(0, -7, 0); p.initial_velocity_min = 1.5; p.initial_velocity_max = 5.0; var q := QuadMesh.new(); q.size = Vector2.ONE * .07; p.mesh = q; p.scale_amount_min = .4; p.scale_amount_max = 1.2; var c := Curve.new(); c.add_point(Vector2(0, 1)); c.add_point(Vector2(1, 0)); p.scale_amount_curve = c; p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(p); sp.append(p)
	for k in 14: var l := label(64, .0022); l.visible = false; add_child(l); nums.append(l)
	for k in 10: var m := Fx.halo(Vector3.ZERO, 1.0, Color.WHITE); m.material_override = m.material_override.duplicate(); m.visible = false; add_child(m); fl.append(m)
	var ring := PlaneMesh.new(); ring.size = Vector2(2, 2)
	for k in 10: var m := MeshInstance3D.new(); m.mesh = ring; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/ring.gdshader"); m.material_override = sm; m.visible = false; m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(m); rg.append(m)
func sparks(p: Vector3, c: Color, dir := Vector3.UP, speed := 4.0, size := .07, life := .5, grav := -7.0, spread := 70.0) -> void:
	var s := sp[si]; si = (si + 1) % sp.size(); s.emitting = false; s.global_position = p; s.direction = dir; s.spread = spread; s.initial_velocity_min = speed * .3; s.initial_velocity_max = speed; s.lifetime = life; s.gravity.y = grav; (s.mesh as QuadMesh).size = Vector2.ONE * size; s.material_override = Fx.dot(c); s.restart(); s.emitting = true
func flash(p: Vector3, size: float, c: Color, t := .18) -> void:
	var m := fl[fi]; fi = (fi + 1) % fl.size(); var mt: StandardMaterial3D = m.material_override; m.global_position = p; m.visible = true; mt.albedo_color = c; m.scale = Vector3.ONE * size * .5; var w := create_tween().set_parallel(); w.tween_property(m, "scale", Vector3.ONE * size, t).set_ease(Tween.EASE_OUT); w.tween_property(mt, "albedo_color", Color(0, 0, 0), t); w.chain().tween_callback(m.hide)
## Expanding ground ring.
func ring(p: Vector3, r: float, c: Color, t := .45) -> void:
	var m := rg[ri]; ri = (ri + 1) % rg.size(); var mt: ShaderMaterial = m.material_override; m.global_position = p + Vector3.UP * .06; m.visible = true; m.scale = Vector3.ONE * r * .2; mt.set_shader_parameter("col", c); mt.set_shader_parameter("mode", 0); var w := create_tween().set_parallel(); w.tween_property(m, "scale", Vector3.ONE * r, t).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUART); w.tween_method(func(v: float): mt.set_shader_parameter("k", v), 0.0, 1.0, t); w.chain().tween_callback(m.hide)
func number(p: Vector3, v: float, kind := 0) -> void:   # 0 normal, 1 weak/crit, 2 stagger, 3 player hurt, 4 heal
	var l := nums[ni]; ni = (ni + 1) % nums.size(); var s := str(int(round(v)))
	if v >= 10000: s = "%.1f만" % (v / 10000.0)
	l.text = s + ("!" if kind in [1, 2] else ""); l.modulate = [Color(1, .97, .9), Color(1, .74, .22), Color(1, .42, .22), Color(1, .25, .25), Color(.5, 1, .55)][kind]; l.global_position = p + Vector3(randf_range(-.12, .12), .1, randf_range(-.12, .12)); l.visible = true; l.scale = Vector3.ONE * [1.0, 1.35, 1.5, 1.1, 1.2][kind] * .46; var c := get_viewport().get_camera_3d(); var dd := 1.0
	if c: dd = clampf(c.global_position.distance_to(p) * .45, .7, 4.0)
	l.scale *= dd; var w := create_tween().set_parallel(); w.tween_property(l, "global_position:y", l.global_position.y + .45 * dd, .75).set_ease(Tween.EASE_OUT); w.tween_property(l, "scale", l.scale * 1.6, .10); w.chain().tween_property(l, "modulate:a", 0.0, .2); w.chain().tween_callback(l.hide)
