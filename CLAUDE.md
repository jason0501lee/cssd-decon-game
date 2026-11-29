# 給 AI 的開發規則（vibe coding 用）

這是 Godot 4.7（GDScript）2D 遊戲。使用者是供應中心的同仁，不是專業工程師：說明用繁體中文、白話，一次只做一個任務。

## 必守
1. **規則與畫面分開**：遊戲規則寫在純邏輯類別（例如 `scripts/minigames/tray_session.gd`），畫面腳本只負責顯示和輸入。新的小遊戲也照這個模式。
2. **內容放 data/**：品項、盤包、題目、劇情、地圖都是資料檔。能改資料就不要改程式。
3. **劇情用 .dlg**：格式寫在 `scripts/dialogue/dlg_parser.gd` 開頭。新段落要能被 `DlgParser.validate` 通過。
4. **改完一定跑測試**：`godot --headless --path . res://tests/test_runner.tscn`，要印出 `ALL PASS`。新規則要加測試。
5. **畫面解析度 480×270**、字型 12px（俐方體11號）、像素圖用最近點取樣。CanvasLayer 底下的 Control 要手動設 `theme = Game.theme`。
6. **UI 用程式建立**（不手寫複雜的 .tscn），場景檔只放根節點＋腳本。
7. **醫療／供應中心的規則以使用者說的為準**，不確定就問，不要自己發明。
8. 素材替換時保持檔名、尺寸、排列（見 `assets/sprites/atlas_index.txt`）。
9. **比例（使用者指定）**：地圖人物與物件 2.5～3 頭身（人物 16×32、物件 16×32 底部對齊格子，依 y 排前後）；對話立繪 6～7.5 頭身（72×208）。

## 常用指令
```bash
godot --headless --path . --import                         # 第一次或新增素材後
godot --headless --path . res://tests/test_runner.tscn     # 測試
xvfb-run -a godot --path . --rendering-driver opengl3 res://tests/shots.tscn   # 自動截圖
python3 tools/build_data.py                                 # 由 Python 正本重建 data/*.json
python3 tools/gen_sprites.py                                # 重建暫用圖
```
