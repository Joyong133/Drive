extends SceneTree
## 불러오기 단계별 시간: godot --headless --xr-mode off --path . --script res://tools/boottest.gd
func _init():
	await process_frame
	var t0 := Time.get_ticks_usec(); var W = load("res://scripts/world.gd").new(true); root.add_child(W); var G: Array = W.stages(); var R := []; var t := Time.get_ticks_usec(); print("stages() ", (t - t0) / 1000, " ms, ", G.size(), "개")
	for i in G.size(): var a := Time.get_ticks_usec(); G[i].call(); R.append([(Time.get_ticks_usec() - a) / 1000., i, str(G[i])])
	print("단계 합 ", (Time.get_ticks_usec() - t) / 1000, " ms"); t = Time.get_ticks_usec()
	var w = load("res://scripts/walk.gd").new(); w.setup(W.inner); print("walk ", (Time.get_ticks_usec() - t) / 1000); t = Time.get_ticks_usec()
	var S = load("res://scripts/stream.gd").new(); root.add_child(S); S.setup(W, w); print("stream ", (Time.get_ticks_usec() - t) / 1000); t = Time.get_ticks_usec()
	var X = load("res://scripts/sfx.gd").new(); root.add_child(X); X.setup(); print("sfx ", (Time.get_ticks_usec() - t) / 1000); t = Time.get_ticks_usec()
	var s: Array = w.N.spots.gate; var q := Vector2(s[0], s[1]); w.place(q, w.ground(q, 27.)); S.settle(Vector3(q.x, w.foot + 1.6, -q.y)); print("settle ", (Time.get_ticks_usec() - t) / 1000)
	R.sort_custom(func(a, b): return a[0] > b[0])
	for r in R.slice(0, 26): print("%8.1f ms  #%d %s" % r)
	quit()
