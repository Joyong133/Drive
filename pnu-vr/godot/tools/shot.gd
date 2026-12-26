extends SceneTree
# 미리보기 촬영: xvfb-run godot --rendering-driver opengl3 --xr-mode off --script res://tools/shot.gd -- <장면함수> <출력폴더> [x,y,z,yaw,pitch[,fov] ...]
# 좌표는 블렌더 기준(동, 북, 위). yaw = 북에서 시계방향(도)
const TexPack = preload("res://scripts/texpack.gd")
var cams := []; var out := "/tmp/shots"; var cam: Camera3D; var k := 0; var wait := 3
func _initialize():
	var a := OS.get_cmdline_user_args(); out = a[1]; DirAccess.make_dir_recursive_absolute(out)
	for s in a.slice(2): cams.append(Array(s.split(",")).map(func(v): return float(v)))
	root.size = Vector2i(1280, 800); root.msaa_3d = Viewport.MSAA_4X
	if OS.has_environment("SIZE"): var z := OS.get_environment("SIZE").split("x"); root.size = Vector2i(int(z[0]), int(z[1]))
	var t := Time.get_ticks_msec(); var w = load("res://scripts/%s.gd" % a[0]).new(); root.add_child(w); print("load ", Time.get_ticks_msec() - t, " ms")
	cam = Camera3D.new(); cam.near = .05; cam.far = 6000; root.add_child(cam); cam.make_current(); place()
func place():
	var c = cams[k]; cam.position = Vector3(c[0], c[2], -c[1]); cam.rotation = Vector3(deg_to_rad(c[4]), -deg_to_rad(c[3]), 0); cam.fov = c[5] if c.size() > 5 else 70.
	for n in root.get_children(): if n.has_method("preview_at"): n.preview_at(cam.position)
	wait = 3
func _process(_d):
	wait -= 1
	if wait > 0: return false
	var im := root.get_texture().get_image(); im.save_png("%s/%02d.png" % [out, k])
	print("shot %d draws %d prims %d" % [k, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	k += 1
	if k >= cams.size(): quit(); return true
	place(); return false
