extends Node
var n := 0
func _process(_d: float) -> void:
	n += 1
	if n % 30 == 0 and n < 1500 and Game.stage: for m in Game.stage.mons: print(n / 30, " st ", m.state, " t %.1f bur %.1f hp %.2f dist %.1f y %.1f phase %d" % [m.t, m.bur, m.hp / m.mhp, m.position.distance_to(Game.player.pos), m.get_child(0).position.y, m.phase])
