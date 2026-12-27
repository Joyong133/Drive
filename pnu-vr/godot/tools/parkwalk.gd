extends "res://tools/walktest.gd"
# 지하주차장 드나들기 시험: 차 경사로 셋과 계단실 둘을 가운데와 양옆으로 걸어 내려갔다가 올라온다. godot --headless --xr-mode off --path . --script res://tools/parkwalk.gd -- <길.json>  (길: blender/parkways.py 가 만든다)
func _initialize():
	var fw := FakeWorld.new(); root.add_child(fw); fw.bld = load("res://gen/bld.res").d
	for b in fw.bld.values(): var q = b.box; b.aabb = AABB(Vector3(q[0], q[2], -q[4]), Vector3(q[3] - q[0], q[5] - q[2], q[4] - q[1]))
	inner = preload("res://scripts/interior.gd").new(); inner.W = fw; var d: Dictionary = load("res://gen/inter.res").d; inner.mod = d.mod; inner.bld = d.bld; inner.dat = d.dat; inner.info = fw.bld
	w = preload("res://scripts/walk.gd").new(); w.setup(inner); var J = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	for R in J:
		var ok := []
		for sh in R.shift:
			var pts: Array = []; var P: Array = R.p
			for i in P.size(): var a := Vector2(P[max(i - 1, 0)][0], P[max(i - 1, 0)][1]); var c := Vector2(P[min(i + 1, P.size() - 1)][0], P[min(i + 1, P.size() - 1)][1]); var dd := (c - a).normalized(); pts.append(Vector2(P[i][0], P[i][1]) + Vector2(-dd.y, dd.x) * sh)
			w.place(pts[0], R.z); var z0: float = w.foot; var lost := ""
			for q in pts.slice(1):
				for n in 400:
					var e: Vector2 = q - w.p
					if e.length() < .35: break
					var a: Vector2 = w.p; w.go(e.normalized() * .1)
					if w.p.distance_to(a) < .012: lost = "막힘 %s 높이 %.2f 남은 %.2f" % [w.p.snappedf(.01), w.foot, e.length()]; break
				if lost: break
			var z1: float = w.foot; var up := ""
			if not lost:
				var back := pts.duplicate(); back.reverse()
				for q in back.slice(1):
					for n in 400:
						var e: Vector2 = q - w.p
						if e.length() < .35: break
						var a: Vector2 = w.p; w.go(e.normalized() * .1)
						if w.p.distance_to(a) < .012: up = "돌아올 때 막힘 %s 높이 %.2f" % [w.p.snappedf(.01), w.foot]; break
					if up: break
			ok.append("%+.1f: %.2f -> %.2f -> %.2f %s%s" % [sh, z0, z1, w.foot, lost, up])
		print(R.n); for o in ok: print("    ", o)
	quit()
