class_name Body
extends RefCounted
## 천체 하나. 위치는 항성계 좌표(m), GDScript float = 64bit
var id := 0
var name := ""
var kind := "rock"        # star rock desert terra ice lava gas icegiant toxic crystal bh neutron station
var parent: Body = null
var R := 1.0e6
var a := 0.0
var e := 0.0
var inc := 0.0
var node := 0.0
var peri := 0.0           # 근점 인수
var m0 := 0.0             # J2000 평균근점이각
var period := 1.0e9       # 초
var spin := 86400.0       # 자전주기(초, 음수=역행)
var spin0 := 0.0
var tilt := 0.0
var g := 9.8
var temp := 280.0
var atm := 0.0
var atm_col := Color(0.4, 0.6, 1.0)
var atm_name := "없음"
var pal: Array = []       # 4색 팔레트
var sea := 0.0
var cloud := 0.0
var ice := 0.0
var crater := 0.5
var life := 0             # 0 없음 1 식물 2 동물까지
var tex := ""
var macro := ""
var seed := 0
var ring := Vector2.ZERO
var ring_tex := ""
var desc := ""
var ores: Array = []
var poi := ""
var x := 0.0
var y := 0.0
var z := 0.0
var _t := -1.0e20
var _vx := 0.0
var _vy := 0.0
var _vz := 0.0
var _x0 := 0.0
var _y0 := 0.0
var _z0 := 0.0
# 렌더 상태
var mi: MeshInstance3D = null
var ringmi: MeshInstance3D = null
var mat: ShaderMaterial = null
var ta: Texture2D = null
var tb: Texture2D = null
var img: Image = null
var dist := 0.0
var dir := Vector3.FORWARD

func is_star() -> bool: return kind in ["star", "neutron", "bh"]
func is_gas() -> bool: return kind in ["gas", "icegiant"]
func landable() -> bool: return not is_star() and kind != "station"
func kind_ko() -> String:
	return {"star": "항성", "rock": "암석 행성", "desert": "사막 행성", "terra": "지구형 행성", "ice": "얼음 천체", "lava": "용암 행성", "gas": "가스 행성", "icegiant": "얼음 거성", "toxic": "외계 정글", "crystal": "수정 행성", "bh": "블랙홀", "neutron": "중성자별", "station": "우주정거장"}.get(kind, kind)

func _orbit(t: float) -> Array:
	var M := fposmod(m0 + TAU * t / period, TAU); var E := M + e * sin(M)
	for i in 4: E -= (E - e * sin(E) - M) / (1.0 - e * cos(E))
	var px := a * (cos(E) - e); var py := a * sqrt(1.0 - e * e) * sin(E)
	var cw := cos(peri); var sw := sin(peri); var cn := cos(node); var sn := sin(node); var ci := cos(inc); var si := sin(inc)
	var X := (cw * cn - sw * sn * ci) * px + (-sw * cn - cw * sn * ci) * py
	var Y := (cw * sn + sw * cn * ci) * px + (-sw * sn + cw * cn * ci) * py
	var Z := sw * si * px + cw * si * py
	return [X, Z, -Y]   # 황도 -> Godot(Y위)

func update(t: float) -> void:
	## 케플러 해를 가끔 풀고 사이는 선형 보간한다 (부모가 먼저 갱신돼 있어야 함)
	if a > 0.0:
		var step := period * 0.0004
		if absf(t - _t) > step:
			var p := _orbit(t); var q := _orbit(t + step)
			_x0 = p[0]; _y0 = p[1]; _z0 = p[2]; _t = t
			_vx = (q[0] - p[0]) / step; _vy = (q[1] - p[1]) / step; _vz = (q[2] - p[2]) / step
		var d := t - _t
		x = _x0 + _vx * d; y = _y0 + _vy * d; z = _z0 + _vz * d
	if parent:
		x += parent.x; y += parent.y; z += parent.z

func pole() -> Vector3:
	return Vector3(sin(tilt) * cos(node), cos(tilt), sin(tilt) * sin(node)).normalized()

func rot(t: float) -> Basis:
	## 열벡터 = 천체 고정축을 항성계 좌표로 나타낸 것 (천체->항성계)
	var p := pole(); var ax := p.cross(Vector3(0, 0, 1)).normalized()
	var ang := fposmod(spin0 + TAU * fposmod(t / spin, 1.0), TAU); ax = ax.rotated(p, ang)
	return Basis(ax, p, ax.cross(p))

func facts() -> String:
	var s := kind_ko()
	if kind == "station": return s
	s += "\n반지름  %s km" % U.comma(R / 1e3)
	if a > 0.0: s += "\n궤도  %s   공전  %s" % [U.dist_str(a), U.time_str(period)]
	if kind != "bh": s += "\n표면온도  %d°C" % (temp - 273.0)
	if not is_star(): s += "\n중력  %.2f g   하루  %s" % [g / 9.81, U.time_str(absf(spin))]
	if not is_star(): s += "\n대기  %s" % atm_name
	if life > 0: s += "\n생명 반응  %s" % ["", "식물", "식물 + 동물"][life]
	return s
