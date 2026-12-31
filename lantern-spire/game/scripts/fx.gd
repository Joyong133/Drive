class_name Fx
static var cache := {}
static func soft() -> Texture2D:
	if not cache.has("soft"): var g := GradientTexture2D.new(); g.width = 64; g.height = 64; g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(.5, .5); g.fill_to = Vector2(1, .5); var r := Gradient.new(); r.offsets = [0, .25, .6, 1]; r.colors = [Color(1, 1, 1, 1), Color(1, 1, 1, .55), Color(1, 1, 1, .12), Color(1, 1, 1, 0)]; g.gradient = r; cache.soft = g
	return cache.soft
static func dot(c: Color, add := true) -> StandardMaterial3D:
	var k := "dot%s%s" % [c.to_html(), add]
	if not cache.has(k): var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA; m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD if add else BaseMaterial3D.BLEND_MODE_MIX; m.albedo_texture = soft(); m.albedo_color = c; m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED; m.billboard_keep_scale = true; m.vertex_color_use_as_albedo = true; m.disable_fog = add; cache[k] = m
	return cache[k]
static func halo(p: Vector3, s: float, c: Color, a := 1.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new(); var q := QuadMesh.new(); q.size = Vector2.ONE * s; mi.mesh = q; mi.material_override = dot(Color(c.r * a, c.g * a, c.b * a)); mi.position = p; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return mi
