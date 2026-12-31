extends Node
## Shared run state, player statistics and the scene switch between hub and floors.
signal stats
var main: Node; var player; var stage; var xr := false; var hp := 100.0; var ep := 50.0; var guard := 100.0; var flasks := 3; var combo := 0; var combo_t := 0.0; var floor_n := 0; var revived := false; var buff := 0.0; var run := {}
func power() -> float: return Db.scale(float(Save.d.lv))
func max_hp() -> float: return 100.0 * power() * (1.2 if Save.has_charm("heart") else 1.0)
func max_ep() -> float: return 100.0 + (30.0 if Save.has_charm("wick") else 0.0)
func max_flask() -> int: return 3 + (1 if Save.has_charm("oil") else 0)
func attack() -> float: return Db.sword_atk(int(Save.d.sword), Save.sword_up()) * (1.0 + .012 * (int(Save.d.lv) - 1)) * (1.12 if Save.has_charm("edge") else 1.0) * (1.6 if buff > 0 else 1.0)
func crit() -> float: return Db.SWORDS[int(Save.d.sword) - 1][2] + (.10 if Save.has_charm("eye") else 0.0)
func perk() -> String: return Db.SWORDS[int(Save.d.sword) - 1][3]
func dmg_mul() -> float: return [.55, 1.0, 1.4][int(Save.opt("diff"))] * (.85 if Save.has_charm("guard") else 1.0) * (1.0 - minf(.4, .08 * float(run.get("deaths", 0))))   # every fall on a floor makes the next try a little kinder
func refill() -> void: hp = max_hp(); ep = maxf(ep, 50.0); guard = 100.0; flasks = max_flask(); revived = false; stats.emit()
func heal(a: float) -> void: hp = minf(max_hp(), hp + a); stats.emit()
func gain_ep(a: float) -> void: ep = clampf(ep + a, 0, max_ep()); stats.emit()
func gain_ash(a: int) -> int: var g := int(a * (1.4 if Save.has_charm("greed") else 1.0)); Save.d.ash += g; run.ash = int(run.get("ash", 0)) + g; stats.emit(); return g
func gain_xp(a: int) -> bool:
	Save.d.xp = int(Save.d.xp) + a; run.xp = int(run.get("xp", 0)) + a; var up := false
	while int(Save.d.xp) >= Db.need_xp(int(Save.d.lv)) and int(Save.d.lv) < 120: Save.d.xp = int(Save.d.xp) - Db.need_xp(int(Save.d.lv)); Save.d.lv = int(Save.d.lv) + 1; up = true
	if up: hp = max_hp(); Sfx.ui("levelup", -3); if player: player.toast("레벨 %d" % int(Save.d.lv), "체력과 공격력이 올랐습니다", Color(1, .85, .45))
	stats.emit(); return up
func art_ok(k: String) -> bool: return maxi(int(Save.d.cleared), floor_n - 1) >= int(Db.ARTS[k][1]) - 1
func give_sword(i: int) -> bool:
	if Save.d.swords.has(str(i)): return false
	Save.d.swords[str(i)] = 0; Save.d.sword = i; if player: player.equip()
	return true
func go(n: int) -> void: main.travel(n)
func _process(dt: float) -> void:
	combo_t -= dt; buff = maxf(0.0, buff - dt)
	if combo_t <= 0: combo = 0
	Save.d.time = float(Save.d.time) + dt
func shader(k: String, v) -> void: RenderingServer.global_shader_parameter_set(k, v)
