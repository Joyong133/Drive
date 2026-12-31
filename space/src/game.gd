extends Node
## 전역 상태 + 저장. 끝이 없는 진행: 레벨/업그레이드/의뢰 모두 상한 없음
signal toast(text: String, col: Color)
signal changed
const SAVE := "user://save.json"
var font: Font
var cat: Catalog
var time := 0.0            # J2000 이후 초
var time_scale := 1.0
var d := {}
const DEF := {"credits": 2500, "xp": 0, "star": "sol", "gal": 0, "cargo": {}, "fuel": 100.0, "up": {"engine": 1, "jump": 1, "tank": 1, "cargo": 1, "laser": 1, "scan": 1, "jet": 1}, "disc": {}, "codex": {}, "missions": [], "base": {}, "stats": {"dist": 0.0, "jumps": 0, "lands": 0, "mined": 0, "scans": 0, "time": 0.0, "steps": 0.0, "kills": 0, "picked": 0}, "opt": {"sfx": 0.8, "music": 0.7, "turn": 45, "vignette": 1, "scale": 1.0, "hz": 72, "invert": 0, "lines": 0, "labels": 1, "seat": 0.0}, "first": 1, "ach": {}, "visited": {}, "date_off": 0.0, "paint": 0}
const UP := {"engine": ["크루즈 엔진", "최고 속도", 1200], "jump": ["점프 드라이브", "점프 거리", 1800], "tank": ["연료 탱크", "연료 용량", 900], "cargo": ["화물칸", "적재량", 800], "laser": ["채굴 레이저", "채굴 속도와 화력", 1000], "scan": ["스캐너", "스캔 거리와 속도", 700], "jet": ["제트팩", "비행 시간과 추력", 700]}
const ACH := {"pick": ["첫 수확", "손으로 무언가를 채취하기"], "herbal": ["식물학자", "채취물 12종 모으기"], "friend": ["종을 넘은 우정", "동물에게 먹이 주기"], "first_jump": ["첫 성간 도약", "다른 별로 점프하기"], "moon": ["작은 한 걸음", "달에 착륙하기"], "mars": ["붉은 행성", "화성에 착륙하기"], "gasdive": ["구름 잠수부", "가스 행성 대기에 들어가기"], "bh": ["사건의 지평선 너머", "블랙홀을 통과하기"], "life": ["우리는 혼자가 아니다", "외계 동물 스캔하기"], "eva": ["유영", "우주 공간으로 나가기"], "base": ["개척자", "기지 구조물 세우기"], "sys10": ["방랑자", "항성계 10곳 방문"], "sys100": ["은하의 순례자", "항성계 100곳 방문"], "rich": ["백만장자", "1,000,000 크레딧 모으기"], "center": ["은하의 심장", "궁수자리 A*에 도착"], "home": ["귀향", "다른 별을 다녀와 지구에 착륙"], "speed": ["광속 돌파", "빛보다 빠르게 날기"], "ruin": ["고대의 목소리", "외계 유적 조사하기"]}

func _enter_tree() -> void:
	font = load("res://assets/font/Pretendard-SemiBold.otf")
	cat = Catalog.new(); d = DEF.duplicate(true); load_game()
	time = Time.get_unix_time_from_system() - 946728000.0 + d.date_off

func load_game() -> void:
	if not FileAccess.file_exists(SAVE) or OS.get_cmdline_user_args().has("--fresh"): return
	var j = JSON.parse_string(FileAccess.get_file_as_string(SAVE))
	if j is Dictionary: _merge(d, j)

func _merge(a: Dictionary, b: Dictionary) -> void:
	for k in b:
		if a.get(k) is Dictionary and b[k] is Dictionary: _merge(a[k], b[k])
		else: a[k] = b[k]

func save() -> void:
	if OS.get_cmdline_user_args().has("--fresh"): return
	d.date_off = time - (Time.get_unix_time_from_system() - 946728000.0)
	var f := FileAccess.open(SAVE + ".tmp", FileAccess.WRITE)
	if f: f.store_string(JSON.stringify(d)); f.close(); DirAccess.rename_absolute(SAVE + ".tmp", SAVE)

func _notification(w: int) -> void:
	if w == NOTIFICATION_APPLICATION_PAUSED or w == NOTIFICATION_WM_CLOSE_REQUEST: save()

func _process(dt: float) -> void:
	time += dt * time_scale; d.stats.time += dt

func opt(k: String) -> float: return float(d.opt[k])
func up(k: String) -> int: return int(d.up[k])
func up_cost(k: String) -> int: return int(UP[k][2] * pow(1.55, up(k) - 1))
func cargo_max() -> int: return 40 + 30 * (up("cargo") - 1)
func cargo_used() -> int:
	var n := 0
	for k in d.cargo: if not Gen.BIO.has(k): n += int(d.cargo[k])
	return n
func bag_max() -> int: return 60 + 30 * (up("cargo") - 1)
func bag_used() -> int:
	var n := 0
	for k in d.cargo: if Gen.BIO.has(k): n += int(d.cargo[k])
	return n
func fuel_max() -> float: return 100.0 + 40.0 * (up("tank") - 1)
func jump_range() -> float: return 5.0 * pow(1.28, up("jump") - 1)   # pc
func jump_cost(pc: float) -> float: return 12.0 + 38.0 * pc / jump_range()
func max_c() -> float: return 60.0 * pow(1.4, up("engine") - 1)
func level() -> int: return 1 + int(sqrt(float(d.xp) / 60.0))
func rank() -> String:
	var r := ["견습 조종사", "우주 비행사", "항해사", "탐험가", "선장", "개척자", "성간 탐사관", "은하 항해사", "전설의 방랑자", "별의 현자"]; var l := level(); return r[mini(l / 4, r.size() - 1)] + (" ★%d" % (l / 4 - r.size() + 1) if l / 4 >= r.size() else "")

func xp(n: int) -> void:
	var l := level(); d.xp += n
	if level() > l:
		var b := level() * 250; d.credits += b; Sfx.play("levelup"); say("레벨 %d 달성! %s  +%s cr" % [level(), rank(), U.comma(b)], Color(1, .85, .3))
	changed.emit()

func credits(n: int) -> void:
	d.credits += n
	if d.credits >= 1000000: ach("rich")
	changed.emit()

func add_cargo(k: String, n: int) -> int:
	var bio := Gen.BIO.has(k); var m := mini(n, bag_max() - bag_used() if bio else cargo_max() - cargo_used())
	if m <= 0: say("채집 가방이 가득 찼습니다. 먹거나 조합하거나 정거장에서 팔아 주세요" if bio else "화물칸이 가득 찼습니다. 정거장에서 팔아 주세요", Color(1, .5, .3)); return 0
	d.cargo[k] = int(d.cargo.get(k, 0)) + m; d.stats["picked" if bio else "mined"] += m; Missions.event("mine", {"ore": k, "n": m}); changed.emit(); return m

func say(t: String, c := Color(.8, .95, 1)) -> void: toast.emit(t, c)

func ach(k: String) -> void:
	if d.ach.has(k): return
	d.ach[k] = 1; Sfx.play("discover"); say("업적 달성: %s" % ACH[k][0], Color(1, .8, .35)); credits(1500); xp(60)

func discover(key: String, label: String, reward: int) -> bool:
	if d.disc.has(key): return false
	d.disc[key] = label; d.stats.scans += 1; Sfx.play("discover", -4); say("새로운 발견: %s   +%s cr" % [label, U.comma(reward)], Color(.5, 1, .8)); credits(reward); xp(maxi(5, reward / 12))
	return true
