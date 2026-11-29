extends Node
## 遊戲資料庫：啟動時讀 data/*.json。其他腳本用 DB.item("nh_7")、DB.tray("K160") 取資料。

var items: Dictionary = {}        # id -> 品項
var trays: Array = []             # 盤包清單
var units: Array = []             # 送件單位
var conditions: Array = []        # 器械異常狀況
var quiz: Array = []              # 學姊抽考題庫
var characters: Dictionary = {}   # 角色名稱、立繪


func _ready() -> void:
	items = _load("res://data/items.json")
	trays = _load("res://data/trays.json")
	units = _load("res://data/units.json")
	conditions = _load("res://data/conditions.json")
	quiz = _load("res://data/quiz.json")
	characters = _load("res://data/characters.json")


func _load(path: String) -> Variant:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("讀不到資料檔：%s" % path)
		return {}
	var data: Variant = JSON.parse_string(f.get_as_text())
	if data == null:
		push_error("JSON 格式錯誤：%s" % path)
		return {}
	return data


func item(id: String) -> Dictionary:
	return items.get(id, {})


func tray(code: String) -> Dictionary:
	for t in trays:
		if t.code == code:
			return t
	return {}


func condition(id: String) -> Dictionary:
	for c in conditions:
		if c.id == id:
			return c
	return {}


## 品項應該放哪裡（不含送修判斷）：tray=器械類、ware=器皿類、linen、bin_blue、bin_red
static func base_dest(it: Dictionary) -> String:
	match it.get("category", ""):
		"器械": return "tray"
		"不鏽鋼容器": return "ware"
		"布類": return "linen"
		"敷料耗材": return "bin_blue"
	return "bin_red"


## 圖示索引（對應 assets/sprites/icons.png）
const ICONS := ["clamp", "nh", "sc", "fc", "other", "lumen", "bowl", "cup", "tray", "basin", "linen", "gauze", "band"]

static func icon_of(it: Dictionary) -> int:
	if it.get("lumen", false):
		return ICONS.find("lumen")
	var t = it.get("type")
	if t != null:
		return ICONS.find(t)
	var id: String = it.get("id", "")
	match it.get("category", ""):
		"布類": return ICONS.find("linen")
		"敷料耗材": return ICONS.find("gauze")
	if id.begins_with("bowl"): return ICONS.find("bowl")
	if id.begins_with("cup"): return ICONS.find("cup")
	if id.begins_with("basin"): return ICONS.find("basin")
	return ICONS.find("tray")
