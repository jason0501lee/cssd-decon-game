extends Node
## 全域遊戲狀態：金錢、天數、旗標、目前盤包、存檔。也負責按鍵設定與 UI 主題。

signal money_changed(value: int)
signal objective_changed(text: String)

## 計分（跟舊版一樣的精神：做對加錢、做錯扣錢、漏檢最貴）
const PAY := {"ok": 5, "bad": 10, "miss_repair": 30, "false_repair": 10, "string_ok": 2}

const SAVE_PATH := "user://save.json"

var money: int = 0
var day: int = 1
var flags: Dictionary = {}
var current_tray: Dictionary = {}     # 這一班收到的盤包（含單位）
var last_result: Dictionary = {}      # 上一次分類小遊戲的結果
var history: Array = []               # 每一盤的結果紀錄
var objective: String = ""
var player_pos: Vector2i = Vector2i(-1, -1)   # 從小遊戲回地圖時放回原位
var rng := RandomNumberGenerator.new()

var font: FontFile
var theme: Theme


func _ready() -> void:
	rng.randomize()
	_setup_input()
	_setup_theme()


# ------------------------------------------------------------ 狀態
func add_money(v: int) -> void:
	money += v
	money_changed.emit(money)


func flag(key: String) -> bool:
	if key.begins_with("!"):
		return not flags.get(key.substr(1), false)
	return bool(flags.get(key, false))


func set_flag(key: String, value: Variant = true) -> void:
	flags[key] = value


func set_objective(text: String) -> void:
	objective = text
	objective_changed.emit(text)


func new_game() -> void:
	money = 0
	day = 1
	flags = {}
	current_tray = {}
	last_result = {}
	history = []
	player_pos = Vector2i(-1, -1)


## 下一班要送來的盤包：前兩天用簡單的，之後隨機
func roll_tray() -> Dictionary:
	var easy := ["K160", "K110", "K050", "K020", "K030"]
	var t: Dictionary
	if day <= 2:
		t = DB.tray(easy[(day - 1) % easy.size()]).duplicate(true)
	else:
		t = DB.trays[rng.randi_range(0, DB.trays.size() - 1)].duplicate(true)
	if t.get("unit") == null:
		t.unit = DB.units[rng.randi_range(0, DB.units.size() - 1)]
	return t


func finish_tray(result: Dictionary) -> void:
	last_result = result
	history.append({"day": day, "code": result.get("code", ""), "earned": result.get("earned", 0), "mistakes": result.get("mistakes", []).size()})
	add_money(result.get("earned", 0))
	current_tray = {}
	set_flag("tray_received", false)
	set_flag("tray_done", true)


func end_day() -> void:
	day += 1
	set_flag("tray_done", false)
	save_game()


# ------------------------------------------------------------ 存檔
func save_game() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	f.store_string(JSON.stringify({"money": money, "day": day, "flags": flags, "history": history}))


func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


func load_game() -> void:
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return
	var d: Dictionary = JSON.parse_string(f.get_as_text())
	new_game()
	money = int(d.get("money", 0))
	day = int(d.get("day", 1))
	flags = d.get("flags", {})
	history = d.get("history", [])


# ------------------------------------------------------------ 按鍵
func _setup_input() -> void:
	var keys := {
		"move_up": [KEY_UP, KEY_W], "move_down": [KEY_DOWN, KEY_S],
		"move_left": [KEY_LEFT, KEY_A], "move_right": [KEY_RIGHT, KEY_D],
		"interact": [KEY_Z, KEY_SPACE, KEY_ENTER], "cancel": [KEY_X, KEY_ESCAPE],
		"sort_1": [KEY_1], "sort_2": [KEY_2], "sort_3": [KEY_3], "sort_4": [KEY_4], "sort_5": [KEY_5], "sort_6": [KEY_6],
		"str_l": [KEY_L], "str_s": [KEY_S], "inspect_mag": [KEY_Q], "inspect_wipe": [KEY_E],
	}
	for action in keys:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for k in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)


# ------------------------------------------------------------ 像素風 UI 主題
const C_INK := Color("0e1215")
const C_PANEL := Color("1b2227")
const C_FRAME := Color("59646c")
const C_TEXT := Color("e3e8ea")
const C_MUTED := Color("9aa5ac")
const C_AMBER := Color("f2c14e")
const C_OK := Color("5fd08a")
const C_BAD := Color("ff6b6b")
const C_PAPER := Color("ece8dc")


func _setup_theme() -> void:
	font = load("res://assets/fonts/Cubic_11.ttf")
	font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
	font.hinting = TextServer.HINTING_NONE
	font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	theme = Theme.new()
	theme.default_font = font
	theme.default_font_size = 12
	theme.set_stylebox("panel", "PanelContainer", box(C_PANEL, C_FRAME))
	theme.set_stylebox("panel", "Panel", box(C_PANEL, C_FRAME))
	theme.set_stylebox("normal", "Button", box(Color("3a434a"), Color.BLACK, 1, 4, 1))
	theme.set_stylebox("hover", "Button", box(Color("4a555d"), C_AMBER, 1, 4, 1))
	theme.set_stylebox("focus", "Button", box(Color("4a555d"), C_AMBER, 1, 4, 1))
	theme.set_stylebox("pressed", "Button", box(C_AMBER.darkened(0.3), Color.BLACK, 1, 4, 1))
	theme.set_stylebox("disabled", "Button", box(Color("2a3036"), Color("2a3036"), 1, 4, 1))
	theme.set_color("font_color", "Button", C_TEXT)
	theme.set_color("font_hover_color", "Button", C_AMBER)
	theme.set_color("font_focus_color", "Button", C_AMBER)
	theme.set_color("font_disabled_color", "Button", Color("5c666d"))
	theme.set_color("font_color", "Label", C_TEXT)
	theme.set_color("default_color", "RichTextLabel", C_TEXT)
	theme.set_constant("line_separation", "Label", 2)
	theme.set_constant("line_separation", "RichTextLabel", 2)
	get_tree().root.theme = theme


static func box(bg: Color, border: Color, w: int = 1, pad: int = 4, vpad: int = -1) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = bg
	s.border_color = border
	s.set_border_width_all(w)
	s.set_content_margin_all(pad)
	if vpad >= 0:
		s.content_margin_top = vpad
		s.content_margin_bottom = vpad
	s.anti_aliasing = false
	return s
