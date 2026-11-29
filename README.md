# 去污區物語（暫名）

供應中心去污區的 2D 像素遊戲：**RPG Maker 式地圖走動＋視覺小說劇情＋《Probably Stolen》／《Papers, Please》式的檢查分類**。
引擎：**Godot 4.7**（GDScript）。由舊版 HTML 小遊戲「去污區收件窗口」重做。

## 線上試玩
- itch.io：https://jasonchien.itch.io/cssd-decon-story
- GitHub Pages：https://jason0501lee.github.io/cssd-decon-game/godot/
（舊版 HTML：https://jasonchien.itch.io/spddeconsim 、https://jason0501lee.github.io/cssd-decon-game/）

## 自動發布
推到 `godot` 分支 → GitHub Actions（`.github/workflows/web-deploy.yml`）跑測試 → 匯出網頁版 →
放到 GitHub Pages `/godot/`（寫進 main 分支的 godot/ 資料夾）→ 用 butler 上傳 itch.io（repo secret `BUTLER_API_KEY`）。
測試沒過就不會發布。

## 怎麼開
1. 安裝 [Godot 4.7](https://godotengine.org/download)（標準版即可，不用 .NET 版）。
2. Godot 專案管理員 → 匯入 → 選這個資料夾的 `project.godot`。
3. 按右上角 ▶（F5）執行。

## 操作
| 按鍵 | 地圖 | 對話 | 工作檯 |
|---|---|---|---|
| 方向鍵／WASD | 移動 | | |
| Z／空白鍵／Enter | 調查、對話 | 下一句 | 結算後返回 |
| 1–6 | | 選擇選項 | 分類到 1 器械籃～6 送修籃 |
| Q／E | | | 放大鏡／紗布擦拭 |
| L／S | | | 串 L／S 串架 |

## 目前內容（第一章垂直切片）
- 地圖依供應中心「作業動線」平面圖與實景影片排列：更衣室 → 著裝區 → 走廊紅門 → 去污區（接收窗口、污物電梯、清點工作檯、手工清洗室、清洗鍋）→ 卸裝區下班。
- 著裝區穿防護裝備（選擇題）→ 進去污區找學姊 → 收件窗口跟護理師收件 → 工作檯清點分類 → 學姊講評 → 下班換日。
- 工作檯：12 種盤包、72 種品項、8 種器械異常（鏽蝕、縫隙鏽蝕、彎曲、斷裂、裂痕、殘留血漬、水垢、變色），放大鏡和擦拭會給不同線索。
- 學姊每天可以抽考一題（題庫在 `data/quiz.json`）。
- 金錢、天數、存檔（`user://save.json`）。

## 資料夾
```
data/            遊戲資料（改這裡就能改內容，不用改程式）
  items.json       品項：名稱、類別、吋數、串架、型別
  trays.json       盤包內容
  conditions.json  器械異常：外觀、放大鏡、擦拭的描述，要不要送修
  quiz.json        學姊抽考題
  characters.json  角色名字與立繪
  dialogue/*.dlg   劇情腳本（格式見 scripts/dialogue/dlg_parser.gd 開頭）
  maps/csd.txt     地圖（由 tools/build_map.py 依實際平面圖產生；圖例見 world.gd 的 LEGEND）
scripts/
  autoload/        全域：DB（資料）、Game（狀態、存檔、主題）、Dialogue（對話框）
  world/           地圖、走動、互動
  minigames/       tray_session.gd＝分類規則；worktable.gd＝工作檯畫面
scenes/            title / world / worktable
assets/            字型（俐方體11號，OFL 授權）、暫用像素圖
tools/             build_data.py（資料）、build_map.py（地圖）、gen_sprites.py（暫用圖）
tests/             自動測試與自動截圖
docs/              遊戲設計文件、任務清單
```

## 測試
```bash
godot --headless --path . res://tests/test_runner.tscn   # 印出 ALL PASS 才算過
godot --path . res://tests/shots.tscn                     # 自動截圖到 user://shots/
```
每次改完程式或資料都先跑測試。

## 授權
- 字型：[俐方體11號 Cubic 11](https://github.com/ACh-K/Cubic-11)，SIL Open Font License（`assets/fonts/OFL.txt`）。
- 其他美術目前都是 `tools/gen_sprites.py` 產生的暫用圖，之後替換成正式美術。
