extends Node2D
## 去污區地圖（RPG Maker 式格子移動）。
## 地圖畫在 data/maps/csd.txt（由 tools/build_map.py 產生），一個字元一格；圖例見 LEGEND。
## 互動：面向物件按 Z / 空白鍵 / Enter。

const TILE := 16
const OFFSET := Vector2.ZERO
const MAP := "res://data/maps/csd.txt"
const DLG := "res://data/dialogue/ch1.dlg"
const STEP_TIME := 0.14
const WALL_TOP := 37
const WALL_FACE := 1        # props.png 的牆面
const FLOORS := [".", ",", "w", "o", "u"]

## 字元 → [tiles.png 第幾格, 能不能走, 互動段落]（地圖由 tools/build_map.py 產生）
const LEGEND := {
	"#": [1, false, ""], ".": [16, true, ""], ",": [17, true, ""], "w": [18, true, ""], "o": [19, false, ""], "u": [20, false, ""],
	"W": [21, false, "window"], "E": [22, false, "elevator"], "T": [23, false, "table"], "S": [24, false, "sink"],
	"M": [25, false, "washer"], "K": [26, false, "staff_locker"], "h": [27, false, "handwash"], "X": [28, false, "hamper"],
	"V": [29, false, "tv"], "B": [30, false, "desk"], "F": [31, false, "fridge"], "Y": [32, false, "machine"],
	"D": [33, true, "door"], "d": [7, true, ""], "J": [34, false, "mop_sink"], "G": [35, false, "cart_door"],
	"A": [36, false, ""], "L": [6, false, "locker"], "H": [13, false, "shelf"], "C": [12, false, "cart"],
	"r": [9, false, "bin_red"], "b": [10, false, "bin_blue"], "g": [11, false, "bin_linen"],
	"Q": [7, false, "clean_door"], "x": [33, false, "red_door_closed"], "Z": [7, false, "machine_door"], "P": [14, false, ""], "!": [15, false, "sign"],
	# 辦公區（依實景照片）：走廊看板、醫療器械供應室、會議室、洗手間、洗車機、出入口
	"1": [46, false, "poster_flow"], "2": [47, false, "poster_quality"], "3": [48, false, "poster_ppe"], "4": [49, false, "poster_safety"],
	"n": [52, false, "sign_supply"], "N": [54, false, "entrance"], "f": [50, false, "wc"], "v": [51, false, "wc"],
	"I": [38, false, "eq_ivpole"], "R": [39, false, "eq_device"], "k": [40, false, "eq_walker"], "l": [41, false, "eq_lamp"],
	"c": [42, false, "board_supply"], "e": [43, false, "supply_bench"], "q": [44, false, "water"], "s": [45, false, "steel_cabinet"],
	"a": [56, false, "rack_cart"], "y": [53, false, "bookcase"], "j": [57, false, "board_meeting"], "U": [55, false, "meeting_table"],
	"O": [25, false, "cart_washer"],
}
## 掛在牆上的物件：地板層畫牆頂，不畫地板
const ON_WALL := ["1", "2", "3", "4", "n", "N", "f", "v", "c", "j"]
const DIRS := {"down": Vector2i(0, 1), "left": Vector2i(-1, 0), "right": Vector2i(1, 0), "up": Vector2i(0, -1)}
const DIR_ROW := {"down": 0, "left": 1, "right": 2, "up": 3}

const START := Vector2i(34, 23)        # 男更衣室
const SENIOR_CELL := Vector2i(13, 10)  # 工作檯旁
const NURSE_CELL := Vector2i(14, 1)    # 接收窗口外

var grid: Array[String] = []
var tiles: Texture2D
var player: Sprite2D
var player_cell := START
var facing := "down"
var moving := false
var busy := false
var npcs := {}          # cell -> {id, sprite}
var props_tex: Texture2D
var things: Node2D      # 物件＋人物（依 y 排前後）

var _hud_obj: Label
var _hud_money: Label
var _fade: ColorRect


func _ready() -> void:
	tiles = load("res://assets/sprites/tiles.png")
	var f := FileAccess.open(MAP, FileAccess.READ)
	for line in f.get_as_text().split("\n"):
		if line.strip_edges() != "":
			grid.append(line)
	queue_redraw()
	_build_props()
	_spawn_npc("senior", SENIOR_CELL, "down")
	player = _make_sprite("res://assets/sprites/player_ppe.png" if Game.flag("ppe") else "res://assets/sprites/player.png")
	things.add_child(player)
	if Game.player_pos != Vector2i(-1, -1):
		player_cell = Game.player_pos
		facing = "up"
	player.position = _cell_pos(player_cell)
	_set_frame(0)
	var cam := Camera2D.new()          # 鏡頭跟著玩家，不超出地圖
	cam.limit_left = 0
	cam.limit_top = 0
	cam.limit_right = grid[0].length() * TILE
	cam.limit_bottom = grid.size() * TILE
	cam.position_smoothing_enabled = true
	cam.position_smoothing_speed = 10.0
	player.add_child(cam)
	_build_hud()
	_refresh_nurse()
	Dialogue.event.connect(_on_dialogue_event)
	await get_tree().process_frame
	_on_enter()


func _exit_tree() -> void:
	if Dialogue.event.is_connected(_on_dialogue_event):
		Dialogue.event.disconnect(_on_dialogue_event)


## 進場時該演哪段劇情
func _on_enter() -> void:
	busy = true
	if not Game.flag("intro_done"):
		Game.set_flag("intro_done")
		await Dialogue.play(DLG, "intro")
	elif Game.flag("after_tray"):
		Game.set_flag("after_tray", false)
		var r := Game.last_result
		var lb := "after_perfect"
		if not r.get("missed", []).is_empty():
			lb = "after_missed"
		elif not r.get("mistakes", []).is_empty():
			lb = "after_mistakes"
		await Dialogue.play(DLG, lb)
	busy = false


# ------------------------------------------------------------ 畫地圖
## 地板層：牆一律畫牆頂；物件底下補上周圍房間的地板
func _draw() -> void:
	for y in grid.size():
		for x in grid[y].length():
			var ch := grid[y][x]
			var idx: int
			if ch == "#" or ch in ON_WALL:
				idx = WALL_TOP
			elif ch in FLOORS:
				idx = LEGEND[ch][0]
			else:
				idx = LEGEND[_floor_near(Vector2i(x, y))][0]
			draw_texture_rect_region(tiles, Rect2(OFFSET + Vector2(x, y) * TILE, Vector2(TILE, TILE)), Rect2(idx * TILE, 0, TILE, TILE))


## 物件底下該鋪哪種地板：看上下左右最多的那種
func _floor_near(c: Vector2i) -> String:
	var count := {}
	for d in [Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(1, 1), Vector2i(-1, 1)]:
		var t := _tile(c + d)
		if t in FLOORS:
			count[t] = count.get(t, 0) + 1
	var best := "."
	for k in count:
		if count[k] > count.get(best, 0):
			best = k
	return best


## 物件層：牆面、門、櫃子、機器…都是 16×48，底部對齊格子，跟人物一起依 y 排前後
func _build_props() -> void:
	props_tex = load("res://assets/sprites/props.png")
	things = Node2D.new()
	things.y_sort_enabled = true
	add_child(things)
	for y in grid.size():
		for x in grid[y].length():
			var ch := grid[y][x]
			if ch in FLOORS:
				continue
			var idx: int = LEGEND.get(ch, LEGEND["#"])[0]
			if ch == "#":
				var below := _tile(Vector2i(x, y + 1))
				if below == "#" or below == "":
					continue          # 只有面對房間的牆才畫牆面
				idx = WALL_FACE
			var sp := Sprite2D.new()
			sp.texture = props_tex
			sp.region_enabled = true
			sp.region_rect = Rect2(idx * TILE, 0, TILE, TILE * 3)
			sp.offset = Vector2(0, -TILE * 1.5)   # 16×48，底部對齊格子
			sp.position = _cell_pos(Vector2i(x, y))
			things.add_child(sp)


## 格子的「腳底」位置（底部中央）：人物和物件都用這個點排前後
func _cell_pos(c: Vector2i) -> Vector2:
	return OFFSET + Vector2(c) * TILE + Vector2(TILE / 2.0, TILE)


func _tile(c: Vector2i) -> String:
	if c.y < 0 or c.y >= grid.size() or c.x < 0 or c.x >= grid[c.y].length():
		return "#"
	return grid[c.y][c.x]


func _make_sprite(path: String) -> Sprite2D:
	var s := Sprite2D.new()
	s.texture = load(path)
	s.hframes = 3
	s.vframes = 4
	s.offset = Vector2(0, -TILE)   # 16×32 人物，腳踩在格子底部
	return s


func _spawn_npc(id: String, cell: Vector2i, dir: String) -> void:
	var s := _make_sprite(DB.characters[id].sprite)
	s.position = _cell_pos(cell)
	s.frame = DIR_ROW[dir] * 3
	things.add_child(s)
	npcs[cell] = {"id": id, "sprite": s}


func _refresh_nurse() -> void:
	var want := Game.flag("met_senior") and not Game.flag("tray_received") and not Game.flag("tray_done")
	if want and not npcs.has(NURSE_CELL):
		_spawn_npc("nurse", NURSE_CELL, "down")
	elif not want and npcs.has(NURSE_CELL):
		npcs[NURSE_CELL].sprite.queue_free()
		npcs.erase(NURSE_CELL)


# ------------------------------------------------------------ HUD
func _build_hud() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 5
	add_child(layer)
	var ui := Control.new()
	ui.theme = Game.theme
	ui.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(ui)
	var bar := PanelContainer.new()
	bar.position = Vector2(4, 2)
	bar.add_theme_stylebox_override("panel", Game.box(Color(0.07, 0.09, 0.11, 0.85), Color.BLACK, 1, 3))
	ui.add_child(bar)
	_hud_obj = Label.new()
	_hud_obj.add_theme_color_override("font_color", Game.C_AMBER)
	bar.add_child(_hud_obj)
	var mb := PanelContainer.new()
	mb.add_theme_stylebox_override("panel", Game.box(Color(0.07, 0.09, 0.11, 0.85), Color.BLACK, 1, 3))
	ui.add_child(mb)
	_hud_money = Label.new()
	mb.add_child(_hud_money)
	_fade = ColorRect.new()
	_fade.color = Color(0, 0, 0, 0)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_fade.set_anchors_preset(Control.PRESET_FULL_RECT)
	ui.add_child(_fade)
	Game.objective_changed.connect(func(_t): _update_hud())
	Game.money_changed.connect(func(_v): _update_hud())
	_update_hud()


func _update_hud() -> void:
	_hud_obj.text = "目標：" + (Game.objective if Game.objective != "" else "—")
	_hud_money.text = "第 %d 天　NT$ %d" % [Game.day, Game.money]
	await get_tree().process_frame
	var mb := _hud_money.get_parent() as Control
	mb.reset_size()
	mb.position = Vector2(476 - mb.size.x, 2)


# ------------------------------------------------------------ 移動
func _process(_dt: float) -> void:
	if moving or busy or Dialogue.active:
		return
	for d in DIRS:
		if Input.is_action_pressed("move_" + d):
			_try_move(d)
			return


func _try_move(d: String) -> void:
	facing = d
	var to: Vector2i = player_cell + DIRS[d]
	var info: Array = LEGEND.get(_tile(to), LEGEND["#"])
	var blocked: bool = not info[1] or npcs.has(to)
	if _tile(to) == "D" and not Game.flag("ppe"):
		blocked = true
		_set_frame(0)
		_talk("door_locked")
		return
	if blocked:
		_set_frame(0)
		return
	moving = true
	player_cell = to
	_set_frame(1 if (to.x + to.y) % 2 == 0 else 2)
	var tw := create_tween()
	tw.tween_property(player, "position", _cell_pos(to), STEP_TIME)
	tw.finished.connect(func():
		moving = false
		_set_frame(0))


func _set_frame(step: int) -> void:
	player.frame = DIR_ROW[facing] * 3 + step


func _unhandled_input(e: InputEvent) -> void:
	if busy or moving or Dialogue.active:
		return
	if e.is_action_pressed("interact"):
		get_viewport().set_input_as_handled()
		_interact()


# ------------------------------------------------------------ 互動
func _interact() -> void:
	var c: Vector2i = player_cell + DIRS[facing]
	if npcs.has(c) and npcs[c].id == "senior":
		_face_npc(c)
		await _senior()
		return
	var info: Array = LEGEND.get(_tile(c), LEGEND["#"])
	match info[2]:
		"":
			return
		"window":
			if npcs.has(NURSE_CELL):
				Game.current_tray = Game.roll_tray()
				await _talk("window_deliver")
				_refresh_nurse()
			else:
				_talk("window_empty")
		"table":
			if Game.flag("tray_received"):
				_talk("table_start")
			else:
				_talk("table_need_tray")
		"locker":
			await _talk("locker")
			if Game.flag("ppe"):
				player.texture = load("res://assets/sprites/player_ppe.png")
		"hamper":
			_talk("day_end_confirm" if Game.flag("tray_done") else "hamper")
		_:
			_talk(info[2])


func _talk(label: String) -> void:
	busy = true
	await Dialogue.play(DLG, label)
	busy = false
	_refresh_nurse()


func _face_npc(c: Vector2i) -> void:
	var back := {"down": "up", "up": "down", "left": "right", "right": "left"}
	npcs[c].sprite.frame = DIR_ROW[back[facing]] * 3


## 學姊：先講劇情，第一次見面後每天可以抽考一題
func _senior() -> void:
	busy = true
	await Dialogue.play(DLG, "senior")
	var key := "quiz_day_%d" % Game.day
	if Game.flag("met_senior") and not Game.flag(key) and not DB.quiz.is_empty():
		var go: int = await Dialogue.ask("學姊：要不要來一題小考？答對有獎金喔。", ["好啊", "下次再說"])
		if go == 0:
			Game.set_flag(key)
			var q: Dictionary = DB.quiz[Game.rng.randi_range(0, DB.quiz.size() - 1)]
			var a: int = await Dialogue.ask(q.q, q.options)
			if a == int(q.answer):
				Game.add_money(5)
				await Dialogue.say("senior", "答對了！+5 元。" + q.why, "happy")
			else:
				await Dialogue.say("senior", "差一點。" + q.why, "serious")
	busy = false
	_refresh_nurse()


func _on_dialogue_event(name: String) -> void:
	match name:
		"start_worktable":
			Game.player_pos = player_cell
			busy = true
			await _fade_to(1.0)
			get_tree().change_scene_to_file("res://scenes/worktable.tscn")
		"end_day":
			await _fade_to(1.0)
			Game.end_day()
			Game.set_flag("ppe", false)
			Game.player_pos = Vector2i(-1, -1)
			player_cell = START
			facing = "down"
			player.position = _cell_pos(player_cell)
			player.texture = load("res://assets/sprites/player.png")
			_set_frame(0)
			_refresh_nurse()
			await _fade_to(0.0)
			await Dialogue.play(DLG, "new_day")


func _fade_to(a: float) -> void:
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", a, 0.35)
	await tw.finished
