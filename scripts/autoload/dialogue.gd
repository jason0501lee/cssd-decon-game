extends CanvasLayer
## 視覺小說式對話框（全域）。用法：
##   await Dialogue.play("res://data/dialogue/ch1.dlg", "intro")
##   await Dialogue.say("senior", "台詞", "happy")
##   var i: int = await Dialogue.ask("問題", ["選項A", "選項B"])
## 劇情裡的 [emit xxx] 會發出 event(xxx) 訊號，讓場景接手（例如開始小遊戲）。

signal event(name: String)
signal _advance
signal _chosen(index: int)

const CPS := 45.0   # 打字速度（字／秒）

var active := false
var _cache := {}
var _typing := false
var _tween: Tween
var _choosing := false

var _box: PanelContainer
var _stand: TextureRect     # 對話立繪（88×240，約 7.5 頭身）
var _name: Label
var _text: RichTextLabel
var _arrow: Label
var _choices: VBoxContainer
var _choice_panel: PanelContainer
var _prompt: Label


func _ready() -> void:
	layer = 20
	process_mode = Node.PROCESS_MODE_ALWAYS
	_build()
	_box.hide()
	_choice_panel.hide()


func _build() -> void:
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.theme = Game.theme      # CanvasLayer 底下不會繼承視窗主題，要自己設
	add_child(root)

	_stand = TextureRect.new()
	_stand.size = Vector2(88, 240)
	_stand.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stand.hide()
	root.add_child(_stand)

	_box = PanelContainer.new()
	_box.position = Vector2(6, 196)
	_box.size = Vector2(468, 68)
	_box.add_theme_stylebox_override("panel", Game.box(Color(0.07, 0.09, 0.11, 0.95), Game.C_FRAME, 1, 5))
	_box.gui_input.connect(_on_box_input)
	root.add_child(_box)
	var hb := HBoxContainer.new()
	hb.add_theme_constant_override("separation", 6)
	_box.add_child(hb)
	var vb := VBoxContainer.new()
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	vb.add_theme_constant_override("separation", 1)
	hb.add_child(vb)
	_name = Label.new()
	_name.add_theme_color_override("font_color", Game.C_AMBER)
	vb.add_child(_name)
	_text = RichTextLabel.new()
	_text.bbcode_enabled = true
	_text.fit_content = false
	_text.scroll_active = false
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_text.custom_minimum_size = Vector2(380, 40)
	vb.add_child(_text)
	_arrow = Label.new()
	_arrow.text = "▼"
	_arrow.add_theme_color_override("font_color", Game.C_AMBER)
	_arrow.position = Vector2(456, 248)
	root.add_child(_arrow)
	_arrow.hide()

	_choice_panel = PanelContainer.new()
	_choice_panel.add_theme_stylebox_override("panel", Game.box(Color(0.07, 0.09, 0.11, 0.97), Game.C_AMBER, 1, 6))
	root.add_child(_choice_panel)
	var cv := VBoxContainer.new()
	cv.add_theme_constant_override("separation", 3)
	_choice_panel.add_child(cv)
	_prompt = Label.new()
	_prompt.add_theme_color_override("font_color", Game.C_AMBER)
	_prompt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_prompt.custom_minimum_size = Vector2(300, 0)
	cv.add_child(_prompt)
	_choices = VBoxContainer.new()
	_choices.add_theme_constant_override("separation", 3)
	cv.add_child(_choices)


# ------------------------------------------------------------ 對外 API
func play(path: String, label: String = "start") -> void:
	if not _cache.has(path):
		_cache[path] = DlgParser.parse_file(path)
	var labels: Dictionary = _cache[path]
	active = true
	var cur := label
	while cur != "END" and labels.has(cur):
		var next := "END"
		for n in labels[cur]:
			var r: String = await _run(n)
			if r != "":
				next = r
				break
		cur = next
	if not labels.has(label):
		push_error("劇情檔 %s 沒有段落 %s" % [path, label])
	_box.hide()
	_arrow.hide()
	_stand.hide()
	active = false


func say(who: String, text: String, emo: String = "normal") -> void:
	var was_active := active
	active = true
	var c: Dictionary = DB.characters.get(who, {})
	_name.text = c.get("name", "")
	_name.visible = _name.text != ""
	var pic: String = c.get("stand", "")
	if pic != "":
		var at := AtlasTexture.new()
		at.atlas = load(pic)
		at.region = Rect2(maxi(0, ["normal", "happy", "serious"].find(emo)) * 88, 0, 88, 240)
		_stand.texture = at
		# 自己站右邊，其他人站左邊；立繪下半身被對話框蓋住（視覺小說的擺法）
		_stand.position = Vector2(388 if who == "me" else 4, 22)
		_stand.show()
	else:
		_stand.hide()
	_text.text = _fmt(text)
	_text.visible_ratio = 0.0
	_box.show()
	_arrow.hide()
	_typing = true
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(_text, "visible_ratio", 1.0, max(0.05, _text.get_total_character_count() / CPS))
	_tween.finished.connect(_on_typed)
	await _advance
	if not was_active:
		_box.hide()
		_arrow.hide()
		_stand.hide()
		active = false


func ask(prompt: String, options: Array) -> int:
	var was_active := active
	active = true
	for c in _choices.get_children():
		c.queue_free()
	_prompt.text = _fmt(prompt)
	_prompt.visible = prompt != ""
	var btns := []
	for i in options.size():
		var b := Button.new()
		b.text = "%d. %s" % [i + 1, _fmt(options[i])]
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.pressed.connect(func(): _chosen.emit(i))
		_choices.add_child(b)
		btns.append(b)
	_choice_panel.reset_size()
	await get_tree().process_frame
	_choice_panel.position = Vector2((480 - _choice_panel.size.x) / 2, 190 - _choice_panel.size.y)
	_choice_panel.show()
	_choosing = true
	btns[0].grab_focus()
	var idx: int = await _chosen
	_choosing = false
	_choice_panel.hide()
	if not was_active:
		active = false
	return idx


# ------------------------------------------------------------ 執行節點
func _run(n: Dictionary) -> String:
	match n.t:
		"say":
			await say(n.who, n.text, n.emo)
		"goto":
			return n.label
		"if":
			if Game.flag(n.cond):
				return await _run(n.node)
		"cmd":
			_cmd(n.name, n.arg)
		"choice":
			var opts := []
			var gotos := []
			for o in n.options:
				if o.cond == "" or Game.flag(o.cond):
					opts.append(o.text)
					gotos.append(o.goto)
			if opts.is_empty():
				return ""
			var i: int = await ask(n.prompt, opts)
			return gotos[i]
	return ""


func _cmd(name: String, arg: String) -> void:
	match name:
		"money": Game.add_money(int(arg))
		"flag":
			var p := arg.split(" ")
			Game.set_flag(p[0], p.size() < 2 or p[1] != "false")
		"objective": Game.set_objective(_fmt(arg))
		"emit": event.emit(arg)
		_: push_warning("未知的劇情指令：[%s %s]" % [name, arg])


func _fmt(s: String) -> String:
	var t: Dictionary = Game.current_tray
	return s.format({
		"money": Game.money, "day": Game.day,
		"tray": "%s %s" % [t.get("code", ""), t.get("name", "")], "unit": t.get("unit", ""),
		"earned": Game.last_result.get("earned", 0),
	})


# ------------------------------------------------------------ 輸入
func _on_box_input(e: InputEvent) -> void:
	if e is InputEventMouseButton and e.pressed:
		_on_advance()


func _on_typed() -> void:
	_typing = false
	_arrow.show()


func _on_advance() -> void:
	if _choosing:
		return
	if _typing:
		if _tween:
			_tween.kill()
		_text.visible_ratio = 1.0
		_typing = false
		_arrow.show()
	elif _box.visible:
		_advance.emit()


func _input(e: InputEvent) -> void:
	if not active:
		return
	if _choosing:
		for i in range(_choices.get_child_count()):
			if e.is_action_pressed("sort_%d" % (i + 1)):
				get_viewport().set_input_as_handled()
				_chosen.emit(i)
				return
		return
	if e.is_action_pressed("interact") or e.is_action_pressed("cancel"):
		get_viewport().set_input_as_handled()
		_on_advance()
