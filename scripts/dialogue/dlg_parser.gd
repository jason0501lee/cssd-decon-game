class_name DlgParser
extends RefCounted
## 劇情腳本解析器。格式（.dlg 純文字，給人和 AI 都好寫）：
##
##   # 註解
##   ~ 標籤名稱                 段落開頭
##   senior|happy: 台詞        角色 id（見 data/characters.json）＋表情
##   旁白直接寫                 沒有「id:」開頭就是旁白
##   ? 問題                     接著寫選項
##   - 選項文字 => 標籤 [if 旗標]
##   => 標籤                    跳到別段；=> END 結束
##   [money 10]  [flag ppe]  [flag ppe false]  [objective 文字]  [emit 事件]
##   [if 旗標] 任何一行          條件成立才執行（!旗標 = 反向）
##   台詞裡可以用 {money} {day} {tray} {unit} {earned}

const SPEAKER_RE := "^([a-z_]+)(\\|([a-z]+))?:\\s*(.*)$"
const COND_RE := "^\\[if (!?[A-Za-z0-9_]+)\\]\\s*(.*)$"
const OPT_RE := "^-\\s*(.+?)\\s*=>\\s*([A-Za-z0-9_]+)\\s*(\\[if (!?[A-Za-z0-9_]+)\\])?\\s*$"


static func parse_file(path: String) -> Dictionary:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("找不到劇情檔：%s" % path)
		return {}
	return parse(f.get_as_text())


static func parse(src: String) -> Dictionary:
	var labels := {}
	var cur := "start"
	labels[cur] = []
	var sp := RegEx.create_from_string(SPEAKER_RE)
	var cr := RegEx.create_from_string(COND_RE)
	var orx := RegEx.create_from_string(OPT_RE)
	var pending_choice: Dictionary = {}
	for raw in src.split("\n"):
		var line := raw.strip_edges()
		if line.is_empty() or line.begins_with("#"):
			continue
		# 選項
		if line.begins_with("- "):
			var m := orx.search(line)
			if m == null:
				push_error("選項格式錯誤：%s" % line)
				continue
			if pending_choice.is_empty():
				pending_choice = {"t": "choice", "prompt": "", "options": []}
				labels[cur].append(pending_choice)
			pending_choice.options.append({"text": m.get_string(1), "goto": m.get_string(2), "cond": m.get_string(4)})
			continue
		pending_choice = {}
		if line.begins_with("~ "):
			cur = line.substr(2).strip_edges()
			labels[cur] = []
			continue
		if line.begins_with("? "):
			pending_choice = {"t": "choice", "prompt": line.substr(2).strip_edges(), "options": []}
			labels[cur].append(pending_choice)
			continue
		labels[cur].append(_parse_line(line, sp, cr))
	if labels["start"].is_empty() and labels.size() > 1:
		labels.erase("start")
	return labels


static func _parse_line(line: String, sp: RegEx, cr: RegEx) -> Dictionary:
	var c := cr.search(line)
	if c != null:
		return {"t": "if", "cond": c.get_string(1), "node": _parse_line(c.get_string(2), sp, cr)}
	if line.begins_with("=> "):
		return {"t": "goto", "label": line.substr(3).strip_edges()}
	if line.begins_with("[") and line.ends_with("]"):
		var parts := line.substr(1, line.length() - 2).split(" ", false, 1)
		return {"t": "cmd", "name": parts[0], "arg": parts[1] if parts.size() > 1 else ""}
	var m := sp.search(line)
	if m != null:
		return {"t": "say", "who": m.get_string(1), "emo": m.get_string(3) if m.get_string(3) != "" else "normal", "text": m.get_string(4)}
	return {"t": "say", "who": "", "emo": "normal", "text": line}


## 檢查所有跳轉目標都存在，回傳錯誤訊息清單（測試用）
static func validate(labels: Dictionary) -> Array:
	var errs := []
	for lb in labels:
		for n in labels[lb]:
			var node: Dictionary = n
			if node.t == "if":
				node = node.node
			if node.t == "goto" and node.label != "END" and not labels.has(node.label):
				errs.append("%s：跳到不存在的段落 %s" % [lb, node.label])
			if node.t == "choice":
				for o in node.options:
					if o.goto != "END" and not labels.has(o.goto):
						errs.append("%s：選項「%s」跳到不存在的段落 %s" % [lb, o.text, o.goto])
	return errs
