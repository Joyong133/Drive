extends SceneTree
# 헤드셋 없이 걷기 시험: godot --headless --xr-mode off --path . --script res://tools/walktest.gd -- [표본 수]
# 1) 바깥문마다 밖->안->밖  2) 층마다 바닥 넓이의 몇 %에 닿나(격자 너비우선)  3) 계단 오르내리기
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
	w = preload("res://scripts/walk.gd").new(); var t := Time.get_ticks_msec(); w.setup(inner); print("setup ", Time.get_ticks_msec() - t, " ms, doors ", w.ex.size()); doors(); stairs(); rooms(); reach(); speed(); quit()
func doors():
	var bad := []; var ok := 0
	for E in w.ex:
		var s: Vector2 = E.c + E.n * 2.6; w.place(s, E.z); var r := "밖"
		if w.mode != w.OUT: s = E.c + E.n * 1.5; w.place(s, E.z)
		if w.mode != w.OUT: bad.append([E.b, E.k, "시작이 건물 안", s.round()]); continue
		var dz: float = w.foot - E.z
		w.go(-E.n * 4.2)
		if w.mode != w.IN: w.place(E.c + E.n * 1.5, E.z); dz = w.foot - E.z; w.go(-E.n * 3.)          # 바로 앞에 옆 건물이 있어 골목으로 드나드는 문
		if w.mode != w.IN or w.b != E.b: bad.append([E.b, inner.info[E.b].get("name", ""), E.k, "못 들어감 문턱차 %.2f 남은거리 %.2f" % [dz, (w.p - E.c).dot(E.n)], Vector2(E.c).round()]); continue
		w.go(E.n * 5.)
		if w.mode != w.OUT: bad.append([E.b, E.k, "못 나옴 %.2f" % (w.p - E.c).dot(E.n), Vector2(E.c).round()]); continue
		ok += 1
	print("문 통과 ", ok, "/", w.ex.size()); for b in bad: print("  ", b)
func stairs():
	var ok := 0; var n := 0; var bad := []
	for b in inner.bld:
		for s in inner.bld[b].stairs:
			var ks: Array = inner.bld[b].floors.keys().map(func(q): return int(q)).filter(func(q): return q <= int(s.t)); ks.sort(); n += 1; var X := Vector2(s.X[0], s.X[1]); var Y := Vector2(s.Y[0], s.Y[1]); var O := Vector2(s.O[0], s.O[1]); var at := func(x, y): return O + X * x + Y * y
			w.mode = w.IN; w.b = b; w.k = ks[0]; w.cab = null; w.reset(); w.p = at.call(3., .8); w.foot = inner.zof(b, ks[0]); var good := true; var top := float(s.yb) + .5
			for k in ks.slice(0, -1):
				for q in [[3., top], [1., top], [1., .8], [3., .8]]: for i in 40: w.go((at.call(q[0], q[1]) - w.p).limit_length(.25))
				if w.k != k + 1 or absf(w.foot - inner.zof(b, k + 1)) > .03: good = false; bad.append([b, inner.info[b].get("name", ""), k, "올라감 실패 k=%d 높이차 %.2f 자리 %s" % [w.k, w.foot - inner.zof(b, k), w.loc(s.O, s.X, s.Y, w.p)]]); break
			if good:
				var r: Array = ks.slice(1); r.reverse()
				for k in r:
					for q in [[1., .8], [1., top], [3., top], [3., .8]]: for i in 40: w.go((at.call(q[0], q[1]) - w.p).limit_length(.25))
					if w.k != k - 1: good = false; bad.append([b, k, "내려감 실패"]); break
			ok += int(good)
	print("계단 ", ok, "/", n); for q in bad.slice(0, 14): print("  ", q)
func rooms():          # 방문: 복도 쪽 0.9 m 에서 방 안 1.3 m 까지. 큰 공간: 가장자리에서 가운데로
	var n := 0; var ok := 0; var bad := {}
	for b in inner.bld:
		for ks in inner.bld[b].floors:
			var F = inner.bld[b].floors[ks]
			for d in F.doors:
				if int(d[8]) == 3: continue
				n += 1; var c := Vector2(d[0], d[1]); var y := Vector2(d[4], d[5]); w.mode = w.IN; w.b = b; w.k = int(ks); w.reset(); w.p = c - y * .9; w.foot = inner.zof(b, int(ks)); w.go(y * 2.2); var got: float = (w.p - c).dot(y)
				if got > .55: ok += 1
				else:
					var m := "?"; for r in F.rooms: if int(r.num) == int(d[10]) and inner.inside_quad(r.q, c + y * .6): m = r.m
					bad[m] = bad.get(m, []) + [[b, int(ks), int(d[10]), snappedf(got, .01)]]
	print("방문 ", ok, "/", n); for m in bad: print("  ", m, " ", bad[m].size(), " ", bad[m].slice(0, 4))
func reach():          # 방 종류마다 하나씩: 문에서 시작해 빈 바닥의 몇 %에 닿나
	var seen := {}; var low := []
	for b in inner.bld:
		for ks in inner.bld[b].floors:
			var F = inner.bld[b].floors[ks]
			for r in F.rooms + F.halls:
				if seen.has(r.m) or inner.mod[r.m].H == null: continue
				var st := []
				if r.has("num"): for d in F.doors: if int(d[10]) == int(r.num) and int(d[8]) != 3 and inner.inside_quad(r.q, Vector2(d[0] + d[4] * .5, d[1] + d[5] * .5)): st.append(Vector2(d[0] + d[4] * .45, d[1] + d[5] * .45))
				if st.is_empty() and r.has("num"): continue
				w.mode = w.IN; w.b = b; w.k = int(ks); w.cab = null; w.reset(); var c := (Vector2(r.q[0][0], r.q[0][1]) + Vector2(r.q[2][0], r.q[2][1])) * .5
				if st.is_empty():
					for op in inner.mod[r.m].get("opens", []) + inner.mod[r.m].get("doors", []): st.append(Vector2(r.O[0], r.O[1]) + Vector2(r.X[0], r.X[1]) * float(op[0]) + Vector2(r.Y[0], r.Y[1]) * .4)
				if st.is_empty() or r.q.size() != 4:          # 여러모 로비·홀: 안쪽에서 사방으로 걸을 수 있는 자리를 찾아 시작
					var pg := PackedVector2Array(); for v in r.q: pg.append(Vector2(v[0], v[1]))
					var tr := Geometry2D.triangulate_polygon(pg); var L := []; for i in range(0, tr.size(), 3): var A := pg[tr[i]]; var B := pg[tr[i + 1]]; var C := pg[tr[i + 2]]; L.append([-absf((B - A).cross(C - A)), (A + B + C) / 3.])
					L.sort(); var cd := [c]; for v in L: cd.append(v[1])
					for i in 80: var v: Array = L[i % L.size()]; cd.append(v[1] + Vector2.from_angle(i * 2.4) * (.4 + i * .06))
					for v in cd:
						if not inner.inside_quad(r.q, v): continue
						var fr := true
						for u in [Vector2(.35, 0), Vector2(-.35, 0), Vector2(0, .35), Vector2(0, -.35)]: w.p = v; w.foot = inner.zof(b, int(ks)); w.near_walls(v); w.go(u); fr = fr and w.p.distance_to(v + u) < .05
						if fr: st = [v]; break
				if st.is_empty(): st = [c]
				seen[r.m] = true; var X := Vector2(r.X[0], r.X[1]).normalized(); var Y := X.orthogonal(); var vis := {}; var q := []; var o: Vector2 = st[0]; w.p = o; w.foot = inner.zof(b, int(ks)); w.near_walls(o); w.foot = w.inz(o); q.append([Vector2i.ZERO, o, w.foot]); vis[Vector2i.ZERO] = o; var big: float = float(inner.mod[r.m].W) * float(inner.mod[r.m].D); var g := .4 if big < 300. else .7; var t := Time.get_ticks_msec()
				while q.size() and Time.get_ticks_msec() - t < 9000:
					var n = q.pop_front()
					for e in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
						var v: Vector2i = n[0] + e
						if vis.has(v): continue
						var to: Vector2 = o + (X * v.x + Y * v.y) * g
						if not inner.inside_quad(r.q, to): continue
						w.mode = w.IN; w.b = b; w.k = int(ks); w.p = n[1]; w.foot = n[2]; w.go(to - n[1])
						if w.mode == w.IN and w.k == int(ks) and w.p.distance_to(to) < g * .45: vis[v] = w.p; q.append([v, w.p, w.foot])
				var free := 0; var tot := 0
				for i in range(-200, 201):
					for j in range(-200, 201):
						var to: Vector2 = o + (X * i + Y * j) * g
						if inner.inside_quad(r.q, to): tot += 1; w.mode = w.IN; w.k = int(ks); w.near_walls(to); if not w.blocked(to) and w.inpush(to, w.R).distance_to(to) < .02: free += 1
				var f: float = float(vis.size()) / maxf(1., free)
				if f < .9 and OS.get_cmdline_user_args().has("map"):
					var x0 := 999; var x1 := -999; var y0 := 999; var y1 := -999; var fm := {}
					for i in range(-200, 201):
						for j in range(-200, 201):
							var to: Vector2 = o + (X * i + Y * j) * g
							if inner.inside_quad(r.q, to): w.mode = w.IN; w.k = int(ks); w.near_walls(to); fm[Vector2i(i, j)] = "#" if vis.has(Vector2i(i, j)) else "o" if not w.blocked(to) and w.inpush(to, w.R).distance_to(to) < .02 else "."; x0 = mini(x0, i); x1 = maxi(x1, i); y0 = mini(y0, j); y1 = maxi(y1, j)
					print(r.m, " 시작 ", o)
					for j in range(y1, y0 - 1, -1):
						var s := ""
						for i in range(x0, x1 + 1): s += fm.get(Vector2i(i, j), " ")
						print(s)
				if f < .9: low.append([r.m, b, int(ks), r.get("num", -1), "닿음 %d / 빈 곳 %d / 전체 %d" % [vis.size(), free, tot]])
	print("공간 종류 ", seen.size(), " 중 90%% 미만 %d" % low.size()); for q in low: print("  ", q)
func speed():
	w.place(Vector2(440, -215), 27.); var t := Time.get_ticks_usec(); for i in 500: w.go(Vector2(-.03, 0).rotated(i * .01))
	print("바깥 한 걸음 ", (Time.get_ticks_usec() - t) / 500., " us"); var E = w.ex[0]; w.place(E.c + E.n * 2., E.z); w.go(-E.n * 4.); t = Time.get_ticks_usec(); for i in 500: w.go(Vector2(-.03, 0).rotated(i * .01))
	print("안 한 걸음 ", (Time.get_ticks_usec() - t) / 500., " us mode ", w.mode)
