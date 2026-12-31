extends Node
## Every monster attacks a player who just stands there: does each attack really reach?
## godot --headless --path . --fixed-fps 30 -- bot duel=mosshound,moth
var ks := []; var i := -1; var t := 99.0; var m: Monster; var stay := 45.0; var log := {}
func _ready() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("duel="): ks = Array(a.substr(5).split(","))
	Save.d = Save.DEF.duplicate(true); await Game.main.travel(10); Game.stage.phase = 9
	for g in Game.stage.mons: g.queue_free()
	Game.stage.mons.clear(); Game.stage.guards.clear(); Game.player.pos = Vector3(4, 1, 0)
func _process(dt: float) -> void:
	var pl := Game.player as Player
	if Game.stage == null or pl.frozen: return
	t += dt; Game.hp = Game.max_hp(); pl.inv = minf(pl.inv, .1); pl.vel = Vector3.ZERO; pl.pos.x = 4; pl.pos.z = 0
	if t < stay: return
	if m: m.queue_free(); Game.stage.mons.clear(); Game.stage.tokens.clear(); Game.stage.shots.clear_enemy()
	i += 1
	if i >= ks.size():
		var k := Monster.tally.keys(); k.sort()
		for q in k: print("T ", q, " ", Monster.tally[q][0], " ", Monster.tally[q][1])
		get_tree().quit(); return
	t = 0.0; m = Game.stage.spawn(ks[i], Vector3(-2, 1, 1), 0, {"guard": Db.mon(ks[i]).get("boss", false) == true}); m.wake(); stay = 45.0 if not m.boss else 80.0
