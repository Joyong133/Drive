class_name Panel3D extends Node3D
## A menu that floats in the world. Built from code, driven by a laser pointer (VR) or the mouse.
const W := 1100; const H := 1010; const PX := .00126
var vp: SubViewport; var box: VBoxContainer; var into: VBoxContainer; var quad: MeshInstance3D; var down := false; var last := Vector2(-1, -1); var hov: Control; var pc: PanelContainer; var age := 0.0
func _init() -> void:
	FxW.fonts(); vp = SubViewport.new(); vp.size = Vector2i(W, H); vp.transparent_bg = true; vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS; vp.gui_embed_subwindows = true; vp.disable_3d = true; add_child(vp); var th := Theme.new(); th.default_font = FxW.body; th.default_font_size = 30; pc = PanelContainer.new(); pc.theme = th; pc.size = Vector2(W, H); pc.add_theme_stylebox_override("panel", _box(Color(.045, .045, .075, .95), Color(.85, .62, .32, .8), 28, 3, 40)); vp.add_child(pc); box = VBoxContainer.new(); box.add_theme_constant_override("separation", 12); pc.add_child(box); into = box
	quad = MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2(W, H) * PX; quad.mesh = q; var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.albedo_texture = vp.get_texture(); m.no_depth_test = true; m.render_priority = 40; m.disable_fog = true; m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR; quad.material_override = m; add_child(quad)
func _box(bg: Color, br: Color, r: int, w: int, pad: int) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = bg; s.border_color = br; s.set_border_width_all(w); s.set_corner_radius_all(r); s.set_content_margin_all(pad); s.anti_aliasing = true; return s
func head(a: String, b: String) -> void:
	var l := Label.new(); l.text = a; l.add_theme_font_override("font", FxW.title); l.add_theme_font_size_override("font_size", 62); l.add_theme_color_override("font_color", Color(1, .86, .6)); into.add_child(l)
	if b != "": text(b, 27, Color(.78, .76, .82))
	var s := ColorRect.new(); s.color = Color(.85, .62, .32, .5); s.custom_minimum_size = Vector2(0, 2); into.add_child(s)
func text(t: String, sz := 30, c := Color(.94, .92, .9)) -> Label: var l := Label.new(); l.text = t; l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; l.add_theme_font_size_override("font_size", sz); l.add_theme_color_override("font_color", c); into.add_child(l); return l
func gap(h: int) -> void: var c := Control.new(); c.custom_minimum_size.y = h; into.add_child(c)
func _mk(t: String, f: Callable, hot := false, on := true, sz := 32) -> Button:
	var b := Button.new(); b.text = t; b.focus_mode = Control.FOCUS_NONE; b.disabled = not on; b.add_theme_font_size_override("font_size", sz); b.add_theme_stylebox_override("normal", _box(Color(.45, .26, .10, .95) if hot else Color(.13, .13, .20, .95), Color(1, .75, .4, .9 if hot else .25), 14, 2, 14)); b.add_theme_stylebox_override("hover", _box(Color(.68, .40, .15, 1) if hot else Color(.27, .24, .32, 1), Color(1, .85, .55, 1), 14, 3, 13)); b.add_theme_stylebox_override("pressed", _box(Color(.85, .55, .22), Color(1, .95, .8), 14, 3, 13)); b.add_theme_stylebox_override("disabled", _box(Color(.08, .08, .12, .8), Color(1, 1, 1, .06), 14, 2, 14)); b.add_theme_color_override("font_color", Color(1, .95, .86)); b.add_theme_color_override("font_hover_color", Color.WHITE); b.add_theme_color_override("font_disabled_color", Color(.5, .5, .56)); b.mouse_entered.connect(func(): Sfx.ui("ui_hover", -14))
	if on: b.pressed.connect(func(): Sfx.ui("ui_click", -4); f.call_deferred())
	return b
func btn(t: String, f: Callable, hot := false) -> void: var b := _mk(t, f, hot); b.custom_minimum_size.y = 72; into.add_child(b)
func grid(items: Array, cols: int, sz := 26) -> void:
	var g := GridContainer.new(); g.columns = cols; g.add_theme_constant_override("h_separation", 10); g.add_theme_constant_override("v_separation", 8); into.add_child(g)
	for i in items: var b := _mk(i[0], i[1], i[2], i[3], sz); b.size_flags_horizontal = Control.SIZE_EXPAND_FILL; b.custom_minimum_size.y = 58; g.add_child(b)
func pick(nm: String, op: Array, cur: int, f: Callable) -> void:
	var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 8); into.add_child(r); var l := Label.new(); l.text = nm; l.add_theme_font_size_override("font_size", 27); l.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_child(l); var bs := []
	for i in op.size(): var b := _mk(op[i][0], func(): f.call(i); _mark(bs, i), i == cur, true, 25); b.custom_minimum_size = Vector2(118, 50); bs.append(b); r.add_child(b)
func _mark(bs: Array, k: int) -> void: for i in bs.size(): bs[i].add_theme_stylebox_override("normal", _box(Color(.45, .26, .10, .95) if i == k else Color(.13, .13, .20, .95), Color(1, .75, .4, .9 if i == k else .25), 14, 2, 14))
func scroll() -> void: var s := ScrollContainer.new(); s.size_flags_vertical = Control.SIZE_EXPAND_FILL; s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED; box.add_child(s); into = VBoxContainer.new(); into.size_flags_horizontal = Control.SIZE_EXPAND_FILL; into.add_theme_constant_override("separation", 10); s.add_child(into); s.name = "Scroll"
func endscroll() -> void: into = box
func item(a: String, b: String, t1: String, f1: Callable, on1: bool, t2 := "", f2 := Callable(), on2 := false, hot := false) -> void:
	var p := PanelContainer.new(); p.add_theme_stylebox_override("panel", _box(Color(.20, .14, .09, .9) if hot else Color(.09, .09, .14, .9), Color(1, .75, .4, .5 if hot else .12), 14, 2, 14)); into.add_child(p); var r := HBoxContainer.new(); r.add_theme_constant_override("separation", 12); p.add_child(r); var v := VBoxContainer.new(); v.size_flags_horizontal = Control.SIZE_EXPAND_FILL; r.add_child(v); var l := Label.new(); l.text = a; l.add_theme_font_size_override("font_size", 32); l.add_theme_color_override("font_color", Color(1, .86, .6)); v.add_child(l); var m := Label.new(); m.text = b; m.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; m.add_theme_font_size_override("font_size", 23); m.add_theme_color_override("font_color", Color(.8, .8, .86)); v.add_child(m)
	for q in [[t1, f1, on1], [t2, f2, on2]]: if q[0] != "": var k := _mk(q[0], q[1], false, q[2], 25); k.custom_minimum_size = Vector2(150, 60); k.size_flags_vertical = Control.SIZE_SHRINK_CENTER; r.add_child(k)
func present(pl: Player) -> void:
	var e := pl.eyes(); var f := pl.flat_dir(); var d := 1.55 if Game.xr else 1.25; global_position = e.global_position + f * d + Vector3.DOWN * (.12 if Game.xr else 0.0); if not Game.xr: global_position = e.global_position - e.global_basis.z * d; global_basis = e.global_basis
	else: look_at(global_position + f, Vector3.UP)
	scale = Vector3.ONE * .9; await get_tree().process_frame
	if not box.has_node("Scroll"): pc.size = Vector2(W, 0); await get_tree().process_frame; pc.position.y = maxf(0.0, (H - pc.size.y) * .5)   # shrink to the content
func _process(dt: float) -> void:
	age += dt; scale = scale.lerp(Vector3.ONE, 1.0 - exp(-dt * 14.0)); var pl: Player = Game.player; var o: Vector3; var d: Vector3; var press: bool
	if pl.bot: return
	if Game.xr: var a: Node3D = pl.aim[pl._side("right")]; o = a.global_position; d = -a.global_basis.z; press = pl.ctrl.charge
	else: var m := get_viewport().get_mouse_position(); o = pl.flat_cam.project_ray_origin(m); d = pl.flat_cam.project_ray_normal(m); press = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	var n := global_basis.z.normalized(); var den := d.dot(n); var hit := false; var p := Vector2.ZERO; var w := Vector3.ZERO
	if absf(den) > .001: var t := (global_position - o).dot(n) / den; w = o + d * t; var l := to_local(w); p = Vector2(l.x / PX + W * .5, H * .5 - l.y / PX); hit = t > 0 and p.x >= 0 and p.y >= 0 and p.x < W and p.y < H
	pl.dotm.visible = hit; pl.beam.visible = Game.xr
	if hit: pl.dotm.global_position = w + n * .004
	if Game.xr: var ln := o.distance_to(w) if hit else 2.0; pl.beam.global_transform = Transform3D(Basis.looking_at(d, Vector3.UP).scaled_local(Vector3(1, 1, ln)), o + d * ln * .5)
	if age < .15: down = press; return
	if hit:
		if p.distance_to(last) > .5: var mm := InputEventMouseMotion.new(); mm.position = p; mm.global_position = p; mm.relative = p - last; mm.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0; vp.push_input(mm, true); last = p
		if press != down: var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_LEFT; e.pressed = press; e.position = p; e.global_position = p; e.button_mask = MOUSE_BUTTON_MASK_LEFT if press else 0; vp.push_input(e, true)
	down = press
	var sc := box.get_node_or_null("Scroll") as ScrollContainer   # right stick scrolls long lists
	if sc and Game.xr: var y := (pl.ctl[pl._side("right")] as XRController3D).get_vector2("primary").y; if absf(y) > .3: sc.scroll_vertical -= int(y * 900 * dt)
func _exit_tree() -> void: if Game.player: Game.player.dotm.visible = false; Game.player.beam.visible = false
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]: var sc := box.get_node_or_null("Scroll") as ScrollContainer; if sc: sc.scroll_vertical += 70 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -70
