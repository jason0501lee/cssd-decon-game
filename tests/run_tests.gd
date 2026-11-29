extends Node
## 自動測試：godot --headless --path . res://tests/test_runner.tscn
## 檢查資料完整、劇情跳轉正確、分類規則與計分正確。全部通過會印出 ALL PASS。

var fails := 0
var checks := 0
var DBn: Node
var GameN: Node


func _ready() -> void:
	await get_tree().process_frame
	DBn = DB
	GameN = Game
	test_data()
	test_dialogue()
	test_session_perfect()
	test_session_mistakes()
	test_session_many_seeds()
	print("ALL PASS（%d 項檢查）" % checks if fails == 0 else "FAILED: %d / %d" % [fails, checks])
	get_tree().quit(1 if fails else 0)


func check(cond: bool, msg: String) -> void:
	checks += 1
	if not cond:
		fails += 1
		printerr("✗ " + msg)


func test_data() -> void:
	check(DBn.items.size() > 50, "品項數量")
	check(DBn.trays.size() == 12, "盤包數量 12")
	for t in DBn.trays:
		for row in t.items:
			check(DBn.items.has(row.id), "%s 的品項 %s 存在" % [t.code, row.id])
	for id in DBn.items:
		var it: Dictionary = DBn.items[id]
		if it.get("ring", false):
			var want := "L" if it.size >= 5.0 else "S"
			check(it.stringer == want, "%s 串架 %s（%.1f 吋）" % [it.name, it.stringer, it.size])
		check(DBn.icon_of(it) >= 0, "%s 有圖示" % it.name)
	for q in DBn.quiz:
		check(int(q.answer) < q.options.size(), "題目答案索引：" + q.q)
	for c in DBn.conditions:
		check(c.has("look") and c.has("magnify") and c.has("wipe"), "狀況欄位完整：" + c.id)


func test_dialogue() -> void:
	var dir := DirAccess.open("res://data/dialogue")
	for fn in dir.get_files():
		if not fn.ends_with(".dlg"):
			continue
		var labels := DlgParser.parse_file("res://data/dialogue/" + fn)
		check(not labels.is_empty(), fn + " 解析成功")
		for e in DlgParser.validate(labels):
			check(false, fn + "：" + e)
	# 世界場景會用到的段落都要存在
	var ch1 := DlgParser.parse_file("res://data/dialogue/ch1.dlg")
	for lb in ["intro", "locker", "door_locked", "senior", "window_deliver", "window_empty", "table_start", "table_need_tray",
			"after_perfect", "after_mistakes", "after_missed", "day_end_confirm", "new_day", "sink", "washer", "bin_red", "bin_blue", "bin_linen", "shelf", "sign"]:
		check(ch1.has(lb), "ch1.dlg 有段落 " + lb)
	var t := DlgParser.parse("~ a\nsenior|happy: 你好\n? 問題\n- 甲 => b\n- 乙 => END [if x]\n~ b\n[money 5]\n[if !x] => END")
	check(t.a[0].who == "senior" and t.a[0].emo == "happy", "台詞解析")
	check(t.a[1].t == "choice" and t.a[1].options.size() == 2 and t.a[1].options[1].cond == "x", "選項解析")
	check(t.b[1].t == "if" and t.b[1].cond == "!x", "條件解析")


## 全部照正確答案做：不應有任何錯誤
func play_perfect(s: TraySession) -> void:
	while s.phase == "sort":
		var p := s.current()
		s.inspect(p, "mag")
		var r := s.choose(s.correct_dest(p))
		check(r.ok, "正確分類被接受：%s → %s" % [p.it.name, s.correct_dest(p)])
	while s.phase == "string":
		var p := s.current()
		check(s.choose_stringer(p.it.stringer).ok, "正確串架：" + p.it.name)


func test_session_perfect() -> void:
	for t in DBn.trays:
		var s := TraySession.new(t, 3, 1234)
		play_perfect(s)
		var r := s.report()
		check(s.phase == "done", t.code + " 流程走完")
		check(r.mistakes.is_empty(), "%s 完美操作沒有錯誤：%s" % [t.code, r.mistakes])
		check(r.missed.is_empty(), t.code + " 沒有漏檢")
		check(r.earned > 0, t.code + " 有收入")
		var expect := 0
		for row in t.items:
			if DBn.item(row.id).dest == "keep":
				expect += int(row.qty)
		check(r.count == expect, "%s 清點件數 %d == %d" % [t.code, r.count, expect])
		for row in s.checklist():
			check(row.n == row.qty, "%s 清單 %s 全部打勾" % [t.code, row.name])


func test_session_mistakes() -> void:
	var s := TraySession.new(DBn.tray("K160"), 1, 42)   # 第一天：保證有一支綁橡皮筋的鏽蝕器械
	var banded := s.pieces.filter(func(p): return p.band)
	check(banded.size() == 1 and banded[0].cond == "rust", "第一天有一支綁橡皮筋的鏽蝕器械")
	var before := s.earned
	# 第一件故意放錯大類
	var p := s.current()
	var wrong := "bin_red" if DBn.base_dest(p.it) != "bin_red" else "tray"
	check(not s.choose(wrong).ok, "放錯大類會被擋下")
	check(s.earned == before - GameN.PAY.bad, "放錯扣錢")
	check(s.current() == p, "放錯後同一件還在")
	# 其餘：器械全部丟器械籃（故意漏檢）
	while s.phase == "sort":
		var q := s.current()
		var d: String = DBn.base_dest(q.it)
		s.choose(d)
	while s.phase == "string":
		s.choose_stringer(s.current().it.stringer)
	var r := s.report()
	check(r.missed.size() == 1, "漏檢被抓出來：%s" % [r.missed])
	check(r.mistakes.size() == 2, "錯誤共 2 筆（放錯 1、漏檢 1）：%s" % [r.mistakes])


func test_session_many_seeds() -> void:
	for seed in range(1, 200):
		var t: Dictionary = DBn.trays[seed % DBn.trays.size()]
		var s := TraySession.new(t, 1 + seed % 6, seed)
		for p in s.pieces:
			if p.cond != "":
				check(p.it.get("type") != null, "只有器械會有異常狀況")
				check(p.it.type in DBn.condition(p.cond).types, "%s 的狀況 %s 適用此型別" % [p.it.name, p.cond])
		play_perfect(s)
		check(s.report().mistakes.is_empty(), "seed %d 完美操作無錯誤" % seed)
