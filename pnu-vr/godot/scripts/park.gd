extends RefCounted
## 넉넉한터 지하주차장을 언제 그리나. on: 안에 있거나 입구로 들여다보일 때. sealed: 안에서 바깥이 전혀 안 보일 때(바깥을 통째로 쉰다)
var M := []; var on := false; var sealed := false; var W; var und := Node3D.new(); var plug := []
func setup(world): W = world; W.add_child(und); und.visible = false
func mouths(L: Array):                            # [바깥 끝 x y, 안쪽 끝 x y, 반폭, 밖에서 보이는 거리(0 = 계단)]
	for m in L: var c := Vector2(m[0], m[1]); var e := Vector2(m[2], m[3]); var l := c.distance_to(e); M.append({c = c, u = (e - c) / l, l = l, h = float(m[4]), r = float(m[5])})
func tick(p: Vector2, low: bool) -> bool:         # 바뀌었으면 true
	var a := low; var s := low; var k := 1.12 if on else 1.
	for m in M:
		var d: Vector2 = p - m.c; var u: float = d.dot(m.u); var v := absf(d.cross(m.u))
		if not a:
			if m.r > 0.: a = u < 1. and u > -m.r * k and v < m.h * (1. - 2. * u / m.l) + 3.
			else: a = d.length() < 20. * k
		if s and u > -2.: s = not (v < m.h + 1.5 if u < m.l + .5 else (m.r > 0. or u < m.l + 4.5) and v < m.h * (2. * u / m.l - 1.) + 1.5)
	if a == on and s == sealed: return false
	var was := on; on = a; sealed = s; und.visible = on; W.out.visible = not s; W.inner.visible = not s
	for q in plug: q.visible = not on
	return on != was
