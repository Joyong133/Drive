extends Node3D
## 3차원에 띄우는 2차원 판. 안쪽 화면은 바뀔 때만 다시 그린다.
var vp: SubViewport; var ui: Control; var q: MeshInstance3D; var sz: Vector2; var wm: float; var on := false
func setup(u: Control, px: Vector2i, width_m: float):
	ui = u; sz = px; wm = width_m; vp = SubViewport.new(); vp.size = px; vp.transparent_bg = true; vp.disable_3d = true; vp.gui_disable_input = true; vp.render_target_update_mode = SubViewport.UPDATE_DISABLED; add_child(vp); u.size = px; vp.add_child(u); u.dirty = func(): vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	var m := QuadMesh.new(); m.size = Vector2(width_m, width_m * sz.y / sz.x); var s := StandardMaterial3D.new(); s.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; s.albedo_texture = vp.get_texture(); s.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; s.cull_mode = BaseMaterial3D.CULL_DISABLED; s.no_depth_test = true; s.render_priority = 20
	q = MeshInstance3D.new(); q.mesh = m; q.material_override = s; q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(q); visible = false
func show_at(t: Transform3D): global_transform = t; on = true; visible = true; ui.redo()
func hide_it(): on = false; visible = false
func hit(o: Vector3, d: Vector3) -> Variant:      # 레이저가 닿은 화면 좌표(없으면 null)
	var t := global_transform.affine_inverse(); var a := t * o; var b := t.basis * d
	if b.z > -1e-4: return null
	var s := -a.z / b.z; var p := a + b * s; var u := Vector2(p.x / wm + .5, .5 - p.y / (wm * sz.y / sz.x))
	return [u * sz, s] if u.x > -.02 and u.y > -.02 and u.x < 1.02 and u.y < 1.02 else null
