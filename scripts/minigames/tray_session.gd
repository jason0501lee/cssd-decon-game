class_name TraySession
extends RefCounted
## 一盤盤包的分類邏輯（不含畫面），方便測試。
## 流程：sort（逐件分類）→ string（環柄器械串 L/S）→ report（結算）

const DEST_NAMES := {
	"tray": "器械籃", "ware": "器皿籃", "linen": "布類回收桶",
	"bin_blue": "一般垃圾（藍）", "bin_red": "生物醫療廢棄物（紅）", "repair": "送修籃",
}
const DESTS := ["tray", "ware", "linen", "bin_blue", "bin_red", "repair"]

var tray: Dictionary
var pieces: Array = []        # 每一件 {uid, it, cond, band, mag, wipe, placed, str}
var index := 0                # 目前在分類第幾件
var phase := "sort"           # sort / string / done
var string_queue: Array = []
var string_index := 0
var mistakes: Array = []      # 文字說明
var earned := 0
var _first_try := true


func _init(t: Dictionary, day: int = 1, seed: int = 0) -> void:
	tray = t
	var rng := RandomNumberGenerator.new()
	if seed != 0:
		rng.seed = seed
	else:
		rng.randomize()
	var uid := 0
	for row in t.items:
		for i in int(row.qty):
			pieces.append({"uid": uid, "it": DB.item(row.id), "cond": "", "band": false, "mag": false, "wipe": false, "placed": "", "str": ""})
			uid += 1
	_assign_defects(rng, day)
	# 洗牌
	for i in range(pieces.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp = pieces[i]
		pieces[i] = pieces[j]
		pieces[j] = tmp


func _assign_defects(rng: RandomNumberGenerator, day: int) -> void:
	var inst := pieces.filter(func(p): return p.it.get("type") != null)
	if inst.is_empty():
		return
	var n: int = 1 if day <= 1 else (2 if day == 2 else rng.randi_range(2, 4))
	n = mini(n, inst.size())
	for k in n:
		var p: Dictionary = inst.pop_at(rng.randi_range(0, inst.size() - 1))
		var cands: Array = DB.conditions.filter(func(c): return p.it.type in c.types)
		if day <= 1 and k == 0:
			p.cond = "rust"
			p.band = true          # 第一天：綁橡皮筋的鏽蝕器械，最好認
			continue
		var total := 0
		for c in cands:
			total += int(c.weight)
		var r := rng.randi_range(1, total)
		for c in cands:
			r -= int(c.weight)
			if r <= 0:
				p.cond = c.id
				break
		p.band = DB.condition(p.cond).get("repair", false) and rng.randf() < 0.3


# ------------------------------------------------------------ 查詢
func current() -> Dictionary:
	if phase == "sort" and index < pieces.size():
		return pieces[index]
	if phase == "string" and string_index < string_queue.size():
		return string_queue[string_index]
	return {}


func is_repair(p: Dictionary) -> bool:
	return p.cond != "" and DB.condition(p.cond).get("repair", false)


func correct_dest(p: Dictionary) -> String:
	var d := DB.base_dest(p.it)
	if d == "tray" and is_repair(p):
		return "repair"
	return d


## 清單上要清點的品項（器械＋器皿），回傳 [{id, name, qty, n}]
func checklist() -> Array:
	var rows := []
	for row in tray.items:
		var it := DB.item(row.id)
		if it.dest != "keep":
			continue
		var n := 0
		for p in pieces:
			if p.it.id == row.id and p.placed in ["tray", "ware", "repair"]:
				n += 1
		rows.append({"id": row.id, "name": it.name, "qty": int(row.qty), "n": n, "pieces": it.get("pieces")})
	return rows


## 檢查：放大鏡 / 擦拭。回傳要顯示的文字。
func inspect(p: Dictionary, tool: String) -> String:
	p[tool] = true
	if p.band and tool == "mag":
		return "綁著一條橡皮筋：使用單位標記這支有問題。" + (" " + DB.condition(p.cond).magnify if p.cond != "" else "")
	if p.cond == "":
		return "看起來沒有異常。" if tool == "mag" else "擦拭後很乾淨，沒有異常。"
	var c := DB.condition(p.cond)
	return c.magnify if tool == "mag" else c.wipe


func look_text(p: Dictionary) -> String:
	var parts := []
	if p.band:
		parts.append("上面綁著一條橡皮筋。")
	if p.cond != "":
		parts.append(DB.condition(p.cond).look)
	if parts.is_empty():
		return "外觀看起來正常。" if p.it.get("type") != null else ""
	return " ".join(parts)


# ------------------------------------------------------------ 分類
## 回傳 {ok: bool, msg: String}。放錯大類會立即提示；送修判斷要到結算才揭曉。
func choose(dest: String) -> Dictionary:
	var p := current()
	if p.is_empty() or phase != "sort":
		return {"ok": false, "msg": ""}
	var base := DB.base_dest(p.it)
	var accepted := dest == base or (base == "tray" and dest == "repair")
	if not accepted:
		var msg := _why(p, dest)
		mistakes.append("%s 放到%s（應該放%s）" % [p.it.name, DEST_NAMES[dest], DEST_NAMES[base]])
		earned -= Game.PAY.bad
		_first_try = false
		return {"ok": false, "msg": msg}
	p.placed = dest
	if _first_try:
		earned += Game.PAY.ok
	_first_try = true
	index += 1
	if index >= pieces.size():
		_start_string_phase()
	return {"ok": true, "msg": "%s → %s" % [p.it.name, DEST_NAMES[dest]]}


func _why(p: Dictionary, dest: String) -> String:
	var cat: String = p.it.category
	match cat:
		"器械":
			return "這是器械：放器械籃。如果檢查出鏽蝕、彎曲、斷裂、裂痕，才放送修籃。"
		"不鏽鋼容器":
			return "這是不鏽鋼器皿（碗、杯、盤、彎盆）：放器皿籃。"
		"布類":
			return "布類（治療巾、包布、洞巾）丟布類回收桶，不用點件數。"
		"敷料耗材":
			return "紗布、棉球這些敷料丟一般垃圾（藍桶）。"
	return "放錯位置了。"


# ------------------------------------------------------------ 串架
func _start_string_phase() -> void:
	string_queue = pieces.filter(func(p): return p.placed == "tray" and p.it.get("ring", false))
	string_index = 0
	_first_try = true
	phase = "string" if not string_queue.is_empty() else "done"


func choose_stringer(k: String) -> Dictionary:
	var p := current()
	if p.is_empty() or phase != "string":
		return {"ok": false, "msg": ""}
	var want: String = p.it.get("stringer", "L")
	if k != want:
		mistakes.append("%s 串到 %s 串架（%s 吋應該串 %s）" % [p.it.name, k, _inch(p.it.size), want])
		earned -= Game.PAY.bad
		_first_try = false
		return {"ok": false, "msg": "%s 是 %s 吋：5 吋以上（含）串 L，5 吋以下串 S。" % [p.it.name, _inch(p.it.size)]}
	p.str = k
	if _first_try:
		earned += Game.PAY.string_ok
	_first_try = true
	string_index += 1
	if string_index >= string_queue.size():
		phase = "done"
	return {"ok": true, "msg": "%s → %s 串架" % [p.it.name, k]}


static func _inch(v: float) -> String:
	return str(int(v)) if is_equal_approx(v, round(v)) else str(v)


# ------------------------------------------------------------ 結算
func report() -> Dictionary:
	var missed := []
	var caught := []
	var false_rep := []
	var normal := []
	for p in pieces:
		if p.it.get("type") == null:
			continue
		var c := DB.condition(p.cond) if p.cond != "" else {}
		if is_repair(p):
			if p.placed == "repair":
				caught.append("%s（%s%s）" % [p.it.name, c.name, "、橡皮筋" if p.band else ""])
			else:
				missed.append("%s（%s）" % [p.it.name, c.name])
		elif p.placed == "repair":
			false_rep.append("%s（%s）" % [p.it.name, c.get("name", "沒有異常")])
		elif p.cond != "":
			normal.append("%s（%s）" % [p.it.name, c.name])
	var total := earned + caught.size() * Game.PAY.ok * 2 - missed.size() * Game.PAY.miss_repair - false_rep.size() * Game.PAY.false_repair
	var all_m := mistakes.duplicate()
	for m in missed:
		all_m.append("漏檢：" + m)
	for m in false_rep:
		all_m.append("不必要的送修：" + m)
	return {
		"code": tray.code, "name": tray.name, "unit": tray.get("unit", ""),
		"earned": total, "mistakes": all_m, "missed": missed, "caught": caught,
		"false_repair": false_rep, "normal": normal,
		"count": pieces.filter(func(p): return p.placed in ["tray", "ware", "repair"]).size(),
		"str_l": pieces.filter(func(p): return p.str == "L").size(),
		"str_s": pieces.filter(func(p): return p.str == "S").size(),
	}
