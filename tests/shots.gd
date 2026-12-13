extends Node
## 自動截圖（需要有畫面的環境）：godot --path . res://tests/shots.tscn
## 截圖存到 user://shots/，用來快速確認畫面有沒有跑版。

var out := "user://shots/"
var cur: Node


func _open(path: String) -> void:
	if cur:
		cur.queue_free()
		await get_tree().process_frame
	cur = load(path).instantiate()
	get_tree().root.add_child(cur)


func _ready() -> void:
	DirAccess.make_dir_recursive_absolute(out)
	await _wait(10)
	# 1. 標題
	_open("res://scenes/title.tscn")
	await _wait(10)
	await _shot("1_title")
	# 2. 地圖＋開場對話
	Game.new_game()
	_open("res://scenes/world.tscn")
	await _wait(90)
	await _shot("2_world_intro")
	for i in 3:
		_press("interact")
		await _wait(8)
		_press("interact")
		await _wait(25)
	await _shot("2b_stand")
	# 3. 置物櫃選項
	while Dialogue.active:
		_press("interact")
		await _wait(20)
	var w = cur
	w.player_cell = Vector2i(36, 16)
	w.facing = "up"
	w.player.position = w._cell_pos(w.player_cell)
	w._interact()
	await _wait(60)
	_press("interact")
	await _wait(60)
	await _shot("3_locker_choice")
	_press("sort_1")
	await _wait(20)
	while Dialogue.active:
		_press("interact")
		await _wait(20)
	# 4. 進去污區跟學姊說話後，護理師出現
	Game.set_flag("met_senior")
	w.player_cell = Vector2i(14, 3)
	w.facing = "up"
	w.player.position = w._cell_pos(w.player_cell)
	w._set_frame(0)
	w._refresh_nurse()
	await _wait(30)
	await _shot("4_world_nurse")
	w.player_cell = Vector2i(10, 14)
	w.player.position = w._cell_pos(w.player_cell)
	await _wait(30)
	await _shot("4b_world_decon")
	w.player_cell = Vector2i(34, 17)
	w.player.position = w._cell_pos(w.player_cell)
	await _wait(30)
	await _shot("4c_world_staff")
	for spot in [[Vector2i(44, 12), "4d_corridor"], [Vector2i(36, 6), "4e_supply_room"], [Vector2i(25, 7), "4e2_supply_back"], [Vector2i(48, 9), "4f_meeting"], [Vector2i(42, 20), "4g_office_wc"], [Vector2i(27, 12), "4h_decon_aisle"], [Vector2i(21, 17), "4j_machine_room"]]:
		w.player_cell = spot[0]
		w.player.position = w._cell_pos(w.player_cell)
		await _wait(30)
		await _shot(spot[1])
	# 看板互動
	w.player_cell = Vector2i(39, 12)
	w.facing = "up"
	w.player.position = w._cell_pos(w.player_cell)
	w._set_frame(0)
	w._interact()
	await _wait(40)
	_press("interact")
	await _wait(40)
	await _shot("4i_poster")
	while Dialogue.active:
		_press("interact")
		await _wait(20)
	# 5. 小遊戲
	Game.current_tray = Game.roll_tray()
	Game.day = 3
	Game.current_tray = DB.tray("K120").duplicate(true)
	Game.current_tray.unit = "外科病房"
	_open("res://scenes/worktable.tscn")
	await _wait(20)
	var wt = cur
	# 找一件有狀況的器械來檢查
	while wt.S.phase == "sort" and wt.S.current().cond == "":
		wt._on_sort(wt.S.correct_dest(wt.S.current()))
	wt._on_sort("bin_red")
	wt._on_inspect("mag")
	wt._on_inspect("wipe")
	await _wait(10)
	await _shot("5_worktable_inspect")
	while wt.S.phase == "sort":
		wt._on_sort(wt.S.correct_dest(wt.S.current()))
	await _wait(5)
	await _shot("6_worktable_string")
	while wt.S.phase == "string":
		wt._on_string(wt.S.current().it.stringer)
	await _wait(10)
	await _shot("7_result")
	get_tree().quit()


func _press(action: String) -> void:
	var e := InputEventAction.new()
	e.action = action
	e.pressed = true
	Input.parse_input_event(e)
	var u := InputEventAction.new()
	u.action = action
	u.pressed = false
	Input.parse_input_event(u)


func _wait(frames: int) -> void:
	for i in frames:
		await get_tree().process_frame


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(out + name + ".png")
	print("shot ", name)
