"""產生暫用像素素材（placeholder）。之後用 Aseprite 畫正式素材時，
保持同樣的檔名、尺寸與排列，直接覆蓋 assets/sprites/ 裡的檔案即可。
執行：python3 tools/gen_sprites.py
"""
from PIL import Image, ImageDraw
import pathlib, random

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "sprites"
OUT.mkdir(parents=True, exist_ok=True)
T = 16

def hexc(s, a=255):
    s = s.lstrip("#"); return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)

P = {k: hexc(v) for k, v in {
    "ink": "0e1215", "floor": "c9d6dc", "floor2": "b7c6cd", "grout": "a3b4bc",
    "wall": "3a434a", "wallhi": "59646c", "walltop": "222a30",
    "steel": "9aa5ac", "steelhi": "dfe6ea", "steeldk": "5c666d",
    "wood": "8a6a4a", "woodhi": "a8845e", "water": "5fb6d6", "waterhi": "a6e1f0",
    "red": "c0392b", "redhi": "e0614f", "blue": "2f6fb3", "bluehi": "5b98d6",
    "green": "3f8f5a", "greenhi": "6cc28a", "amber": "f2c14e", "paper": "ece8dc",
    "skin": "f1c9a5", "skinsh": "d9a982", "hair": "3b2a20", "hair2": "6b3f2a",
    "scrub": "4f9ab0", "scrubsh": "3a7a8d", "scrub2": "d97a9a", "scrub2sh": "b75d7d",
    "white": "f4f6f7", "whitesh": "cfd6da", "mask": "9fd3e0", "gown": "e8d27a", "gownsh": "c9b35e",
    "warm": "e6dccb", "warm2": "d8ccb8", "black": "1b1f22",
    "terr": "cfcac0", "terr2": "c2bdb2", "terrdot": "a9a397", "beige": "e7dcc6", "beige2": "dccfb5",
    "woodf": "9a5a34", "woodf2": "87492a", "orange": "c9783e", "orange2": "b86a33",
    "bluef": "2f4f8f", "bluef2": "7f9ccf", "tile": "eee6d6", "rail": "c79a63", "doorred": "b8322e",

}.items()}

def new(w, h): return Image.new("RGBA", (w, h), (0, 0, 0, 0))

# ---------------------------------------------------------------- 地圖圖塊
TILES = ["floor", "wall", "window", "worktable", "sink", "washer", "locker", "door",
         "floor_clean", "bin_red", "bin_blue", "bin_linen", "cart", "shelf", "plant", "sign",
         # 依實景追加（第 16 格起）
         "floor_decon", "floor_corridor", "floor_wood", "floor_orange", "floor_blue",
         "shutter", "elevator", "table_green", "deep_sink", "washer_pt", "locker_gray",
         "handwash", "hamper", "tv_desk", "desk", "fridge", "machine", "door_red", "mop_sink", "cart_door", "pack_shelf", "wall_top",
         # 辦公區實景（第 38 格起）
         "iv_pole", "med_device", "walker", "lamp", "corkboard", "bench_white", "water_dispenser", "steel_cabinet", "poster_flow", "poster_quality", "poster_ppe", "poster_safety", "wc_f", "wc_m", "room_sign", "bookcase", "entrance", "meeting_table", "rack_cart", "corkboard2"]

def tile(name):
    im = new(T, T); d = ImageDraw.Draw(im)
    def floor(c1="floor", c2="floor2", g="grout"):
        d.rectangle([0, 0, 15, 15], fill=P[c1])
        d.rectangle([0, 0, 7, 7], fill=P[c2]); d.rectangle([8, 8, 15, 15], fill=P[c2])
        d.line([0, 15, 15, 15], fill=P[g]); d.line([15, 0, 15, 15], fill=P[g])
    if name == "floor": floor()
    elif name == "floor_clean": floor("warm", "warm2", "warm2")
    elif name == "wall":
        d.rectangle([0, 0, 15, 15], fill=P["tile"]); d.rectangle([0, 0, 15, 3], fill=P["walltop"])
        d.rectangle([0, 9, 15, 15], fill=P["beige2"]); d.line([0, 8, 15, 8], fill=P["rail"]); d.line([7, 9, 7, 15], fill=P["beige"]); d.line([0, 15, 15, 15], fill=P["ink"])
    elif name == "window":
        d.rectangle([0, 0, 15, 15], fill=P["wall"]); d.rectangle([1, 2, 14, 10], fill=P["waterhi"])
        d.line([8, 2, 8, 10], fill=P["steeldk"]); d.rectangle([0, 11, 15, 15], fill=P["steel"])
        d.line([0, 11, 15, 11], fill=P["steelhi"]); d.line([0, 15, 15, 15], fill=P["ink"])
    elif name == "worktable":
        floor(); d.rectangle([0, 2, 15, 11], fill=P["steel"]); d.line([0, 2, 15, 2], fill=P["steelhi"])
        d.line([0, 11, 15, 11], fill=P["steeldk"]); d.rectangle([2, 12, 3, 15], fill=P["steeldk"]); d.rectangle([12, 12, 13, 15], fill=P["steeldk"])
    elif name == "sink":
        floor(); d.rectangle([0, 1, 15, 13], fill=P["steel"]); d.rectangle([2, 3, 13, 11], fill=P["steeldk"])
        d.rectangle([3, 5, 12, 10], fill=P["water"]); d.line([4, 6, 8, 6], fill=P["waterhi"]); d.rectangle([7, 0, 8, 3], fill=P["steelhi"])
    elif name == "washer":
        d.rectangle([0, 0, 15, 15], fill=P["steeldk"]); d.rectangle([1, 1, 14, 14], fill=P["steel"])
        d.rectangle([3, 3, 12, 10], fill=P["ink"]); d.rectangle([4, 4, 11, 9], fill=P["water"])
        d.point([12, 12], fill=P["greenhi"]); d.point([10, 12], fill=P["amber"]); d.line([0, 15, 15, 15], fill=P["ink"])
    elif name == "locker":
        d.rectangle([0, 0, 15, 15], fill=P["blue"]); d.line([7, 0, 7, 15], fill=P["ink"])
        for x in (3, 11): d.rectangle([x - 1, 3, x + 1, 4], fill=P["bluehi"])
        d.point([5, 9], fill=P["steelhi"]); d.point([9, 9], fill=P["steelhi"]); d.line([0, 15, 15, 15], fill=P["ink"])
    elif name == "door":
        d.rectangle([0, 0, 15, 15], fill=P["wall"]); d.rectangle([2, 1, 13, 15], fill=P["woodhi"])
        d.rectangle([4, 3, 11, 7], fill=P["waterhi"]); d.point([11, 10], fill=P["amber"])
    elif name in ("bin_red", "bin_blue", "bin_linen"):
        floor(); c = {"bin_red": "red", "bin_blue": "blue", "bin_linen": "green"}[name]
        d.rectangle([3, 3, 12, 15], fill=P[c]); d.rectangle([2, 2, 13, 4], fill=P[c + "hi"]); d.line([3, 15, 12, 15], fill=P["ink"])
    elif name == "cart":
        floor(); d.rectangle([1, 1, 14, 2], fill=P["steelhi"]); d.rectangle([1, 7, 14, 8], fill=P["steelhi"])
        d.rectangle([1, 12, 14, 13], fill=P["steelhi"]); d.line([1, 1, 1, 14], fill=P["steeldk"]); d.line([14, 1, 14, 14], fill=P["steeldk"])
        d.point([2, 15], fill=P["ink"]); d.point([13, 15], fill=P["ink"])
    elif name == "shelf":
        d.rectangle([0, 0, 15, 15], fill=P["steeldk"]);
        for y in (4, 9, 14): d.line([0, y, 15, y], fill=P["steelhi"])
        for x, c in ((2, "blue"), (6, "green"), (10, "paper")): d.rectangle([x, 1, x + 2, 3], fill=P[c]); d.rectangle([x + 1, 6, x + 3, 8], fill=P[c])
    elif name == "plant":
        floor(); d.rectangle([5, 10, 10, 15], fill=P["wood"]); d.ellipse([3, 2, 12, 11], fill=P["green"]); d.point([6, 5], fill=P["greenhi"])
    elif name == "sign":
        d.rectangle([0, 0, 15, 15], fill=P["wall"]); d.rectangle([2, 3, 13, 11], fill=P["amber"]); d.line([4, 6, 11, 6], fill=P["ink"]); d.line([4, 8, 9, 8], fill=P["ink"])
    elif name in ("floor_decon", "floor_corridor"):
        a, b = ("terr", "terr2") if name == "floor_decon" else ("beige", "beige2")
        d.rectangle([0, 0, 15, 15], fill=P[a])
        rnd = random.Random(7 if name == "floor_decon" else 9)
        for _ in range(10): d.point([rnd.randint(0, 15), rnd.randint(0, 15)], fill=P["terrdot"] if name == "floor_decon" else P[b])
        d.line([0, 15, 15, 15], fill=P[b])
    elif name == "floor_wood":
        d.rectangle([0, 0, 15, 15], fill=P["woodf"])
        for y in (3, 7, 11, 15): d.line([0, y, 15, y], fill=P["woodf2"])
        for pt in ([5, 1], [11, 5], [3, 9], [9, 13]): d.point(pt, fill=P["woodf2"])
    elif name == "floor_orange":
        d.rectangle([0, 0, 15, 15], fill=P["orange"]); d.line([0, 15, 15, 15], fill=P["orange2"]); d.point([4, 4], fill=P["beige"])
    elif name == "floor_blue":
        d.rectangle([0, 0, 15, 15], fill=P["bluef2"]); d.rectangle([0, 0, 7, 7], fill=P["bluef"]); d.rectangle([8, 8, 15, 15], fill=P["bluef"])
    elif name == "shutter":
        d.rectangle([0, 0, 15, 15], fill=P["tile"])
        for y in range(1, 11, 2): d.line([1, y, 14, y], fill=P["steelhi"]); d.line([1, y + 1, 14, y + 1], fill=P["steel"])
        d.rectangle([0, 11, 15, 15], fill=P["steel"]); d.rectangle([0, 11, 15, 12], fill=P["green"]); d.line([0, 15, 15, 15], fill=P["ink"])
    elif name == "elevator":
        d.rectangle([0, 0, 15, 15], fill=P["steeldk"]); d.rectangle([1, 1, 14, 15], fill=P["steel"])
        d.line([7, 1, 7, 15], fill=P["steeldk"]); d.line([8, 1, 8, 15], fill=P["steelhi"])
    elif name == "table_green":
        d.rectangle([0, 0, 15, 15], fill=P["terr"])
        d.rectangle([0, 1, 15, 11], fill=P["steel"]); d.rectangle([1, 2, 14, 9], fill=P["green"]); d.line([1, 2, 14, 2], fill=P["greenhi"])
        d.rectangle([0, 11, 15, 15], fill=P["steeldk"]); d.rectangle([3, 13, 6, 13], fill=P["amber"])
    elif name == "deep_sink":
        d.rectangle([0, 0, 15, 15], fill=P["tile"]); d.rectangle([0, 3, 15, 15], fill=P["steel"]); d.rectangle([2, 4, 13, 10], fill=P["steeldk"])
        d.rectangle([3, 6, 12, 10], fill=P["water"]); d.line([0, 3, 15, 3], fill=P["steelhi"]); d.line([12, 0, 12, 4], fill=P["black"]); d.rectangle([2, 12, 6, 14], fill=P["steelhi"])
    elif name == "washer_pt":
        d.rectangle([0, 0, 15, 15], fill=P["steel"]); d.rectangle([2, 2, 13, 13], fill=P["ink"]); d.rectangle([3, 3, 12, 12], fill=P["steeldk"])
        for y in (5, 8, 11): d.line([4, y, 11, y], fill=P["steelhi"])
        d.line([0, 0, 15, 0], fill=P["steelhi"]); d.line([0, 15, 15, 15], fill=P["ink"])
    elif name == "locker_gray":
        d.rectangle([0, 0, 15, 15], fill=hexc("a7b0a3")); d.line([7, 0, 7, 15], fill=P["steeldk"]); d.line([0, 7, 15, 7], fill=P["steeldk"])
        for x in (3, 11): d.rectangle([x - 1, 2, x + 1, 3], fill=P["white"]); d.rectangle([x - 1, 10, x + 1, 11], fill=P["white"])
        d.line([0, 15, 15, 15], fill=P["ink"])
    elif name == "handwash":
        d.rectangle([0, 0, 15, 15], fill=P["tile"]); d.rectangle([2, 0, 13, 4], fill=P["waterhi"]); d.rectangle([1, 6, 14, 12], fill=P["white"])
        d.ellipse([4, 7, 11, 11], fill=P["whitesh"]); d.rectangle([7, 4, 8, 7], fill=P["steelhi"])
    elif name == "hamper":
        d.rectangle([0, 0, 15, 15], fill=P["beige"]); d.rectangle([3, 4, 12, 15], fill=P["steeldk"]); d.rectangle([2, 3, 13, 5], fill=P["white"]); d.rectangle([4, 7, 11, 13], fill=P["gown"])
    elif name == "tv_desk":
        d.rectangle([0, 0, 15, 15], fill=P["tile"]); d.rectangle([1, 1, 14, 9], fill=P["black"]); d.rectangle([2, 2, 13, 8], fill=hexc("2c3e50")); d.rectangle([0, 11, 15, 15], fill=P["woodhi"])
    elif name == "desk":
        d.rectangle([0, 0, 15, 15], fill=P["woodf"]); d.rectangle([0, 2, 15, 12], fill=P["woodhi"]); d.line([0, 12, 15, 12], fill=P["wood"]); d.rectangle([4, 5, 7, 7], fill=P["red"]); d.rectangle([9, 4, 12, 8], fill=P["white"])
    elif name == "fridge":
        d.rectangle([0, 0, 15, 15], fill=P["tile"]); d.rectangle([2, 0, 13, 15], fill=P["steelhi"]); d.line([2, 6, 13, 6], fill=P["steeldk"]); d.line([11, 2, 11, 4], fill=P["steeldk"]); d.line([11, 8, 11, 12], fill=P["steeldk"])
    elif name == "machine":
        d.rectangle([0, 0, 15, 15], fill=P["terr"]); d.rectangle([1, 1, 14, 15], fill=P["blue"]); d.rectangle([3, 3, 7, 7], fill=P["bluehi"]); d.point([11, 4], fill=P["greenhi"]); d.point([11, 6], fill=P["amber"])
    elif name == "door_red":
        d.rectangle([0, 0, 15, 15], fill=P["wall"]); d.rectangle([2, 1, 13, 15], fill=P["doorred"]); d.rectangle([4, 3, 11, 8], fill=hexc("9e2a27")); d.point([11, 10], fill=P["amber"])
    elif name == "mop_sink":
        d.rectangle([0, 0, 15, 15], fill=P["tile"]); d.rectangle([3, 7, 12, 13], fill=P["white"]); d.rectangle([5, 8, 10, 11], fill=P["whitesh"]); d.rectangle([12, 2, 13, 14], fill=P["wood"]); d.rectangle([1, 12, 4, 15], fill=P["red"])
    elif name == "cart_door":
        d.rectangle([0, 0, 15, 15], fill=P["wall"]); d.rectangle([1, 1, 14, 15], fill=P["steel"]); d.line([7, 1, 7, 15], fill=P["steeldk"]); d.rectangle([3, 6, 5, 7], fill=P["steelhi"]); d.rectangle([10, 6, 12, 7], fill=P["steelhi"])
    elif name == "pack_shelf":
        d.rectangle([0, 0, 15, 15], fill=P["steeldk"])
        for y in (5, 10, 15): d.line([0, y, 15, y], fill=P["steelhi"])
        for y in (1, 6, 11): d.rectangle([1, y, 6, y + 3], fill=P["green"]); d.rectangle([8, y, 14, y + 3], fill=P["greenhi"])
    elif name == "wall_top":
        d.rectangle([0, 0, 15, 15], fill=P["walltop"]); d.line([0, 0, 15, 0], fill=P["wall"]); d.point([4, 6], fill=P["wall"]); d.point([11, 11], fill=P["wall"])
    return im

atlas = new(T * len(TILES), T)
for i, n in enumerate(TILES): atlas.paste(tile(n), (i * T, 0))
atlas.save(OUT / "tiles.png")

# ---------------------------------------------------------------- 角色（3 格走路 × 4 方向：下、左、右、上）
def char(body, bodysh, hair, ppe=False, cap=None):
    sheet = new(T * 3, T * 4)
    for row, facing in enumerate(["down", "left", "right", "up"]):
        for f in range(3):
            im = new(T, T); d = ImageDraw.Draw(im)
            step = [0, 1, -1][f]
            # 腳
            lx, rx = 6, 9
            d.rectangle([lx, 13 + (step == 1), lx + 1, 15], fill=P["black"]); d.rectangle([rx, 13 + (step == -1), rx + 1, 15], fill=P["black"])
            # 身體
            d.rectangle([4, 8, 11, 13], fill=P[body]); d.line([4, 13, 11, 13], fill=P[bodysh])
            if ppe: d.rectangle([5, 9, 10, 13], fill=P["gown"]); d.line([5, 13, 10, 13], fill=P["gownsh"])
            # 手
            d.rectangle([3, 9, 3, 11 + (step == -1)], fill=P["skin"] if not ppe else P["mask"]); d.rectangle([12, 9, 12, 11 + (step == 1)], fill=P["skin"] if not ppe else P["mask"])
            # 頭
            d.rectangle([4, 1, 11, 7], fill=P["skin"]); d.line([4, 7, 11, 7], fill=P["skinsh"])
            if facing == "up": d.rectangle([4, 1, 11, 7], fill=P[hair])
            else:
                d.rectangle([4, 1, 11, 3], fill=P[hair]); d.point([4, 4], fill=P[hair]); d.point([11, 4], fill=P[hair])
                eyes = {"down": [(6, 5), (9, 5)], "left": [(5, 5)], "right": [(10, 5)]}[facing]
                for e in eyes: d.point(e, fill=P["ink"])
                if ppe and facing != "up": d.rectangle([5 if facing != "right" else 6, 6, 10 if facing != "left" else 9, 7], fill=P["mask"])
            if cap: d.rectangle([4, 0, 11, 2], fill=P[cap])
            sheet.paste(im, (f * T, row * T))
    return sheet

char("scrub", "scrubsh", "hair").save(OUT / "player.png")
char("scrub", "scrubsh", "hair", ppe=True, cap="mask").save(OUT / "player_ppe.png")
char("scrub2", "scrub2sh", "hair2", ppe=True, cap="mask").save(OUT / "senior.png")
char("white", "whitesh", "hair", cap="white").save(OUT / "nurse.png")

# ---------------------------------------------------------------- 對話立繪（48×48，三種表情：normal / happy / serious）
def portrait(body, hair, emo, ppe=False, cap=None):
    S = 48; im = new(S, S); d = ImageDraw.Draw(im)
    d.rectangle([8, 36, 39, 47], fill=P[body]); d.polygon([(18, 36), (24, 42), (30, 36)], fill=P["skin"])
    if ppe: d.rectangle([10, 38, 37, 47], fill=P["gown"])
    d.ellipse([12, 8, 35, 35], fill=P["skin"])
    d.ellipse([10, 4, 37, 20], fill=P[hair]); d.rectangle([10, 12, 13, 30], fill=P[hair]); d.rectangle([34, 12, 37, 30], fill=P[hair])
    if cap: d.ellipse([10, 2, 37, 15], fill=P[cap])
    ey = 21
    if emo == "happy":
        d.arc([16, ey - 2, 21, ey + 3], 200, 340, fill=P["ink"]); d.arc([26, ey - 2, 31, ey + 3], 200, 340, fill=P["ink"])
    elif emo == "serious":
        d.line([16, ey - 3, 21, ey - 2], fill=P["ink"]); d.line([31, ey - 3, 26, ey - 2], fill=P["ink"])
        d.rectangle([18, ey, 19, ey + 1], fill=P["ink"]); d.rectangle([28, ey, 29, ey + 1], fill=P["ink"])
    else:
        d.rectangle([18, ey, 19, ey + 2], fill=P["ink"]); d.rectangle([28, ey, 29, ey + 2], fill=P["ink"])
    if ppe: d.rounded_rectangle([15, 26, 32, 34], 3, fill=P["mask"]); d.line([15, 28, 11, 24], fill=P["whitesh"]); d.line([32, 28, 36, 24], fill=P["whitesh"])
    else:
        if emo == "happy": d.arc([20, 26, 27, 31], 20, 160, fill=P["ink"])
        elif emo == "serious": d.line([21, 29, 26, 29], fill=P["ink"])
        else: d.line([21, 29, 26, 29], fill=P["skinsh"])
    d.point([16, 26], fill=P["redhi"] if emo == "happy" else P["skin"]); d.point([31, 26], fill=P["redhi"] if emo == "happy" else P["skin"])
    return im

for who, args in {"senior": ("scrub2", "hair2", True, "mask"), "nurse": ("white", "hair", False, "white"), "player": ("scrub", "hair", False, None)}.items():
    sheet = new(48 * 3, 48)
    for i, emo in enumerate(["normal", "happy", "serious"]):
        sheet.paste(portrait(args[0], args[1], emo, args[2], args[3]), (i * 48, 0))
    sheet.save(OUT / f"portrait_{who}.png")

# ---------------------------------------------------------------- 物品圖示（32×32）
ICONS = ["clamp", "nh", "sc", "fc", "other", "lumen", "bowl", "cup", "tray", "basin", "linen", "gauze", "band"]

def icon(kind):
    S = 32; im = new(S, S); d = ImageDraw.Draw(im)
    st, hi, dk = P["steel"], P["steelhi"], P["steeldk"]
    def rings(y=24):
        d.ellipse([3, y - 4, 10, y + 3], outline=dk, width=2); d.ellipse([12, y - 4, 19, y + 3], outline=dk, width=2)
    if kind in ("clamp", "nh"):
        rings(); d.line([8, 21, 25, 6], fill=st, width=2); d.line([15, 21, 27, 8], fill=st, width=2); d.point([19, 14], fill=dk)
        if kind == "nh": d.rectangle([24, 4, 28, 8], fill=P["amber"])
        d.line([9, 20, 24, 7], fill=hi)
    elif kind == "sc":
        rings(); d.line([8, 21, 27, 4], fill=st, width=3); d.line([15, 21, 29, 9], fill=st, width=3); d.point([18, 14], fill=dk); d.line([10, 19, 26, 5], fill=hi)
    elif kind == "fc":
        d.line([4, 27, 27, 5], fill=st, width=3); d.line([6, 28, 29, 7], fill=dk, width=1); d.line([5, 26, 26, 5], fill=hi)
        for k in range(4): d.point([9 + k * 3, 23 - k * 3], fill=dk)
    elif kind == "other":
        d.rectangle([4, 14, 22, 17], fill=st); d.line([4, 14, 22, 14], fill=hi); d.rectangle([22, 8, 25, 23], fill=st); d.rectangle([25, 8, 28, 10], fill=dk); d.rectangle([25, 21, 28, 23], fill=dk)
    elif kind == "lumen":
        d.rounded_rectangle([3, 13, 28, 19], 3, fill=st); d.line([4, 14, 27, 14], fill=hi); d.ellipse([25, 12, 30, 20], fill=dk); d.ellipse([26, 14, 29, 18], fill=P["ink"])
    elif kind == "bowl":
        d.ellipse([3, 8, 28, 26], fill=dk); d.ellipse([4, 9, 27, 24], fill=st); d.ellipse([8, 12, 23, 21], fill=hi); d.ellipse([11, 14, 20, 19], fill=st)
    elif kind == "cup":
        d.rectangle([9, 10, 22, 26], fill=st); d.ellipse([9, 7, 22, 13], fill=hi); d.ellipse([11, 8, 20, 12], fill=dk); d.line([9, 26, 22, 26], fill=dk)
    elif kind == "tray":
        d.rectangle([2, 8, 29, 25], fill=dk); d.rectangle([3, 9, 28, 24], fill=st); d.rectangle([6, 12, 25, 21], fill=hi); d.line([3, 9, 28, 9], fill=P["white"])
    elif kind == "basin":
        d.pieslice([2, 4, 29, 30], 200, 340, fill=st); d.ellipse([8, 12, 23, 26], fill=(0, 0, 0, 0)); d.rectangle([2, 15, 29, 22], fill=st)
        d.ellipse([9, 12, 22, 25], fill=(0, 0, 0, 0)); d.line([2, 15, 29, 15], fill=hi); d.line([2, 22, 29, 22], fill=dk)
    elif kind == "linen":
        d.rectangle([4, 9, 27, 25], fill=P["green"]); d.line([4, 9, 27, 9], fill=P["greenhi"]); d.line([4, 17, 27, 17], fill=P["greenhi"]); d.polygon([(4, 9), (12, 9), (4, 15)], fill=P["greenhi"])
    elif kind == "gauze":
        d.rectangle([7, 8, 24, 25], fill=P["white"]);
        for k in range(8, 25, 3): d.line([7, k, 24, k], fill=P["whitesh"]); d.line([k, 8, k, 25], fill=P["whitesh"])
    elif kind == "band":
        d.ellipse([10, 10, 21, 21], outline=P["amber"], width=2)
    return im

isheet = new(32 * len(ICONS), 32)
for i, k in enumerate(ICONS): isheet.paste(icon(k), (i * 32, 0))
isheet.save(OUT / "icons.png")

(OUT / "atlas_index.txt").write_text(
    "tiles.png 16px: " + ", ".join(f"{i}={n}" for i, n in enumerate(TILES)) + "\n" +
    "icons.png 32px: " + ", ".join(f"{i}={n}" for i, n in enumerate(ICONS)) + "\n" +
    "player/senior/nurse.png: 3 欄(站、左腳、右腳) x 4 列(下、左、右、上)，每格 16px\n" +
    "portrait_*.png: 48px，0=normal 1=happy 2=serious\n", encoding="utf-8")
print("ok")


