extends Control
## 標題畫面

func _ready() -> void:
	var bg := ColorRect.new()
	bg.color = Color("161c20")
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var tiles: Texture2D = load("res://assets/sprites/tiles.png")
	for x in 30:               # 底下鋪一排地磚當裝飾
		for y in [14, 15, 16]:
			var t := TextureRect.new()
			var at := AtlasTexture.new()
			at.atlas = tiles
			at.region = Rect2((3 if y == 14 and x % 6 < 4 else 0) * 16, 0, 16, 16)
			t.texture = at
			t.position = Vector2(x * 16, y * 16 + 14)
			add_child(t)
	var v := VBoxContainer.new()
	v.position = Vector2(150, 50)
	v.custom_minimum_size = Vector2(180, 0)
	v.add_theme_constant_override("separation", 6)
	add_child(v)
	var t1 := Label.new()
	t1.text = "去污區物語"
	t1.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t1.add_theme_font_size_override("font_size", 24)
	t1.add_theme_color_override("font_color", Game.C_AMBER)
	v.add_child(t1)
	var t2 := Label.new()
	t2.text = "供應中心・第一章（暫名）"
	t2.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t2.add_theme_color_override("font_color", Game.C_MUTED)
	v.add_child(t2)
	v.add_child(Control.new())
	var b1 := _btn(v, "開始新遊戲", _new)
	if Game.has_save():
		_btn(v, "繼續（第 %d 天）" % _saved_day(), _continue)
	if not OS.has_feature("web"):          # 網頁版沒有「離開」
		_btn(v, "離開", func(): get_tree().quit())
	b1.grab_focus()
	var hint := Label.new()
	hint.text = "方向鍵移動　Z／空白鍵 互動　1–6 分類"
	hint.position = Vector2(118, 200)
	hint.add_theme_color_override("font_color", Game.C_MUTED)
	add_child(hint)


func _btn(parent: Node, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.pressed.connect(cb)
	parent.add_child(b)
	return b


func _saved_day() -> int:
	var f := FileAccess.open(Game.SAVE_PATH, FileAccess.READ)
	var d = JSON.parse_string(f.get_as_text()) if f else {}
	return int(d.get("day", 1)) if d is Dictionary else 1


func _new() -> void:
	Game.new_game()
	get_tree().change_scene_to_file("res://scenes/world.tscn")


func _continue() -> void:
	Game.load_game()
	Game.set_flag("ppe", false)
	get_tree().change_scene_to_file("res://scenes/world.tscn")
