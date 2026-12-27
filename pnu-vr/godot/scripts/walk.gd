extends RefCounted
## 걷기 논리(화면과 무관). 위치는 블렌더 기준 Vector2(동, 북) + 발 높이.
## OUT 바깥: 높이표 + 충돌선/원.  IN 건물 안: 층 충돌선 + 계단 + 가구.  CAB 승강기 칸.
enum {OUT, IN, CAB}
const R := .22; const RF := .10; const G := 4.
var N: Dictionary; var I; var hd: PackedByteArray; var W: int; var H: int; var x0: float; var y0: float; var br := {}; var ex := []; var exc := {}
var mode := OUT; var b := ""; var k := 0; var foot := 0.; var p := Vector2.ZERO; var cab = null; var low := false      # low: 지하차도 안(머리 위에 땅이 있음)
var ck := ""; var FL = null; var S: PackedFloat32Array; var ls := PackedInt32Array(); var sp := []; var nst := []; var nev := []; var nex := []; var hot := {}     # 지금 칸(4 m)의 벽, 공간, 계단, 승강기, 바깥문
var ss: PackedInt32Array; var si: PackedInt32Array; var cs: PackedInt32Array; var ci: PackedInt32Array; var fs: PackedInt32Array; var fi: PackedInt32Array; var seg: PackedFloat32Array; var cir: PackedFloat32Array; var fur: PackedByteArray; var cw: float; var nx: int; var ny: int
var tow := []                                    # 바깥에 선 유리 승강기 탑(안에 계단)
var hall := PackedVector2Array(); var zhall := 0.; var flt := []; var tun := {}                    # 지하주차장 계단, 땅속 벽·기둥·차를 4 m 칸마다 나눈 것
var cabdoor := Callable()                       # (건물, 승강기, 층) -> 열렸나
func setup(inner):
	I = inner; N = load("res://gen/nav.res").d; var im := Image.new(); im.load_webp_from_buffer(N.hw); im.convert(Image.FORMAT_RGB8); hd = im.get_data(); W = int(N.w); H = int(N.h); x0 = N.x0; y0 = N.y0; ss = N.ss_; si = N.si_; cs = N.cs_; ci = N.ci_; fs = N.fs_; fi = N.fi_; seg = N.seg_; cir = N.cir_; fur = N.fur_; cw = N.cell; nx = int(N.nx); ny = int(N.ny)
	for i in N.bi_.size(): br[N.bi_[i]] = N.bh_[i]
	for t in N.get("tow", []): tow.append({o = Vector2(t.o[0], t.o[1]), x = Vector2(t.x[0], t.x[1]), y = Vector2(t.y[0], t.y[1]), z = float(t.z), w = float(t.w), d = float(t.d), h = float(t.h), a0 = float(t.a0), a1 = float(t.a1), rx = float(t.rx), ym = float(t.ym), y3 = float(t.y3)})
	for t in N.get("flights", []): flt.append({o = Vector2(t.o[0], t.o[1]), x = Vector2(t.x[0], t.x[1]), y = Vector2(t.y[0], t.y[1]), x0 = float(t.x0), x1 = float(t.x1), top = float(t.top), p = t.p})
	for v in N.get("hall", []): hall.append(Vector2(v[0], v[1]))
	zhall = float(N.get("zhall", 0.)); var tl: Array = N.tun
	for i in range(0, tl.size(), 4):
		var a := Vector2(tl[i], tl[i + 1]); var c := Vector2(tl[i + 2], tl[i + 3]); var l := PackedFloat32Array([a.x, a.y, c.x, c.y]); var lo := (a.min(c) - Vector2(.5, .5)) / 4.; var hi := (a.max(c) + Vector2(.5, .5)) / 4.
		for x in range(floori(lo.x), floori(hi.x) + 1):
			for y in range(floori(lo.y), floori(hi.y) + 1):
				var m := (Vector2(x, y) + Vector2(.5, .5)) * 4.
				if Geometry2D.get_closest_point_to_segment(m, a, c).distance_to(m) > 3.4: continue
				var q := Vector2i(x, y)
				if not tun.has(q): tun[q] = PackedFloat32Array()
				tun[q].append_array(l)
	for bb in I.bld:
		for kk in I.bld[bb].floors:
			var ei := -1
			for e in I.bld[bb].floors[kk].get("ext", []):
				ei += 1
				if N.dead.has("%s:%s:%d" % [bb, kk, ei]): continue          # 바로 앞이 다른 건물이라 잠근 문
				var E := {b = bb, k = int(kk), c = Vector2(e[0], e[1]), n = Vector2(e[2], e[3]), w = float(e[4]), z = I.zof(bb, int(kk)), main = int(e[7])}; ex.append(E); var c := Vector2i(floori(E.c.x / 8.), floori(E.c.y / 8.))
				for i in range(-1, 2):
					for j in range(-1, 2):
						var q := c + Vector2i(i, j)
						if not exc.has(q): exc[q] = []
						exc[q].append(E)
# ---------------------------------------------------------------- 바깥
func node(i: int) -> float: var v := hd[i * 3] + hd[i * 3 + 1] * 256; return v * .01 if v > 0 else -1.
func soft(q: Vector2) -> bool: var i := int(round((q.y - y0) * 2.)) * W + int(round((q.x - x0) * 2.)); return i >= 0 and i < W * H and hd[i * 3 + 2] > 0
func tower(q: Vector2, near: float) -> float:     # 탑 안의 발 높이. 네 번 꺾이는 계단이라 같은 자리에 높이가 둘씩 있다. 탑 밖이면 -1
	for t in tow:
		var r: Vector2 = q - t.o
		if absf(r.x) + absf(r.y) > 16.: continue
		var l := Vector2(r.dot(t.x), r.dot(t.y)); var h: float = t.h; var a := 0.; var c := 4. * h
		if l.y <= 0.:
			if l.y < -.7 or l.x < -3.72 or l.x > -1.55: continue
			c = 0.                               # 앞문 밖
		elif l.y >= t.d:
			if l.y > t.d + .9 or l.x < -.75 or l.x > 1.55: continue
			a = c                                # 뒷문 밖 구름다리
		elif absf(l.x) >= t.w: continue
		elif l.x >= t.a0 and l.y < t.y3 + .1:
			var back: bool = l.y > t.ym; var u := clampf((l.x - t.a1) / (t.rx - t.a1), 0., 1.)
			if l.x < t.a1: a = 0. if back else 2. * h; c = 2. * h if back else 4. * h
			elif back: a = u * h; c = (2. + u) * h
			else: a = (2. - u) * h; c = (4. - u) * h
		return t.z + (a if absf(t.z + a - near) <= absf(t.z + c - near) else c)
	return -1.
func flight(q: Vector2, near: float) -> float:    # 지하주차장 계단 위의 발 높이. 계단이 아니면 -1
	for t in flt:
		var r: Vector2 = q - t.o
		if absf(r.x) + absf(r.y) > 19.: continue
		var x := r.dot(t.x); var y := r.dot(t.y)
		if x < t.x0 or x > t.x1 or y < float(t.p[0][0]) - .3 or (y < 0. and (x < -.35 or x > 1.4)): continue
		for p1 in t.p:
			if y <= p1[1]: var z := lerpf(p1[2], p1[3], clampf((y - p1[0]) / (p1[1] - p1[0]), 0., 1.)); return z if absf(z - near) < 1.4 else -1.
	return -1.
func deep(q: Vector2, z: float) -> bool:          # 땅속인가(지하주차장, 차 입구 굴, 계단 아래쪽)
	if top(q) - z > 2.: return true
	if hall.size() and z < zhall and Geometry2D.is_point_in_polygon(q, hall): return true
	for t in flt: var r: Vector2 = q - t.o; var y := r.dot(t.y); if absf(r.dot(t.x)) < t.x1 + .3 and y > 0. and y < 13. and z < t.top - 1.2: return true
	return false
func ground(q: Vector2, near: float) -> float:
	if tow.size(): var tz := tower(q, near); if tz > 0.: return tz
	if flt.size(): var fz := flight(q, near); if fz > 0.: return fz
	var u := (q.x - x0) * 2.; var v := (q.y - y0) * 2.; var i := floori(u); var j := floori(v)
	if i < 0 or j < 0 or i >= W - 1 or j >= H - 1: return -1.
	u -= i; v -= j; var a := j * W + i; var s := 0.; var w := 0.; var bs := 0.; var bw := 0.
	for m in 4:
		var id := a + (m & 1) + (m >> 1) * W; var c := (u if m & 1 else 1. - u) * (v if m > 1 else 1. - v); var z := node(id)
		if z > 0.: s += z * c; w += c
		if br.has(id): bs += float(br[id]) * c; bw += c
	var g := s / w if w > .02 else -1.
	if bw > .3: var d := bs / bw; if absf(d - near) < 1.0 and (g < 0. or absf(d - near) < absf(g - near) + .02): return d
	return g
func top(q: Vector2) -> float:                    # 맨 위 땅 높이(지하차도 위 잔디)
	var i := int(round((q.x - x0) * 2.)); var j := int(round((q.y - y0) * 2.)); return node(j * W + i) if i >= 0 and j >= 0 and i < W and j < H else -1.
func pushout(q: Vector2, r: float) -> Vector2:
	if low:                                       # 지하차도: 위쪽 나무와 벽에는 걸리지 않고 터널 벽에만
		var T = tun.get(Vector2i(floori(q.x / 4.), floori(q.y / 4.)))
		if T == null: return q
		for it in 2:
			for i in range(0, T.size(), 4):
				var a := Vector2(T[i], T[i + 1]); var e := Vector2(T[i + 2], T[i + 3]) - a; var L := e.length_squared()
				if L < 1e-6: continue
				var d := q - a - e * clampf((q - a).dot(e) / L, 0., 1.); var l := d.length(); var m := r + .06
				if l < m and l > 1e-4: q += d * ((m - l) / l)
		return q
	var c := floori((q.y - y0) / cw) * nx + floori((q.x - x0) / cw)
	if c < 0 or c >= nx * ny: return q
	for it in 3:
		var hit := false
		for n in range(cs[c], cs[c + 1]):
			var i := ci[n] * 3; var d := q - Vector2(cir[i], cir[i + 1]); var l := d.length(); var m := r + cir[i + 2]
			if l < m and l > 1e-4: q += d * ((m - l) / l); hit = true
		for n in range(ss[c], ss[c + 1]):
			var i := si[n] * 4; var a := Vector2(seg[i], seg[i + 1]); var e := Vector2(seg[i + 2], seg[i + 3]) - a; var d := q - a - e * clampf((q - a).dot(e) / e.length_squared(), 0., 1.); var l := d.length()
			if l < r and l > 1e-4: q += d * ((r - l) / l); hit = true
		if not hit: break
	return q
func steep(a: Vector2, d: Vector2) -> bool:       # 앞 40 cm 가 턱이나 낭떠러지인가
	var z := ground(a + d.normalized() * .4, foot); return z < 0. or z - foot > .62 or foot - z > .95
func out1(d: Vector2):
	if steep(p, d):
		var e := .2; var g := Vector2(ground(p + Vector2(e, 0), foot) - ground(p - Vector2(e, 0), foot), ground(p + Vector2(0, e), foot) - ground(p - Vector2(0, e), foot))
		if g.length() < .05: return
		g = g.normalized(); d -= g * d.dot(g)
		if d.length() < .004 or steep(p, d): return
	var q := pushout(p + d, R); var z := ground(q, foot)
	if z < 0. or z - foot > .5: return
	p = q; foot = z; low = deep(p, foot)
	for E in exc.get(Vector2i(floori(p.x / 8.), floori(p.y / 8.)), []):
		var r: Vector2 = p - E.c; var a: float = r.dot(E.n)
		if a < .02 and a > -.9 and absf(r.x * E.n.y - r.y * E.n.x) < E.w * .5 and absf(foot - E.z) < 1.3: enter(E.b, E.k); return
# ---------------------------------------------------------------- 안
func enter(bb: String, kk: int): mode = IN; b = bb; k = kk; reset(); near_walls(p); foot = inz(p)
func reset(): ck = ""; hot = {}
func near_walls(q: Vector2):                      # 칸이 바뀌면 그 칸의 벽·공간·계단·승강기·문을 새로 고른다
	var f = N.floors["%s:%d" % [b, k]]; var i := clampi(floori((q.x - float(f[0])) / G), 0, int(f[2]) - 1); var j := clampi(floori((q.y - float(f[1])) / G), 0, int(f[3]) - 1); var key := "%s:%d:%d:%d" % [b, k, i, j]
	if key == ck: return
	ck = key; FL = I.bld[b].floors[str(k)]; S = FL.seg; var o := int(f[4]) + 2 * (j * int(f[2]) + i); var a := fs[o]; var n := fs[o + 1]; ls = fi.slice(a, a + n); sp = []; var nh := int(f[5])
	for m in fi[a + n]: var r := fi[a + n + 1 + m]; sp.append(FL.halls[r] if r < nh else FL.rooms[r - nh])
	nst = []; nev = []; nex = []
	for s in I.bld[b].stairs:
		var l := loc(s.O, s.X, s.Y, q)
		if k <= int(s.t) and l.x > -6. and l.x < 10. and l.y > -6. and l.y < float(s.D) + 6.: nst.append(s)
	for e in I.bld[b].evs.size(): if k <= int(I.bld[b].evs[e].t) and evloc(e, q).length() < 7.: nev.append(e)
	for di in [-4, 4]:
		for dj in [-4, 4]:
			for E in exc.get(Vector2i(floori((q.x + di) / 8.), floori((q.y + dj) / 8.)), []): if E.b == b and E.k == k and not nex.has(E): nex.append(E)
func loc(O, X, Y, q: Vector2) -> Vector2:
	var r := q - Vector2(O[0], O[1]); var a := Vector2(X[0], X[1]); var c := Vector2(Y[0], Y[1]); return Vector2(r.dot(a) / a.length_squared(), r.dot(c) / c.length_squared())
func space(q: Vector2) -> Dictionary:             # 방/큰 공간 찾기(직전 것 먼저)
	if hot.has("r") and I.inside_quad(hot.r.q, q): return hot
	for r in sp: if I.inside_quad(r.q, q): hot = {r = r, J = I.mod[r.m], m = r.m}; return hot
	hot = {}; return hot
var ons := false
func inz(q: Vector2) -> float:
	var B = I.info[b]; var Hh := float(B.H); var z0 := float(B.z0); var zk := z0 + k * Hh; ons = false
	for s in nst:
		var l := loc(s.O, s.X, s.Y, q)
		if l.x < 0. or l.x > 4. or l.y < 0. or l.y > float(s.D): continue
		ons = true
		if l.y <= float(s.ya): return zk if absf(foot - zk) < Hh * .6 else z0 + round((foot - z0) / Hh) * Hh
		var r := clampf((l.y - float(s.ya)) / (float(s.yb) - float(s.ya)), 0., 1.); var best := 1e9
		for m in range(k - 1, k + 1):
			if not I.bld[b].floors.has(str(m)) or m + 1 > int(s.t): continue
			var z := z0 + m * Hh + r * Hh * .5 if l.x > 2. else z0 + (m + 1) * Hh - r * Hh * .5
			if absf(z - foot) < absf(best - foot): best = z
		return best if best < 1e8 else zk
	var C := space(q)
	if C.has("J") and C.J.has("hf"):
		var l := loc(C.r.O, C.r.X, C.r.Y, q)
		for f in C.J.hf:
			var a := minf(f[1], f[3]); var c := maxf(f[1], f[3])
			if l.x < float(f[0]) or l.x > float(f[2]) or l.y < a or l.y > c: continue
			if f.size() == 5: return zk + float(f[4])
			var t := (l.x - float(f[0])) / (float(f[2]) - float(f[0]))
			if f[4] is String and f[4] == "r": return zk + lerpf(f[5], f[6], t)
			t = (l.y - float(f[1])) / (float(f[3]) - float(f[1])); return zk + (floorf(clampf(t, 0., .999) * float(f[5])) + 1.) * float(f[6])
	return zk
func blocked(q: Vector2) -> bool:                 # 가구
	var C := space(q)
	if not C.has("m") or not N.fur.has(C.m): return false
	var l := loc(C.r.O, C.r.X, C.r.Y, q) * 10.; var F = N.fur[C.m]; var w := int(F[1]); var h := int(F[2]); var st := int(F[3]); var o := int(F[0])
	for d in [Vector2.ZERO, Vector2(RF * 10., 0), Vector2(-RF * 10., 0), Vector2(0, RF * 10.), Vector2(0, -RF * 10.)]:
		var i := int(l.x + d.x); var j := int(l.y + d.y)
		if i >= 0 and j >= 0 and i < w and j < h and (fur[o + j * st + (i >> 3)] >> (i & 7)) & 1: return true
	return false
func fits(q: Vector2) -> bool:
	var z := inz(q)
	if z - foot > .47 or foot - z > .6: return false
	return not blocked(q) or blocked(p)
func in1(d: Vector2):
	near_walls(p); var q := inpush(p + d, R)
	if not fits(q):
		var C := space(p); var ax := Vector2(1, 0)
		if C.has("r"): ax = Vector2(C.r.X[0], C.r.X[1]).normalized()
		var ay := ax.orthogonal(); var c := [ax * d.dot(ax), ay * d.dot(ay)]
		if absf(d.dot(ay)) > absf(d.dot(ax)): c.reverse()
		var ok := false
		for e in c:
			if e.length() < .003: continue
			q = inpush(p + e, R)
			if fits(q): ok = true; break
		if not ok: return
	p = q; foot = inz(p); var B = I.info[b]; var r := (foot - float(B.z0)) / float(B.H)
	if not ons: pass                             # 층은 계단에서만 바뀐다(높은 객석·관람석은 같은 층)
	elif r > k + .53 and I.bld[b].floors.has(str(k + 1)): k += 1; reset(); near_walls(p)
	elif r < k - .53 and I.bld[b].floors.has(str(k - 1)): k -= 1; reset(); near_walls(p)
	for E in nex:
		var v: Vector2 = p - E.c; var a: float = v.dot(E.n)
		if a > .05 and a < 1.2 and absf(v.x * E.n.y - v.y * E.n.x) < E.w * .5 + .1: mode = OUT; b = ""; reset(); var z := ground(p, foot); foot = z if z > 0. else foot; return
	for i in nev:
		var l := evloc(i, p)
		if l.y > -.34 and l.y < .3 and absf(l.x) < .36 and cabdoor.is_valid() and cabdoor.call(b, i, k): mode = CAB; cab = {b = b, e = i}; return
func inpush(q: Vector2, r: float) -> Vector2:
	for it in 3:
		var hit := false
		for n in ls:
			var i := n * 4; var a := Vector2(S[i], S[i + 1]); var e := Vector2(S[i + 2], S[i + 3]) - a; var L := e.length_squared()
			if L < 1e-6: continue
			var d := q - a - e * clampf((q - a).dot(e) / L, 0., 1.); var l := d.length()
			if l < r and l > 1e-4: q += d * ((r - l) / l); hit = true
		if not hit: break
	return q
# ---------------------------------------------------------------- 승강기
func evloc(i: int, q: Vector2) -> Vector2:        # x: 문 가운데에서 옆, y: 안쪽(m)
	var e = I.bld[b].evs[i]; var X := Vector2(e.X[0], e.X[1]); var o := Vector2(e.O[0], e.O[1]) + X * 2.; var r := q - o; return Vector2(r.dot(X.normalized()), r.dot(Vector2(e.Y[0], e.Y[1]).normalized()))
func cab1(d: Vector2):
	var i: int = cab.e; var e = I.bld[b].evs[i]; var X := Vector2(e.X[0], e.X[1]); var Y := Vector2(e.Y[0], e.Y[1]).normalized(); var o := Vector2(e.O[0], e.O[1]) + X * 2.; X = X.normalized(); var l := evloc(i, p + d); var op: bool = cabdoor.is_valid() and cabdoor.call(b, i, k)
	l.y = clampf(l.y, -9. if op else .40, 1.40); l.x = clampf(l.x, -.27, .27) if l.y < .38 else clampf(l.x, -.54, .54); p = o + X * l.x + Y * l.y
	if l.y < -.36: mode = IN; cab = null; reset(); near_walls(p); foot = inz(p)
# ---------------------------------------------------------------- 공통
func go(d: Vector2, st := .1) -> Vector2:
	var a := p; var n := ceili(d.length() / st)
	for i in n:
		match mode:
			OUT: out1(d / n)
			IN: in1(d / n)
			CAB: cab1(d / n)
	return p - a
func clear(q: Vector2, r := .10) -> Vector2:      # 머리가 벽을 뚫지 않게
	if mode == OUT: return pushout(q, r)
	if mode == IN: near_walls(p); return inpush(q, r)
	return q
func place(q: Vector2, z: float):                 # 순간이동
	cab = null; reset(); p = q; foot = z; low = false; var a: Array = I.locate(Vector3(q.x, z + .5, -q.y))
	if a.is_empty(): mode = OUT; b = ""; var g := ground(q, z); foot = g if g > 0. else z; low = deep(q, foot)
	else: low = false; mode = IN; b = a[0]; k = a[1]; near_walls(p); foot = inz(q)
	if mode != IN or not cabdoor.is_valid(): return
	for i in nev:                                  # 문이 열린 승강기 칸 안으로 내려앉았을 때
		var l := evloc(i, p)
		if l.y > -.34 and l.y < 1.7 and absf(l.x) < .9 and cabdoor.call(b, i, k): mode = CAB; cab = {b = b, e = i}; cab1(Vector2.ZERO); return
func save() -> Array: return [mode, b, k, foot, p, cab]
func restore(s: Array): mode = s[0]; b = s[1]; k = s[2]; foot = s[3]; p = s[4]; cab = s[5]; low = mode == OUT and deep(p, foot); reset()
func probe(to: Vector2) -> Array:                 # 곧장 걸어가면 어디까지 가나 -> [위치, 높이]
	var s := save(); var dd := to - p; var n := ceili(dd.length() / .2)
	for i in n:
		var a := p; go(dd / n, .2)
		if p.distance_to(a) < .03: break
	var r := [p, foot]; restore(s); return r
