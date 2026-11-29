extends Control
## WORKTABLE 小遊戲畫面：逐件分類 → 檢查 → 串架 → 結算。
## 規則都在 TraySession（tray_session.gd），這裡只負責畫面與操作。

var S: TraySession
var icons: Texture2D

var _top: Label
var _list: RichTextLabel
var _icon: TextureRect
var _defect: DefectView
var _name: Label
var _sub: Label
var _look: RichTextLabel
var _feedback: RichTextLabel
var _keys: Label
var _sort_box: VBoxContainer
var _str_box: VBoxContainer
var _result: PanelContainer
var _inspect_log: Array = []


func _ready() -> void:
	icons = load("res://assets/sprites/icons.png")
	var t: Dictionary = Game.current_tray
	if t.is_empty():
		t = Game.roll_tray()         # 直接開這個場景測試時用
		Game.current_tray = t
	S = TraySession.new(t, Game.day)
	_build()
	_refresh()
	_feedback_text("[color=#9aa5ac]打開包布。東西會一件一件拿起來：先看清楚，再按 1–6 放到正確位置。[/color]")


# ------------------------------------------------------------ 介面
func _build() -> void:
	var bg := ColorRect.new()
	bg.color = Color("161c20")
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	_top = _label(Vector2(6, 3), Game.C_AMBER)
	_top.size = Vector2(468, 14)

	var lp := _panel(Rect2(4, 20, 150, 176))
	_list = RichTextLabel.new()
	_list.bbcode_enabled = true
	_list.scroll_active = true
	lp.add_child(_list)

	var cp := _panel(Rect2(158, 20, 182, 176))
	var cv := VBoxContainer.new()
	cv.add_theme_constant_override("separation", 2)
	cp.add_child(cv)
	var ibox := CenterContainer.new()
	ibox.custom_minimum_size = Vector2(0, 50)
	cv.add_child(ibox)
	var holder := Control.new()
	holder.custom_minimum_size = Vector2(48, 48)
	ibox.add_child(holder)
	_icon = TextureRect.new()
	_icon.size = Vector2(48, 48)
	_icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_icon.stretch_mode = TextureRect.STRETCH_SCALE
	holder.add_child(_icon)
	_defect = DefectView.new()
	_defect.size = Vector2(48, 48)
	holder.add_child(_defect)
	_name = Label.new()
	_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	cv.add_child(_name)
	_sub = Label.new()
	_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_sub.add_theme_color_override("font_color", Game.C_MUTED)
	cv.add_child(_sub)
	_look = RichTextLabel.new()
	_look.bbcode_enabled = true
	_look.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_look.scroll_active = true
	_look.scroll_following = true
	cv.add_child(_look)

	var rp := _panel(Rect2(344, 20, 132, 176))
	var rv := VBoxContainer.new()
	rv.add_theme_constant_override("separation", 2)
	rp.add_child(rv)
	_sort_box = VBoxContainer.new()
	_sort_box.add_theme_constant_override("separation", 2)
	rv.add_child(_sort_box)
	var labels := ["1 器械籃", "2 器皿籃", "3 布類回收桶", "4 一般垃圾（藍）", "5 生物醫療（紅）", "6 送修籃"]
	for i in TraySession.DESTS.size():
		var d: String = TraySession.DESTS[i]
		_button(_sort_box, labels[i], _on_sort.bind(d))
	_button(_sort_box, "Q 放大鏡", _on_inspect.bind("mag"))
	_button(_sort_box, "E 紗布擦拭", _on_inspect.bind("wipe"))
	_str_box = VBoxContainer.new()
	_str_box.add_theme_constant_override("separation", 4)
	rv.add_child(_str_box)
	var tip := Label.new()
	tip.text = "串架\n5 吋以上（含）→ L\n5 吋以下 → S"
	tip.add_theme_color_override("font_color", Game.C_MUTED)
	_str_box.add_child(tip)
	_button(_str_box, "L 串架（≥5吋）", _on_string.bind("L"))
	_button(_str_box, "S 串架（<5吋）", _on_string.bind("S"))
	_str_box.hide()

	var fp := _panel(Rect2(4, 200, 472, 66))
	var fv := VBoxContainer.new()
	fp.add_child(fv)
	_feedback = RichTextLabel.new()
	_feedback.bbcode_enabled = true
	_feedback.custom_minimum_size = Vector2(0, 38)
	_feedback.scroll_active = false
	fv.add_child(_feedback)
	_keys = Label.new()
	_keys.add_theme_color_override("font_color", Game.C_MUTED)
	fv.add_child(_keys)


func _panel(r: Rect2) -> PanelContainer:
	var p := PanelContainer.new()
	p.position = r.position
	p.size = r.size
	add_child(p)
	return p


func _label(pos: Vector2, col: Color) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_color_override("font_color", col)
	add_child(l)
	return l


func _button(parent: Node, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


# ------------------------------------------------------------ 更新畫面
func _refresh() -> void:
	var t := S.tray
	var done := S.index if S.phase == "sort" else S.pieces.size()
	_top.text = "%s %s｜%s 送件　進度 %d/%d　串架 %s　NT$ %d" % [t.code, t.name, t.get("unit", ""), done, S.pieces.size(),
		"%d/%d" % [S.string_index, S.string_queue.size()] if S.phase != "sort" else "-", Game.money + S.earned]
	var rows := S.checklist()
	var txt := "[color=#f2c14e]清點單[/color]\n"
	for r in rows:
		var ok: bool = r.n == r.qty
		txt += "[color=%s]%s%d/%d %s[/color]\n" % ["#5fd08a" if ok else "#e3e8ea", "✓" if ok else "・", r.n, r.qty, r.name]
	txt += "[color=#9aa5ac]布類、敷料不用點[/color]"
	_list.text = txt

	var p := S.current()
	_sort_box.visible = S.phase == "sort"
	_str_box.visible = S.phase == "string"
	if p.is_empty():
		_icon.texture = null
		_defect.piece = {}
		_defect.queue_redraw()
		_name.text = ""
		_sub.text = ""
		_look.text = ""
		_keys.text = ""
		if S.phase == "done":
			_show_result()
		return
	var at := AtlasTexture.new()
	at.atlas = icons
	at.region = Rect2(DB.icon_of(p.it) * 32, 0, 32, 32)
	_icon.texture = at
	_defect.piece = p
	_defect.queue_redraw()
	_name.text = p.it.name
	var extra := ""
	if p.it.get("pieces") != null:
		extra = "（%s）" % "、".join(p.it.pieces)
	_sub.text = "%s・%s 吋%s" % [p.it.category, TraySession._inch(p.it.size), extra]
	var lt := S.look_text(p)
	var look := "[color=#cfd6da]%s[/color]" % lt if lt != "" else ""
	for line in _inspect_log:
		look += "\n" + line
	_look.text = look
	_keys.text = "1–6 分類　Q 放大鏡　E 擦拭" if S.phase == "sort" else "L 串 L 串架　S 串 S 串架"


func _feedback_text(bb: String) -> void:
	_feedback.text = bb


# ------------------------------------------------------------ 操作
func _on_sort(dest: String) -> void:
	if S.phase != "sort":
		return
	var r := S.choose(dest)
	if r.ok:
		_inspect_log.clear()
		_feedback_text("[color=#5fd08a]✓ %s[/color]" % r.msg)
	else:
		_feedback_text("[color=#ff6b6b]✗ -%d　%s[/color]" % [Game.PAY.bad, r.msg])
		_shake()
	_refresh()


func _on_inspect(tool: String) -> void:
	var p := S.current()
	if p.is_empty() or S.phase != "sort":
		return
	if p.it.get("type") == null:
		_feedback_text("[color=#9aa5ac]只有器械需要檢查。[/color]")
		return
	var res := S.inspect(p, tool)
	var tag := "放大鏡" if tool == "mag" else "擦拭"
	var line := "[color=#7fd3e6]%s：%s[/color]" % [tag, res]
	if not _inspect_log.has(line):
		_inspect_log.append(line)
	_defect.queue_redraw()
	_refresh()


func _on_string(k: String) -> void:
	if S.phase != "string":
		return
	var r := S.choose_stringer(k)
	if r.ok:
		_feedback_text("[color=#5fd08a]✓ %s[/color]" % r.msg)
	else:
		_feedback_text("[color=#ff6b6b]✗ -%d　%s[/color]" % [Game.PAY.bad, r.msg])
		_shake()
	_refresh()


func _shake() -> void:
	var tw := create_tween()
	for i in 4:
		tw.tween_property(_icon, "position:x", 3.0 if i % 2 == 0 else -3.0, 0.03)
	tw.tween_property(_icon, "position:x", 0.0, 0.03)


func _unhandled_input(e: InputEvent) -> void:
	if _result != null:
		if e.is_action_pressed("interact"):
			_back()
		return
	for i in TraySession.DESTS.size():
		if e.is_action_pressed("sort_%d" % (i + 1)):
			_on_sort(TraySession.DESTS[i])
			return
	if e.is_action_pressed("inspect_mag"):
		_on_inspect("mag")
	elif e.is_action_pressed("inspect_wipe"):
		_on_inspect("wipe")
	elif e.is_action_pressed("str_l"):
		_on_string("L")
	elif e.is_action_pressed("str_s"):
		_on_string("S")


# ------------------------------------------------------------ 結算
var _report: Dictionary

func _show_result() -> void:
	if _result != null:
		return
	_report = S.report()
	var r := _report
	_result = PanelContainer.new()
	_result.position = Vector2(40, 18)
	_result.size = Vector2(400, 234)
	_result.add_theme_stylebox_override("panel", Game.box(Color("1b2227"), Game.C_AMBER, 1, 8))
	add_child(_result)
	var v := VBoxContainer.new()
	_result.add_child(v)
	var rt := RichTextLabel.new()
	rt.bbcode_enabled = true
	rt.custom_minimum_size = Vector2(380, 190)
	rt.scroll_active = true
	v.add_child(rt)
	var s := "[color=#f2c14e]%s %s｜清點完成[/color]\n" % [r.code, r.name]
	s += "器械＋器皿 %d 件　串架 L %d 支、S %d 支\n" % [r.count, r.str_l, r.str_s]
	if not r.caught.is_empty():
		s += "[color=#5fd08a]抓到送修：%s[/color]\n" % "、".join(r.caught)
	if not r.normal.is_empty():
		s += "[color=#cfd6da]照常清洗的狀況：%s[/color]\n" % "、".join(r.normal)
	if r.mistakes.is_empty():
		s += "[color=#5fd08a]全部一次做對！[/color]\n"
	else:
		s += "[color=#ff6b6b]錯誤 %d 次：[/color]\n" % r.mistakes.size()
		for m in r.mistakes:
			s += "[color=#ff6b6b]・%s[/color]\n" % m
	s += "\n這一盤收入：[color=#f2c14e]NT$ %d[/color]" % r.earned
	rt.text = s
	var b := Button.new()
	b.text = "回到去污區（Z）"
	b.pressed.connect(_back)
	v.add_child(b)
	b.grab_focus()


func _back() -> void:
	Game.finish_tray(_report)
	Game.set_flag("after_tray", true)
	get_tree().change_scene_to_file("res://scenes/world.tscn")


# ------------------------------------------------------------ 器械上的異常畫法（暫用；之後換成正式圖）
class DefectView extends Control:
	var piece: Dictionary = {}

	func _draw() -> void:
		if piece.is_empty():
			return
		var c: String = piece.get("cond", "")
		var s := size.x / 32.0
		var dots := func(col: Color, pts: Array) -> void:
			for pt in pts:
				draw_rect(Rect2(Vector2(pt[0], pt[1]) * s, Vector2(s, s)), col)
		match c:
			"rust": dots.call(Color("c0662b"), [[20, 10], [22, 9], [24, 7], [19, 12], [25, 8]])
			"crevice_rust", "blood": dots.call(Color("7a3a24") if c == "crevice_rust" else Color("6e1f1f"), [[18, 14], [19, 14], [19, 15]])
			"scale": dots.call(Color(1, 1, 1, 0.8), [[12, 16], [16, 13], [21, 10], [14, 18]])
			"discolor": draw_rect(Rect2(Vector2.ZERO, size), Color(0.4, 0.5, 1.0, 0.18))
		if piece.get("band", false):
			draw_arc(Vector2(16, 18) * s, 4 * s, 0, TAU, 16, Color("f2c14e"), s)
		# 放大鏡檢查過：把看到的問題框起來
		if piece.get("mag", false) and c in ["bent", "broken", "crack"]:
			draw_rect(Rect2(Vector2(20, 2) * s, Vector2(10, 10) * s), Color("ff6b6b"), false, s)
