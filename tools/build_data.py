"""從舊版 HTML 小遊戲搬過來的資料，輸出成 Godot 讀的 JSON。
改資料時改這支檔案再執行：python3 tools/build_data.py
（也可以直接改 data/*.json，但兩邊要擇一當正本。）
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data"

# id: (名稱, 類別, 去向, 有環柄, 吋數, 串架, 管腔, 型別, 多件式)
# 類別：器械 / 不鏽鋼容器 / 布類 / 敷料耗材
# 去向：keep=留下清洗、linen=布類回收桶、bin_blue=一般垃圾
I = {
 "tray_deep": ("不鏽鋼深型盤", "不鏽鋼容器", "keep", False, 9.9, None, False, None, None),
 "cup_s": ("不鏽鋼小藥杯", "不鏽鋼容器", "keep", False, 2.6, None, False, None, None),
 "bowl_12": ("12cm不鏽鋼碗", "不鏽鋼容器", "keep", False, 4.9, None, False, None, None),
 "bowl_15": ("15cm不鏽鋼碗", "不鏽鋼容器", "keep", False, 6.1, None, False, None, None),
 "bowl_22": ("22cm不鏽鋼碗", "不鏽鋼容器", "keep", False, 8.9, None, False, None, None),
 "cup_iodine_9": ("9cm不鏽鋼碘杯", "不鏽鋼容器", "keep", False, 3.8, None, False, None, None),
 "basin_kidney": ("不鏽鋼彎盆", "不鏽鋼容器", "keep", False, 9.9, None, False, None, None),
 "basin_kidney_s": ("不鏽鋼小彎盆", "不鏽鋼容器", "keep", False, 7.9, None, False, None, None),
 "tray_m": ("中號不鏽鋼盤", "不鏽鋼容器", "keep", False, 11.9, None, False, None, None),
 "tray_s": ("小號不鏽鋼盤", "不鏽鋼容器", "keep", False, 8.8, None, False, None, None),
 "sponge_forceps_9": ("9吋敷料鉗", "器械", "keep", True, 9.0, "L", False, "clamp", None),
 "fc_plain_55": ("5 1/2吋無齒鑷子", "器械", "keep", False, 5.5, None, False, "fc", None),
 "fc_toothed_55": ("5 1/2吋有齒鑷子", "器械", "keep", False, 5.5, None, False, "fc", None),
 "fc_toothed_5": ("5吋有齒鑷子", "器械", "keep", False, 5.0, None, False, "fc", None),
 "nh_7": ("7吋持針器", "器械", "keep", True, 7.0, "L", False, "nh", None),
 "nh_7_gold": ("7吋金把持針器", "器械", "keep", True, 7.0, "L", False, "nh", None),
 "nh_5_gold": ("5吋金把持針器", "器械", "keep", True, 5.0, "L", False, "nh", None),
 "mosq_5_cur": ("5吋彎蚊式止血鉗", "器械", "keep", True, 5.0, "L", False, "clamp", None),
 "mosq_5_str": ("5吋直蚊式止血鉗", "器械", "keep", True, 5.0, "L", False, "clamp", None),
 "towel_clamp_3": ("3吋治療巾夾", "器械", "keep", True, 3.0, "S", False, "clamp", None),
 "towel_clamp_5": ("5吋布鉗", "器械", "keep", True, 5.0, "L", False, "clamp", None),
 "mayo_str_7": ("7吋直梅歐剪刀", "器械", "keep", True, 7.0, "L", False, "sc", None),
 "mayo_str_65": ("6 1/2吋直梅歐剪刀", "器械", "keep", True, 6.5, "L", False, "sc", None),
 "mayo_cur_65": ("6 1/2吋彎梅歐剪刀", "器械", "keep", True, 6.5, "L", False, "sc", None),
 "mayo_cur_5": ("5吋彎梅歐剪刀", "器械", "keep", True, 5.0, "L", False, "sc", None),
 "scalpel_3": ("3號刀柄", "器械", "keep", False, 5.2, None, False, "other", None),
 "tissue_sc_7_gold": ("7吋金把組織剪", "器械", "keep", True, 7.0, "L", False, "sc", None),
 "tissue_sc_7_fine": ("7吋細彎組織剪刀", "器械", "keep", True, 7.0, "L", False, "sc", None),
 "tissue_sc_5_cur": ("5吋彎組織剪刀", "器械", "keep", True, 5.0, "L", False, "sc", None),
 "iris_sc_45": ("4 1/2吋彎雙尖剪刀", "器械", "keep", True, 4.5, "S", False, "sc", None),
 "surg_sc_55": ("5 1/2吋直鈍/尖外科剪刀", "器械", "keep", True, 5.5, "L", False, "sc", None),
 "suture_sc_7": ("7吋線剪", "器械", "keep", True, 7.0, "L", False, "sc", None),
 "tube_clamp_6": ("6吋管夾", "器械", "keep", True, 6.0, "L", False, "clamp", None),
 "dissect_7": ("7吋剝離鉗", "器械", "keep", True, 7.0, "L", False, "clamp", None),
 "vasc_fc_7": ("7吋血管鑷", "器械", "keep", False, 7.0, None, False, "fc", None),
 "malta_l": ("大號馬它牽開器", "器械", "keep", False, 6.9, None, False, "other", None),
 "thyroid_s": ("小號甲狀腺牽開器", "器械", "keep", False, 7.1, None, False, "other", None),
 "thyroid_l": ("大號甲狀腺牽開器", "器械", "keep", False, 8.6, None, False, "other", None),
 "suction_ped": ("小兒抽吸頭", "器械", "keep", False, 5.6, None, True, "other", None),
 "hem_5_str": ("5吋直止血鉗", "器械", "keep", True, 5.0, "L", False, "clamp", None),
 "hem_5_cur": ("5吋彎止血鉗", "器械", "keep", True, 5.0, "L", False, "clamp", None),
 "hem_6_cur": ("6吋彎止血鉗", "器械", "keep", True, 6.0, "L", False, "clamp", None),
 "hem_65_cur": ("6 1/2吋彎止血鉗", "器械", "keep", True, 6.5, "L", False, "clamp", None),
 "hem_9_cur": ("9吋彎止血鉗", "器械", "keep", True, 9.0, "L", False, "clamp", None),
 "allis_6": ("6吋愛麗絲組織鉗", "器械", "keep", True, 6.0, "L", False, "clamp", None),
 "z_retr_45": ("4 1/2吋Z型牽開器", "器械", "keep", False, 4.5, None, False, "other", None),
 "u_retr_45": ("4 1/2吋ㄇ形牽開器", "器械", "keep", False, 4.5, None, False, "other", None),
 "adson_p_4": ("4吋愛迪生無齒鑷", "器械", "keep", False, 4.0, None, False, "fc", None),
 "adson_t_4": ("4吋愛迪生有齒鑷", "器械", "keep", False, 4.0, None, False, "fc", None),
 "adson_t_45": ("4 1/2吋愛迪生有齒鑷", "器械", "keep", False, 4.5, None, False, "fc", None),
 "adson_p_45": ("4 1/2吋愛迪生無齒鑷", "器械", "keep", False, 4.5, None, False, "fc", None),
 "senn_7": ("7吋辛氏三爪牽開器", "器械", "keep", False, 7.0, None, False, "other", None),
 "trach_dilator": ("氣管擴張器", "器械", "keep", False, 5.6, None, False, "other", None),
 "trach_hook": ("氣管鉤", "器械", "keep", False, 6.5, None, False, "other", None),
 "trach_tube_6": ("6號金屬氣管套管(3件式,無孔)", "器械", "keep", False, 2.8, None, True, "other", ["外管", "內管", "管芯"]),
 "trach_tube_7": ("7號金屬氣管套管(3件式,無孔)", "器械", "keep", False, 2.9, None, True, "other", ["外管", "內管", "管芯"]),
 "skin_hook_1": ("單爪鈎", "器械", "keep", False, 6.0, None, False, "other", None),
 "gauze_ball": ("紗球", "敷料耗材", "bin_blue", False, 1.1, None, False, None, None),
 "gauze_3": ("3\"x3\"紗布", "敷料耗材", "bin_blue", False, 3.1, None, False, None, None),
 "gauze_2": ("2\"x2\"紗布", "敷料耗材", "bin_blue", False, 2.1, None, False, None, None),
 "cotton_ball": ("棉球", "敷料耗材", "bin_blue", False, 0.9, None, False, None, None),
 "tape_white": ("白紗帶(30cm、50cm)", "敷料耗材", "bin_blue", False, 2.6, None, False, None, None),
 "drape_double": ("雙層治療巾", "布類", "linen", False, 2.9, None, False, None, None),
 "drape_fen": ("洞巾", "布類", "linen", False, 3.2, None, False, None, None),
 "wrap_36": ("36\"x36\"包布", "布類", "linen", False, 3.8, None, False, None, None),
 "wrap_46": ("46\"x46\"包布", "布類", "linen", False, 4.5, None, False, None, None),
 "wrap_24": ("24\"x24\"包布", "布類", "linen", False, 3.2, None, False, None, None),
 "wrap_20_white": ("20\"x20\"白色包布(墊盤底)", "布類", "linen", False, 2.9, None, False, None, None),
 "wrap_12_green": ("12\"x12\"綠色包布(墊盤底)", "布類", "linen", False, 2.1, None, False, None, None),
 "sheet_large": ("大單", "布類", "linen", False, 4.8, None, False, None, None),
 "gown_s": ("小手術衣", "布類", "linen", False, 3.6, None, False, None, None),
 "wrap_s": ("小包巾", "布類", "linen", False, 2.6, None, False, None, None),
}

# 盤包：代碼, 名稱, 英文, 使用單位(None=隨機病房), [(品項, 數量)]
T = [
 ("K020", "羊膜穿刺包", "Amniocentesis Tray", None, [("tray_deep",1),("cup_s",2),("bowl_12",1),("sponge_forceps_9",1),("gauze_ball",6),("gauze_3",2),("drape_double",1),("drape_fen",1),("wrap_36",1)]),
 ("K030", "動脈攝影包", "Arteriography Tray", None, [("tray_deep",1),("cup_s",1),("bowl_12",2),("fc_plain_55",1),("fc_toothed_55",1),("basin_kidney",1),("drape_fen",1),("wrap_20_white",1),("wrap_36",2)]),
 ("K040", "心導流A包", "Cardiac Catheterization Tray \"A\"", None, [("tray_m",1),("sponge_forceps_9",1),("nh_7",1),("mosq_5_cur",1),("towel_clamp_3",8),("mayo_str_7",1),("fc_plain_55",1),("scalpel_3",1),("bowl_22",1),("bowl_15",2),("bowl_12",1),("cup_iodine_9",3),("gauze_2",1),("drape_double",2),("wrap_46",2)]),
 ("K050", "中央靜脈測壓盤", "Central Venous Pressure Tray", None, [("tray_s",1),("basin_kidney",1),("cup_s",2),("sheet_large",1),("gown_s",1),("wrap_s",2)]),
 ("K090", "葉克膜置入包", "ECMO Insertion Tray", None, [("nh_7_gold",2),("tissue_sc_7_gold",1),("tube_clamp_6",4),("suture_sc_7",1),("dissect_7",1),("vasc_fc_7",2),("mosq_5_cur",2),("malta_l",1),("towel_clamp_5",4),("thyroid_s",2),("suction_ped",1)]),
 ("K110", "腰椎穿刺包", "Lumbar Puncture Tray", None, [("tray_s",1),("sponge_forceps_9",1),("cup_s",2),("cotton_ball",4),("drape_double",1),("wrap_36",1)]),
 ("K120", "小手術包", "Minor Operating Tray", None, [("tray_m",1),("basin_kidney_s",1),("sponge_forceps_9",1),("cup_s",2),("nh_7",1),("hem_5_str",4),("hem_5_cur",6),("allis_6",2),("mayo_str_65",1),("mayo_cur_65",1),("surg_sc_55",1),("fc_toothed_55",1),("fc_plain_55",1),("z_retr_45",2),("scalpel_3",1),("towel_clamp_3",4),("drape_double",5),("wrap_46",2)]),
 ("K150", "切開引流及縫合包(手術室專用)", "Incision Drainage & Suture Tray for O.R.", "手術室", [("tray_m",1),("adson_p_4",1),("sponge_forceps_9",1),("senn_7",2),("nh_7",1),("scalpel_3",1),("nh_7_gold",1),("basin_kidney_s",1),("allis_6",2),("cup_s",2),("hem_6_cur",2),("hem_5_cur",4),("hem_5_str",2),("towel_clamp_5",4),("surg_sc_55",1),("mayo_cur_65",1),("tissue_sc_7_fine",1),("fc_toothed_55",2),("fc_plain_55",2),("adson_t_4",1),("cotton_ball",4),("drape_fen",1),("drape_double",5),("wrap_46",1)]),
 ("K160", "皮膚消毒包", "Skin Pack", None, [("sponge_forceps_9",1),("cup_s",2),("cotton_ball",4),("drape_fen",1),("drape_double",1),("wrap_24",1)]),
 ("K190", "胸管插入包", "Thoracic Intubation Tray", None, [("tray_m",1),("cup_s",2),("sponge_forceps_9",1),("basin_kidney_s",1),("hem_9_cur",2),("hem_65_cur",2),("mosq_5_cur",6),("nh_7",1),("thyroid_l",1),("thyroid_s",1),("mayo_cur_65",1),("surg_sc_55",1),("towel_clamp_3",4),("fc_toothed_55",1),("fc_plain_55",1),("scalpel_3",1),("gauze_ball",4),("drape_double",5),("wrap_46",1)]),
 ("K200", "氣管切開包", "Tracheostomy Tray", None, [("tray_m",1),("trach_dilator",1),("nh_7",1),("trach_hook",1),("mosq_5_str",4),("basin_kidney",1),("mosq_5_cur",4),("cup_s",2),("mayo_cur_5",1),("trach_tube_6",1),("mayo_cur_65",1),("trach_tube_7",1),("surg_sc_55",1),("fc_toothed_55",1),("fc_plain_55",1),("u_retr_45",2),("towel_clamp_3",4),("scalpel_3",1),("tape_white",2),("cotton_ball",4),("wrap_46",1)]),
 ("K240", "皮膚科專用切開縫合包", "Derm Excision & Suture Tray", "皮膚科門診", [("tray_m",1),("sponge_forceps_9",1),("nh_5_gold",1),("mosq_5_cur",2),("surg_sc_55",1),("tissue_sc_5_cur",1),("iris_sc_45",1),("fc_toothed_5",1),("adson_t_45",1),("adson_p_45",1),("scalpel_3",1),("basin_kidney_s",1),("cup_s",2),("skin_hook_1",1),("cotton_ball",4),("drape_fen",1),("wrap_12_green",1),("wrap_36",2)]),
]

UNITS = ["外科病房", "內科病房", "加護病房", "急診", "兒科病房", "骨科病房", "心臟內科病房", "胸腔內科病房"]

# 器械異常狀況。repair=True 要放送修籃；其他照常清洗。
# look=一眼看到的樣子；magnify=放大鏡看到的；wipe=紗布擦拭後的結果
COND = [
 {"id": "rust", "name": "鏽蝕", "repair": True, "weight": 3, "types": ["sc", "nh", "clamp", "fc", "other"],
  "look": "表面有點暗沉。", "magnify": "刃面／工作端有橘褐色鏽斑，表面粗糙。", "wipe": "擦了還在，紗布沾到一點橘色粉末。"},
 {"id": "crevice_rust", "name": "縫隙鏽蝕", "repair": True, "weight": 2, "types": ["sc", "nh", "clamp"],
  "look": "關節縫看起來有點褐色。", "magnify": "褐色卡在關節縫裡，邊緣不規則。", "wipe": "擦不掉：不是血漬，是縫隙鏽蝕。"},
 {"id": "bent", "name": "彎曲", "repair": True, "weight": 2, "types": ["nh", "clamp", "fc", "sc"],
  "look": "好像怪怪的。", "magnify": "工作端兩邊對不齊，尖端歪向一側。", "wipe": "擦拭沒有變化。"},
 {"id": "broken", "name": "斷裂", "repair": True, "weight": 1, "types": ["clamp", "fc", "other", "sc"],
  "look": "形狀好像少了一截。", "magnify": "尖端斷掉一小截，斷面發亮。", "wipe": "擦拭沒有變化。"},
 {"id": "crack", "name": "裂痕", "repair": True, "weight": 1, "types": ["nh", "clamp", "sc"],
  "look": "看不太出來。", "magnify": "關節旁邊有一條細細的裂紋。", "wipe": "擦拭沒有變化，裂紋還在。"},
 {"id": "blood", "name": "殘留血漬", "repair": False, "weight": 4, "types": ["sc", "nh", "clamp", "fc", "other"],
  "look": "關節縫看起來有點褐色。", "magnify": "褐紅色乾掉的殘留物，附著在表面。", "wipe": "擦得掉一些，紗布沾到褐紅色：是殘留血漬，照常清洗（刷洗要多刷）。"},
 {"id": "scale", "name": "水垢", "repair": False, "weight": 2, "types": ["sc", "nh", "clamp", "fc", "other"],
  "look": "表面有一層霧霧的白色。", "magnify": "白色斑點、乾掉的水痕，沒有凹陷。", "wipe": "稍微變淡：是水垢，照常清洗。"},
 {"id": "discolor", "name": "變色", "repair": False, "weight": 2, "types": ["sc", "nh", "clamp", "fc", "other"],
  "look": "表面有彩虹色或藍色光澤。", "magnify": "均勻的色澤變化，表面光滑、沒有凹陷。", "wipe": "擦拭沒有變化，但表面完好：是變色，照常清洗。"},
]

meta = {}
for k, (name, cat, dest, ring, size, st, lumen, typ, pieces) in I.items():
    meta[k] = {"id": k, "name": name, "category": cat, "dest": dest, "ring": ring, "size": size,
               "stringer": st, "lumen": lumen, "type": typ, "pieces": pieces}

trays = []
for code, name, en, unit, items in T:
    for iid, _ in items:
        assert iid in meta, f"{code} 用到不存在的品項 {iid}"
    trays.append({"code": code, "name": name, "en": en, "unit": unit,
                  "items": [{"id": i, "qty": q} for i, q in items]})

D.mkdir(exist_ok=True)
for fn, obj in [("items.json", meta), ("trays.json", trays), ("units.json", UNITS), ("conditions.json", COND)]:
    (D / fn).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"items {len(meta)}, trays {len(trays)}, conditions {len(COND)}")
