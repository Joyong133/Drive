extends Node
## 개발용: 종류별 행성이 있는 별 찾기
func _ready() -> void:
	var f := {}
	for i in range(1, 400):
		var s: Dictionary = G.cat.by_id("h:%d" % i)
		if s.id == "sol": continue
		for b in Gen.system(s):
			if not b.landable() or b.is_gas(): continue
			var k := "%s%s" % [b.kind, "+" if b.life > 0 else ""]
			if not f.has(k): f[k] = []
			if f[k].size() < 4: f[k].append("%s %s" % [s.id, b.name])
	for k in f: print(k, " ", f[k])
	get_tree().quit()
