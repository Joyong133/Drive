extends SceneTree
# 야외 길 걷기 시험: 지도의 길(보행로·계단·흙길·찻길)을 따라 끝까지 걸어 본다. 막히면 옆으로 2.5 m 까지 비켜 본다.
# godot --headless --xr-mode off --path . --script res://tools/outwalk.gd -- <길.json>   (길: [{c: 종류, p: [[x, y], ..]}])
var w; var inner
class FakeWorld:
	extends Node3D
	var bld := {}
	func mat(_a, _b = {}): return ShaderMaterial.new()
	func kitmesh(_n): return null
func _initialize():
	var fw := FakeWorld.new(); root.add_child(fw); fw.bld = load("res://gen/bld.res").d
	for b in fw.bld.values(): var q = b.box; b.aabb = AABB(Vector3(q[0], q[2], -q[4]), Vector3(q[3] - q[0], q[5] - q[2], q[4] - q[1]))
	inner = preload("res://scripts/interior.gd").new(); inner.W = fw; var d: Dictionary = load("res://gen/inter.res").d; inner.mod = d.mod; inner.bld = d.bld; inner.dat = d.dat; inner.info = fw.bld
	w = preload("res://scripts/walk.gd").new(); w.setup(inner)
	var J: Array = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0])); var S := {}; var bad := []; var jump := []
	for L in J:
		var P: Array = L.p.map(func(q): return Vector2(q[0], q[1]))
		for rev in 2:
			if rev: P.reverse()
			var T := []; var c: String = L.c
			for i in P.size() - 1:
				var n := maxi(1, ceili((P[i + 1] - P[i]).length() / .5))
				for k in n: T.append(P[i].lerp(P[i + 1], float(k) / n))
			T.append(P[-1])
			if not S.has(c): S[c] = [0, 0., 0]
			S[c][0] += 1; w.place(T[0], w.top(T[0])); var i := 0
			while i < T.size():
				if w.mode != w.OUT: w.place(T[i], w.top(T[i]))          # 건물 안으로 이어지는 길
				if w.mode != w.OUT: i += 1; continue
				for it in 5: w.go((T[i] - w.p).limit_length(.25)); if (T[i] - w.p).length() < .3: break
				if (T[i] - w.p).length() < .45 or w.mode != w.OUT: S[c][1] += .5; i += 1; continue
				var j := mini(i + 7, T.size() - 1); var dir: Vector2 = (T[j] - T[maxi(0, i - 2)]).normalized(); var ok := false; var s0: Array = w.save()      # 비켜 가기
				for o in [.8, -.8, 1.5, -1.5, 2.5, -2.5]:
					w.restore(s0); var side: Vector2 = Vector2(-dir.y, dir.x) * o
					for g in [w.p - dir * .4 + side, T[i] + side, T[j] + side * .5, T[j]]:
						for it in 24: w.go((g - w.p).limit_length(.25)); if (g - w.p).length() < .2: break
					if (T[j] - w.p).length() < .6 or w.mode != w.OUT: ok = true; break
				if ok: i = j + 1; S[c][1] += .5 * 7; continue
				w.restore(s0); S[c][2] += 1; var h0: float = w.foot; bad.append([c, w.p.snapped(Vector2(.1, .1)), "앞 높이 %.2f -> %.2f" % [h0, w.top(T[mini(i + 1, T.size() - 1)])], "역방향" if rev else ""]); i += 6
				if i < T.size(): w.place(T[i], w.top(T[i]))
	for c in S: print("%s: 길 %d, 걸은 거리 %d m, 막힘 %d" % [c, S[c][0], S[c][1], S[c][2]])
	for b in bad: print("  ", b)
	quit()
