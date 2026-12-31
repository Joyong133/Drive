class_name Mats
## Turns the surface names written by the sculpting tools into shared materials.
static var cache := {}
const META := {"brass": [1.0, .34, .5, "rusty_metal_02"], "iron": [.9, .48, .8, "rusty_metal_02"]}
const GEM := {"crystal": [Color(.16, .30, .42), .35, .14], "ice": [Color(.14, .32, .48), .22, .10], "glass": [Color(.24, .22, .16), .18, .06]}
const ROUGH := {"marble_01": .35, "marble_mosaic_tiles": .4, "patterned_slate_tiles": .5, "dark_wood": .6, "dark_paneled_wood": .55, "rusty_metal_02": .62, "metal_plate": .45, "snow_02": .75, "monastery_stone_floor": .55}
const METAL := {"rusty_metal_02": .55, "metal_plate": .8}
const GAIN := {"aerial_grass_rock": 3.37, "burned_ground_01": 4.06, "castle_brick_02_white": 2.42, "castle_brick_07": 3.89, "clay_roof_tiles_02": 2.97, "cliff_side": 3.52, "cobblestone_floor_04": 1.84, "cobblestone_floor_08": 1.54, "dark_brick_wall": 5.18, "dark_paneled_wood": 34.45, "dark_wood": 8.63, "dark_wooden_planks": 5.83, "forest_leaves_03": 9.77, "forrest_ground_01": 1.74, "gray_rocks": 2.45, "marble_01": 1.19, "marble_cliff_03": 1.75, "marble_mosaic_tiles": 2.44, "medieval_wood": 2.82, "metal_plate": 11.93, "monastery_stone_floor": 4.09, "moss_wood": 3.15, "mossy_cobblestone": 2.65, "mossy_rock": 2.88, "mud_forest": 18.29, "patterned_slate_tiles": 10.36, "plastered_wall_04": 1.63, "red_sandstone_pavement": 3.92, "rock_face_03": 2.59, "rock_face": 5.56, "rock_ground_02": 2.77, "rock_pitted_mossy": 1.09, "rock_wall_10": 8.0, "rusty_metal_02": 1.37, "sand_02": 4.32, "sandstone_blocks_05": 1.17, "snow_02": 1.11, "stone_pathway": 2.55, "velour_velvet": 2.82}
const SAT := {"velour_velvet": .0, "clay_roof_tiles_02": .25, "forest_leaves_03": .2, "marble_01": .5}
static func env_tex(n: String, k: String) -> Texture2D: return load("res://assets/env/%s_%s" % [n, "d.jpg" if k == "d" else "n.png"])
static func by_name(n: String, sway := 0.0) -> Material:
	var key := n if sway == 0.0 else n + "/s"
	if cache.has(key): return cache[key]
	var m := ShaderMaterial.new()
	if n.begins_with("!"):
		var p := n.substr(1).split(":"); var c := Color(1, .62, .25); var lamp := 0.0
		match p[0]:
			"lantern": lamp = 1.0; c = Color(1, .60, .20)
			"warm": c = Color(1, .66, .30)
			_: c = Color.html(p[0])
		m.shader = load("res://shaders/glow.gdshader"); m.set_shader_parameter("col", c); m.set_shader_parameter("energy", float(p[1]) if p.size() > 1 and float(p[1]) > 0 else 2.0); m.set_shader_parameter("lamp", lamp)
	elif n.begins_with("~") and GEM.has(n.substr(1)):
		var g = GEM[n.substr(1)]; m.shader = load("res://shaders/gem.gdshader"); m.set_shader_parameter("deep", g[0]); m.set_shader_parameter("glow", g[1]); m.set_shader_parameter("rough", g[2])
	else:
		m.shader = load("res://shaders/prop.gdshader"); var t := n
		if n.begins_with("~"):
			var q = META.get(n.substr(1), META.iron); t = q[3]; m.set_shader_parameter("metal", q[0]); m.set_shader_parameter("rough", q[1]); m.set_shader_parameter("nrm", q[2]); m.set_shader_parameter("t_a", white())
		else:
			m.set_shader_parameter("t_a", env_tex(t, "d")); m.set_shader_parameter("gain", minf(GAIN.get(t, 1.0), 4.0)); m.set_shader_parameter("sat", SAT.get(t, .4)); m.set_shader_parameter("metal", METAL.get(t, 0.0)); m.set_shader_parameter("rough", ROUGH.get(t, .9))
		m.set_shader_parameter("t_n", env_tex(t, "n")); m.set_shader_parameter("sway", sway)
	cache[key] = m; return m
static var _white: Texture2D
static func white() -> Texture2D:
	if _white == null: var i := Image.create(4, 4, false, Image.FORMAT_RGB8); i.fill(Color(.70, .70, .70)); _white = ImageTexture.create_from_image(i)
	return _white
static func mesh(path: String) -> Mesh:
	var k := "mesh:" + path
	if cache.has(k): return cache[k]
	var s: Node = (load(path) as PackedScene).instantiate(); var mi: MeshInstance3D = s.find_children("*", "MeshInstance3D", true, false)[0] if not s is MeshInstance3D else s
	var me: ArrayMesh = mi.mesh; s.free()
	for i in me.get_surface_count(): me.surface_set_material(i, by_name(me.surface_get_name(i), .5 if path.contains("g_fern") else 0.0))
	cache[k] = me; return me
static func prop(n: String) -> Mesh: return mesh("res://assets/props/%s.glb" % n)
static func gear(n: String) -> ShaderMaterial: var m := monster(n, "gear"); m.set_shader_parameter("emis_mul", 1.1); return m
static func monster(n: String, dir := "monsters") -> ShaderMaterial:
	var m := ShaderMaterial.new(); m.shader = load("res://shaders/monster.gdshader")
	for k in [["t_albedo", "_a"], ["t_normal", "_n"], ["t_orm", "_r"], ["t_emis", "_e"]]:
		var p: String = "res://assets/%s/%s%s.webp" % [dir, n, k[1]]
		if ResourceLoader.exists(p): m.set_shader_parameter(k[0], load(p))
	return m
static var _bl: Array
static func blade(i: int) -> ShaderMaterial:
	if _bl.is_empty(): _bl = JSON.parse_string(FileAccess.get_file_as_string("res://assets/data/blades.json"))
	var b: Dictionary = _bl[i - 1]; var m := ShaderMaterial.new(); m.shader = load("res://shaders/blade.gdshader")
	for k in ["steel", "core", "edge"]: m.set_shader_parameter(k, Color.html(b[k]))
	m.set_shader_parameter("core_e", b.core_e); m.set_shader_parameter("pat", int(b.pat)); return m
## A sword as a node: baked hilt + procedural blade. Returns the MeshInstance3D.
static func sword(i: int) -> MeshInstance3D:
	var n := "sword%02d" % i; var s: Node = (load("res://assets/gear/%s.glb" % n) as PackedScene).instantiate(); var src: MeshInstance3D = s if s is MeshInstance3D else s.find_children("*", "MeshInstance3D", true, false)[0]
	var mi := MeshInstance3D.new(); mi.mesh = src.mesh; s.free()
	for k in mi.mesh.get_surface_count(): mi.set_surface_override_material(k, blade(i) if (mi.mesh as ArrayMesh).surface_get_name(k) == "blade" else gear(n))
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return mi
