class_name Missions
## 끝없이 생성되는 의뢰. 보상과 난이도는 레벨을 따라 올라간다
static func offers(star: Dictionary, bodies: Array[Body], station: Body) -> Array:
	var slot := int(Time.get_unix_time_from_system() / 1200.0) + int(G.d.stats.get("done", 0)); var r := U.rng(hash(star.id) + slot * 31 + station.id); var o := []
	var near := G.cat.near(star.pos, G.jump_range() * 0.95, star.gal, 24).filter(func(s): return s.id != star.id)
	for i in 6:
		var q := r.randf(); var lv := G.level(); var k := 1.0 + lv * 0.12; var m := {"id": "%s-%d-%d" % [star.id, slot, i], "have": 0, "need": 1}
		if q < .3 and near.size() > 0:
			var t: Dictionary = near[r.randi() % near.size()]; var c: String = ["의약품", "온실 씨앗", "실험용 고양이", "반도체", "김치 통조림", "비밀 서류", "양자 배터리"][r.randi() % 7]
			m.merge({"type": "deliver", "star": t.id, "title": "%s 배달" % c, "text": "%s(%s)에 있는 정거장에 %s 전달" % [t.name, U.dist_str((t.pos as Vector3).distance_to(star.pos) * U.PC), c], "cr": int((900 + 260 * (t.pos as Vector3).distance_to(star.pos)) * k)}, true)
		elif q < .5:
			var n := r.randi_range(3, 6 + lv / 3); m.merge({"type": "scan", "need": n, "title": "천체 조사 %d곳" % n, "text": "처음 보는 행성, 위성, 생물을 %d번 스캔" % n, "cr": int(280 * n * k)}, true)
		elif q < .72:
			var ore: String = Gen.ORES[mini(r.randi() % (5 + lv / 2), Gen.ORES.size() - 3)]; var n := r.randi_range(8, 15 + lv); m.merge({"type": "mine", "ore": ore, "need": n, "title": "%s %d개 채굴" % [ore, n], "text": "행성 표면이나 소행성에서 %s 채굴 (캔 것은 그대로 가짐)" % ore, "cr": int((400 + n * Gen.ORE_PRICE[ore] * 0.8) * k)}, true)
		elif q < .82:
			var bk: String = ["산딸기", "갓버섯", "들꽃", "약초", "목재", "토양 샘플", "운석 조각", "사막장미", "서리꽃", "발광버섯", "젤리 열매", "별꽃"][r.randi() % mini(6 + lv / 2, 12)]; var n := r.randi_range(4, 8 + lv / 2); m.merge({"type": "mine", "ore": bk, "need": n, "title": "%s %d개 채취" % [bk, n], "text": "행성 표면에서 %s 채취 (모은 것은 그대로 가짐)" % bk, "cr": int((420 + n * Gen.cost(bk) * 1.2) * k)}, true)
		elif q < .91:
			var kd: String = ["rock", "desert", "ice", "lava", "terra", "toxic", "crystal", "gas"][r.randi() % 8]; var b := Body.new(); b.kind = kd; m.merge({"type": "land", "kind": kd, "title": "%s 답사" % b.kind_ko(), "text": "아무 %s%s 착륙해 환경 자료 수집" % [b.kind_ko(), "에"], "cr": int(1400 * k)}, true)
		else:
			var n := 3 + lv / 5; m.merge({"type": "bounty", "need": n, "title": "폭주 드론 %d기 제거" % n, "text": "소행성 지대를 어지럽히는 고장난 채굴 드론을 함선 레이저로 정지", "cr": int(650 * n * k)}, true)
		if not o.any(func(x): return x.title == m.title): o.append(m)
	return o

static func accept(m: Dictionary) -> void:
	if G.d.missions.size() >= 6: G.say("의뢰는 6개까지 맡을 수 있습니다", Color(1, .5, .3)); return
	for q in G.d.missions: if q.id == m.id: return
	G.d.missions.append(m); Sfx.play("confirm"); G.say("의뢰 수락: " + m.title); G.changed.emit()

static func event(t: String, a: Dictionary) -> void:
	for m in G.d.missions.duplicate():
		if m.type != t: continue
		if t == "mine" and m.ore != a.ore: continue
		if t == "deliver" and m.star != a.star: continue
		if t == "land" and m.kind != a.kind: continue
		m.have = int(m.have) + int(a.get("n", 1))
		if m.have >= int(m.need):
			G.d.missions.erase(m); G.d.stats["done"] = int(G.d.stats.get("done", 0)) + 1; Sfx.play("levelup"); G.say("의뢰 완료: %s   +%s cr" % [m.title, U.comma(m.cr)], Color(1, .85, .3)); G.credits(int(m.cr)); G.xp(int(m.cr) / 25 + 20)
