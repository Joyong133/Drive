extends Node
## Prints what the headset path sees and saves a picture from the head: gdxr 40 -- floor=5 xrtest
var t := 0.0; var k := 0; var sv: SubViewport; var c: Camera3D
func _process(dt: float) -> void:
	t += dt; var p := Game.player as Player
	if p == null or Game.stage == null or p.frozen: return
	k += 1
	if k == 1: sv = SubViewport.new(); sv.size = Vector2i(800, 800); sv.world_3d = get_viewport().world_3d; sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS; add_child(sv); c = Camera3D.new(); c.fov = 95; c.near = .02; sv.add_child(c); c.current = true
	c.global_transform = p.cam.global_transform
	if OS.has_environment("LS_TOUCH"):   # hold the controllers the way real Touch controllers report: aim forward, grip pitched up 45 degrees
		for h in ["left", "right"]:
			var x := .20 if h == "right" else -.20; var g := p.ctl[h] as XRController3D; g.pose = "none"; g.transform = Transform3D(Basis(Vector3.RIGHT, deg_to_rad(45)), Vector3(p.cam.position.x + x, 1.15, p.cam.position.z - .42)).rotated_local(Vector3.RIGHT, 0.0); g.global_position = p.cam.global_transform.translated_local(Vector3(x, -.38, -.45)).origin; g.global_basis = Basis(Vector3.UP, p.cam.global_rotation.y) * Basis(Vector3.RIGHT, deg_to_rad(45))
	if k % 30 == 5: print("xr ", Game.xr, " head ", p.head() - p.pos, " fwd ", p.look(), " R ", p.ctl.right.get_is_active(), " ", p.ctl.right.global_position - p.pos, " aim ", -p.aim.right.global_basis.z, " L ", p.ctl.left.global_position - p.pos, " blade ", p.rh.global_basis.y, " forearm ", p.rh.global_basis.z, " fps ", Engine.get_frames_per_second())
	for h in ["left_hand", "right_hand"]:
		var tr = XRServer.get_tracker(h)
		if k == 35 and tr: print(h, " profile ", tr.profile, " poses ", ["default", "aim", "grip", "palm", "aim_pose", "grip_pose"].map(func(n): return n + ":" + str(tr.has_pose(n))))
	if k == 60: sv.get_texture().get_image().save_png("/tmp/claude-0/s/823354691002/scratchpad/xr.png")
	if k == 62: Game.main.lift()
	if k == 80: sv.get_texture().get_image().save_png("/tmp/claude-0/s/823354691002/scratchpad/xr2.png")
	if k > 85: get_tree().quit()
