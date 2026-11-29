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
         "handwash", "hamper", "tv_desk", "desk", "fridge", "machine", "door_red", "mop_sink", "cart_door", "pack_shelf", "wall_top"]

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


# ======================================================================
# 第二版比例（使用者指定）：
#   地圖人物 2.5～3 頭身 → 每格 16×32（頭 11px／全身 31px ≈ 2.8 頭身）
#   地圖物件也有高度 → props.png，每個物件 16×32，底部對齊所在格子
#   對話立繪 6～7.5 頭身 → stand_*.png，每張 72×208（頭 28px ≈ 7.3 頭身）
# ======================================================================

def outline(im, col=(27, 31, 34, 255)):
    """替不透明區域加 1px 外框，像素風常用。"""
    px = im.load(); w, h = im.size; add = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 200:
                        add.append((x, y)); break
    for p in add: px[p] = col
    return im


def char32(look):
    """look: body, bodysh, pants, hair, ppe(bool), cap(色名或 None)"""
    sheet = new(16 * 3, 32 * 4)
    for row, facing in enumerate(["down", "left", "right", "up"]):
        for f in range(3):
            im = new(16, 32); d = ImageDraw.Draw(im)
            step = [0, 1, -1][f]
            ppe = look.get("ppe", False)
            # 腿與鞋（走路時一腳往前）
            lc = P[look["pants"]]
            ly = 22
            if facing in ("down", "up"):
                d.rectangle([5, ly, 7, 29 - (step == 1)], fill=lc); d.rectangle([8, ly, 10, 29 - (step == -1)], fill=lc)
                d.rectangle([5, 30 - (step == 1), 7, 31 - (step == 1)], fill=P["white"]); d.rectangle([8, 30 - (step == -1), 10, 31 - (step == -1)], fill=P["white"])
            else:
                fx = 1 if facing == "right" else -1
                d.rectangle([6 + step * fx, ly, 9 + step * fx, 29], fill=lc); d.rectangle([6 - step * fx, ly, 9 - step * fx, 29], fill=P[look["pants"] + "sh"] if look["pants"] + "sh" in P else lc)
                d.rectangle([6 + step * fx, 30, 9 + step * fx + fx, 31], fill=P["white"])
            # 身體
            d.rectangle([4, 12, 11, 22], fill=P[look["body"]]); d.line([4, 22, 11, 22], fill=P[look["bodysh"]])
            if ppe:
                d.rectangle([4, 13, 11, 26], fill=P["gown"]); d.line([4, 26, 11, 26], fill=P["gownsh"]); d.line([7, 14, 7, 25], fill=P["gownsh"])
            elif facing == "down":
                d.polygon([(6, 12), (9, 12), (7, 15)], fill=P["skin"])        # V 領
                d.rectangle([5, 17, 6, 18], fill=P[look["bodysh"]])           # 口袋
            # 手臂
            hand = P["mask"] if ppe else P["skin"]
            sleeve = P["gown"] if ppe else P[look["body"]]
            if facing in ("down", "up"):
                for x, s in ((3, 1), (12, -1)):
                    d.rectangle([x, 13, x, 19 + (step == s)], fill=sleeve); d.point([x, 20 + (step == s)], fill=hand)
            else:
                ax = 7 + (2 if step == 1 else -2 if step == -1 else 0) * (1 if facing == "right" else -1)
                d.rectangle([ax, 13, ax + 1, 19], fill=sleeve); d.rectangle([ax, 20, ax + 1, 20], fill=hand)
            # 頭
            d.rectangle([4, 1, 11, 11], fill=P["skin"]); d.line([4, 11, 11, 11], fill=P["skinsh"])
            hair = P[look["hair"]]
            if facing == "up":
                d.rectangle([4, 1, 11, 10], fill=hair)
            else:
                d.rectangle([4, 1, 11, 4], fill=hair)
                if facing == "down": d.point([4, 5], fill=hair); d.point([11, 5], fill=hair); d.rectangle([4, 5, 4, 8], fill=hair); d.rectangle([11, 5, 11, 8], fill=hair)
                elif facing == "left": d.rectangle([9, 4, 11, 9], fill=hair)
                else: d.rectangle([4, 4, 6, 9], fill=hair)
                eyes = {"down": [6, 9], "left": [5], "right": [10]}[facing]
                for ex in eyes: d.rectangle([ex, 6, ex, 7], fill=P["ink"])
                if ppe:
                    mx0, mx1 = {"down": (5, 10), "left": (4, 8), "right": (7, 11)}[facing]
                    d.rectangle([mx0, 8, mx1, 10], fill=P["mask"])
                elif facing == "down":
                    d.point([7, 9], fill=P["skinsh"]); d.point([8, 9], fill=P["skinsh"])
            if look.get("cap"):
                d.rectangle([3, 0, 12, 3], fill=P[look["cap"]]); d.line([3, 3, 12, 3], fill=P[look["cap"] + "sh"] if look["cap"] + "sh" in P else P["whitesh"])
            sheet.paste(outline(im), (f * 16, row * 32))
    return sheet

P["pants_scrub"] = P["scrub"]; P["pants_scrubsh"] = P["scrubsh"]
P["pants_pink"] = P["scrub2"]; P["pants_pinksh"] = P["scrub2sh"]
P["pants_white"] = P["white"]; P["pants_whitesh"] = P["whitesh"]
P["masksh"] = hexc("78b4c4")
char32({"body": "scrub", "bodysh": "scrubsh", "pants": "pants_scrub", "hair": "hair"}).save(OUT / "player.png")
char32({"body": "scrub", "bodysh": "scrubsh", "pants": "pants_scrub", "hair": "hair", "ppe": True, "cap": "mask"}).save(OUT / "player_ppe.png")
char32({"body": "scrub2", "bodysh": "scrub2sh", "pants": "pants_pink", "hair": "hair2", "ppe": True, "cap": "mask"}).save(OUT / "senior.png")
char32({"body": "white", "bodysh": "whitesh", "pants": "pants_white", "hair": "hair", "cap": "white"}).save(OUT / "nurse.png")


# ---------------------------------------------------------------- 有高度的地圖物件（16×32，透明底，底部對齊格子）
def prop(name):
    im = new(16, 32); d = ImageDraw.Draw(im)
    st, hi, dk = P["steel"], P["steelhi"], P["steeldk"]
    def wallface(top=0):
        d.rectangle([0, top, 15, 31], fill=P["tile"]); d.line([0, top, 15, top], fill=P["walltop"])
        for y in range(top + 4, 22, 5): d.line([0, y, 15, y], fill=hexc("e4dccb"))
        d.rectangle([0, 23, 15, 31], fill=P["beige2"]); d.line([0, 22, 15, 22], fill=P["rail"]); d.line([7, 23, 7, 31], fill=P["beige"]); d.line([0, 31, 15, 31], fill=P["ink"])
    if name == "wall": wallface()
    elif name == "sign":
        wallface(); d.rectangle([2, 8, 13, 17], fill=P["amber"]); d.line([4, 11, 11, 11], fill=P["ink"]); d.line([4, 14, 9, 14], fill=P["ink"])
    elif name in ("door", "door_red", "cart_door"):
        wallface()
        if name == "cart_door":
            d.rectangle([1, 4, 14, 31], fill=st); d.line([7, 4, 7, 31], fill=dk); d.rectangle([3, 18, 5, 19], fill=hi); d.rectangle([10, 18, 12, 19], fill=hi)
        else:
            c = P["doorred"] if name == "door_red" else P["woodhi"]
            d.rectangle([2, 5, 13, 31], fill=c); d.rectangle([3, 6, 12, 30], outline=hexc("00000040"))
            d.rectangle([5, 8, 10, 14], fill=P["waterhi"] if name == "door" else hexc("9e2a27")); d.point([11, 20], fill=P["amber"])
    elif name == "shutter":
        wallface()
        d.rectangle([1, 3, 14, 20], fill=(166, 225, 240, 90))                 # 玻璃（看得到窗外的人）
        d.rectangle([1, 3, 14, 6], fill=hi)
        for y in range(4, 7): d.line([1, y, 14, y], fill=st if y % 2 else hi)
        d.rectangle([0, 21, 15, 26], fill=st); d.rectangle([0, 21, 15, 22], fill=P["green"]); d.line([0, 26, 15, 26], fill=dk)
    elif name == "elevator":
        d.rectangle([0, 2, 15, 31], fill=dk); d.rectangle([1, 6, 14, 31], fill=st); d.line([7, 6, 7, 31], fill=dk); d.line([8, 6, 8, 31], fill=hi)
        d.rectangle([5, 3, 10, 4], fill=P["redhi"])
    elif name == "locker":        # 著裝區：隔離衣櫃（玻璃門看得到衣服）
        d.rectangle([0, 4, 15, 31], fill=P["blue"]); d.rectangle([1, 6, 14, 28], fill=P["bluehi"])
        d.rectangle([2, 7, 13, 16], fill=P["gown"]); d.rectangle([2, 18, 13, 27], fill=P["mask"]); d.line([7, 4, 7, 31], fill=P["ink"])
    elif name == "locker_gray":
        d.rectangle([0, 2, 15, 31], fill=hexc("a7b0a3")); d.line([7, 2, 7, 31], fill=dk); d.line([0, 12, 15, 12], fill=dk); d.line([0, 22, 15, 22], fill=dk)
        for y in (5, 15, 25):
            for x in (3, 11): d.rectangle([x - 1, y, x + 1, y + 1], fill=P["white"])
    elif name == "washer_pt":
        d.rectangle([0, 1, 15, 31], fill=st); d.rectangle([2, 8, 13, 26], fill=P["ink"]); d.rectangle([3, 9, 12, 25], fill=dk)
        for y in (12, 16, 20, 24): d.line([4, y, 11, y], fill=hi)
        d.rectangle([3, 2, 7, 5], fill=P["white"]); d.point([12, 4], fill=P["greenhi"]); d.line([0, 1, 15, 1], fill=hi)
    elif name in ("shelf", "pack_shelf"):
        d.rectangle([0, 2, 15, 31], fill=dk)
        for y in (2, 10, 18, 26): d.line([0, y, 15, y], fill=hi)
        for y in (4, 12, 20, 28):
            if name == "pack_shelf": d.rectangle([1, y, 6, y + 4], fill=P["green"]); d.rectangle([8, y, 14, y + 4], fill=P["greenhi"])
            else: d.rectangle([2, y + 1, 4, y + 4], fill=P["blue"]); d.rectangle([7, y + 2, 9, y + 4], fill=P["amber"]); d.rectangle([11, y, 13, y + 4], fill=P["white"])
    elif name == "fridge":
        d.rectangle([2, 2, 13, 31], fill=hi); d.line([2, 12, 13, 12], fill=dk); d.line([11, 5, 11, 9], fill=dk); d.line([11, 15, 11, 22], fill=dk)
    elif name == "machine":
        d.rectangle([1, 6, 14, 31], fill=P["blue"]); d.rectangle([3, 9, 8, 15], fill=P["bluehi"]); d.point([11, 10], fill=P["greenhi"]); d.point([11, 12], fill=P["amber"])
        d.rectangle([6, 0, 8, 6], fill=st)
    elif name == "table_green":
        d.rectangle([0, 14, 15, 23], fill=st); d.rectangle([1, 15, 14, 21], fill=P["green"]); d.line([1, 15, 14, 15], fill=P["greenhi"])
        d.rectangle([0, 23, 15, 26], fill=dk); d.rectangle([3, 24, 6, 24], fill=P["amber"]); d.rectangle([1, 27, 2, 31], fill=dk); d.rectangle([13, 27, 14, 31], fill=dk)
    elif name == "worktable":
        d.rectangle([0, 14, 15, 23], fill=st); d.line([0, 14, 15, 14], fill=hi); d.rectangle([1, 24, 2, 31], fill=dk); d.rectangle([13, 24, 14, 31], fill=dk)
    elif name == "deep_sink":
        d.rectangle([0, 4, 15, 14], fill=P["tile"]); d.line([12, 4, 12, 15], fill=P["black"]); d.rectangle([10, 4, 14, 6], fill=dk)   # 牆上的水管
        d.rectangle([0, 15, 15, 31], fill=st); d.rectangle([2, 16, 13, 22], fill=dk); d.rectangle([3, 18, 12, 22], fill=P["water"]); d.line([0, 15, 15, 15], fill=hi)
        d.rectangle([2, 25, 6, 27], fill=hi)
    elif name == "handwash":
        d.rectangle([2, 6, 13, 13], fill=P["waterhi"]); d.rectangle([2, 6, 13, 13], outline=hi)
        d.rectangle([1, 18, 14, 24], fill=P["white"]); d.ellipse([4, 19, 11, 23], fill=P["whitesh"]); d.rectangle([7, 15, 8, 19], fill=hi); d.rectangle([6, 25, 9, 31], fill=P["whitesh"])
    elif name == "mop_sink":
        d.rectangle([3, 20, 12, 28], fill=P["white"]); d.rectangle([5, 21, 10, 25], fill=P["whitesh"]); d.rectangle([12, 8, 13, 31], fill=P["wood"]); d.rectangle([1, 27, 4, 31], fill=P["red"])
    elif name == "hamper":
        d.rectangle([3, 18, 12, 31], fill=dk); d.rectangle([2, 16, 13, 18], fill=P["white"]); d.rectangle([4, 20, 11, 29], fill=P["gown"])
    elif name in ("bin_red", "bin_blue", "bin_linen"):
        c = {"bin_red": "red", "bin_blue": "blue", "bin_linen": "green"}[name]
        d.rectangle([3, 18, 12, 31], fill=P[c]); d.rectangle([2, 16, 13, 18], fill=P[c + "hi"]); d.rectangle([5, 23, 10, 25], fill=P["white"])
    elif name == "tv_desk":
        d.rectangle([1, 2, 14, 11], fill=P["black"]); d.rectangle([2, 3, 13, 10], fill=hexc("2c3e50"))
        d.rectangle([0, 18, 15, 22], fill=P["woodhi"]); d.rectangle([1, 23, 2, 31], fill=P["wood"]); d.rectangle([13, 23, 14, 31], fill=P["wood"])
    elif name == "desk":
        d.rectangle([0, 16, 15, 24], fill=P["woodhi"]); d.line([0, 24, 15, 24], fill=P["wood"]); d.rectangle([4, 18, 7, 20], fill=P["red"]); d.rectangle([9, 13, 12, 18], fill=P["white"])
        d.rectangle([1, 25, 2, 31], fill=P["wood"]); d.rectangle([13, 25, 14, 31], fill=P["wood"])
    elif name == "cart":
        for y in (10, 18, 26): d.rectangle([1, y, 14, y + 1], fill=hi)
        d.line([1, 10, 1, 30], fill=dk); d.line([14, 10, 14, 30], fill=dk); d.rectangle([3, 13, 12, 17], fill=P["green"]); d.point([2, 31], fill=P["ink"]); d.point([13, 31], fill=P["ink"])
    elif name == "plant":
        d.rectangle([5, 24, 10, 31], fill=P["wood"]); d.ellipse([2, 10, 13, 25], fill=P["green"]); d.point([6, 14], fill=P["greenhi"]); d.point([9, 18], fill=P["greenhi"])
    else:
        return im
    return outline(im) if name not in ("wall", "sign", "door", "door_red", "cart_door", "shutter") else im

props = new(16 * len(TILES), 32)
for i, n in enumerate(TILES): props.paste(prop(n), (i * 16, 0))
props.save(OUT / "props.png")


# ---------------------------------------------------------------- 對話立繪：6～7.5 頭身（72×208，三種表情）
def stand(look, emo):
    W_, H_ = 72, 208
    im = new(W_, H_); d = ImageDraw.Draw(im)
    cx = 36
    ppe = look.get("ppe", False)
    skin, skinsh = P["skin"], P["skinsh"]
    body, bodysh = P[look["body"]], P[look["bodysh"]]
    pants = P[look["pants"]]
    # 腿與鞋
    d.rectangle([cx - 11, 112, cx - 2, 196], fill=pants); d.rectangle([cx + 2, 112, cx + 11, 196], fill=pants)
    d.line([cx - 2, 120, cx - 2, 196], fill=P[look["pants"] + "sh"]); d.line([cx + 2, 120, cx + 2, 196], fill=P[look["pants"] + "sh"])
    d.rounded_rectangle([cx - 13, 196, cx - 1, 205], 3, fill=P["white"]); d.rounded_rectangle([cx + 1, 196, cx + 13, 205], 3, fill=P["white"])
    d.line([cx - 13, 205, cx - 1, 205], fill=P["whitesh"]); d.line([cx + 1, 205, cx + 13, 205], fill=P["whitesh"])
    # 身體（刷手衣）
    d.polygon([(cx - 18, 44), (cx + 18, 44), (cx + 15, 118), (cx - 15, 118)], fill=body)
    d.polygon([(cx - 6, 44), (cx + 6, 44), (cx, 58)], fill=skin)                       # V 領
    d.line([(cx - 6, 44), (cx, 58)], fill=bodysh); d.line([(cx + 6, 44), (cx, 58)], fill=bodysh)
    d.rectangle([cx - 13, 82, cx - 4, 92], outline=bodysh)                              # 口袋
    d.rectangle([cx + 6, 84, cx + 8, 92], fill=P["amber"])                              # 識別證夾（不寫字）
    if ppe:   # 隔離衣：長到小腿，袖口有鬆緊
        d.polygon([(cx - 19, 46), (cx + 19, 46), (cx + 21, 160), (cx - 21, 160)], fill=P["gown"])
        d.line([(cx, 50), (cx, 160)], fill=P["gownsh"]); d.line([(cx - 21, 160), (cx + 21, 160)], fill=P["gownsh"])
        d.line([(cx - 16, 100), (cx + 16, 100)], fill=P["gownsh"])                      # 腰帶
    # 手臂
    sleeve = P["gown"] if ppe else body
    hand = P["mask"] if ppe else skin
    for s in (-1, 1):
        x0 = cx + s * 18
        d.polygon([(x0, 46), (x0 + s * 7, 52), (x0 + s * 6, 112), (x0, 112)], fill=sleeve)
        if not ppe: d.polygon([(x0, 66), (x0 + s * 7, 66), (x0 + s * 6, 112), (x0, 112)], fill=skin)
        d.rounded_rectangle([min(x0, x0 + s * 7), 110, max(x0, x0 + s * 7), 122], 3, fill=hand)
    # 脖子
    d.rectangle([cx - 4, 34, cx + 4, 46], fill=skinsh if not ppe else skin)
    # 頭（高約 28px）
    d.ellipse([cx - 12, 6, cx + 12, 36], fill=skin)
    hair = P[look["hair"]]
    d.chord([cx - 14, 3, cx + 14, 30], 180, 360, fill=hair)
    d.rectangle([cx - 14, 14, cx - 11, 34 if look.get("long") else 26], fill=hair); d.rectangle([cx + 11, 14, cx + 14, 34 if look.get("long") else 26], fill=hair)
    d.polygon([(cx - 12, 14), (cx - 4, 14), (cx - 9, 20)], fill=hair)                   # 瀏海
    d.polygon([(cx - 2, 14), (cx + 12, 14), (cx + 10, 19)], fill=hair)
    if look.get("cap"):
        cc = P[look["cap"]]
        d.chord([cx - 15, 1, cx + 15, 26], 180, 360, fill=cc); d.rectangle([cx - 15, 13, cx + 15, 15], fill=cc)
        for k in range(cx - 13, cx + 14, 4): d.point([k, 8], fill=P["white"])
    # 臉
    ey = 21
    for s in (-1, 1):
        ex = cx + s * 6
        if emo == "happy":
            d.arc([ex - 3, ey - 2, ex + 3, ey + 3], 200, 340, fill=P["ink"], width=1)
        else:
            d.rectangle([ex - 1, ey - 1, ex + 1, ey + 2], fill=P["ink"]); d.point([ex + (1 if s < 0 else 0), ey - 1], fill=P["white"])
        if emo == "serious": d.line([ex - 3, ey - 5 + (1 if s > 0 else 0), ex + 3, ey - 5 + (0 if s > 0 else 1)], fill=hair)
        else: d.line([ex - 3, ey - 5, ex + 2, ey - 5], fill=hair)
    if ppe:
        d.rounded_rectangle([cx - 10, 25, cx + 10, 34], 3, fill=P["mask"])
        for y in (27, 30): d.line([cx - 8, y, cx + 8, y], fill=P["masksh"])
        d.line([cx - 10, 27, cx - 13, 22], fill=P["whitesh"]); d.line([cx + 10, 27, cx + 13, 22], fill=P["whitesh"])
        if emo == "happy": d.point([cx - 9, 24], fill=P["redhi"]); d.point([cx + 9, 24], fill=P["redhi"])
    else:
        d.point([cx, 26], fill=skinsh)
        if emo == "happy": d.arc([cx - 4, 27, cx + 4, 32], 20, 160, fill=P["ink"]); d.point([cx - 9, 26], fill=P["redhi"]); d.point([cx + 9, 26], fill=P["redhi"])
        elif emo == "serious": d.line([cx - 3, 30, cx + 3, 30], fill=P["ink"])
        else: d.line([cx - 2, 30, cx + 2, 30], fill=hexc("b77b63"))
    return outline(im)

for who, look in {
    "senior": {"body": "scrub2", "bodysh": "scrub2sh", "pants": "pants_pink", "hair": "hair2", "ppe": True, "cap": "mask", "long": True},
    "nurse": {"body": "white", "bodysh": "whitesh", "pants": "pants_white", "hair": "hair", "cap": "white", "long": True},
    "player": {"body": "scrub", "bodysh": "scrubsh", "pants": "pants_scrub", "hair": "hair"},
}.items():
    sheet = new(72 * 3, 208)
    for i, emo in enumerate(["normal", "happy", "serious"]):
        sheet.paste(stand(look, emo), (i * 72, 0))
    sheet.save(OUT / f"stand_{who}.png")

(OUT / "atlas_index.txt").write_text(
    "tiles.png 16×16 地板層: " + ", ".join(f"{i}={n}" for i, n in enumerate(TILES)) + "\n" +
    "props.png 16×32 物件層（同一個索引，底部對齊格子，有前後遮擋）\n" +
    "icons.png 32px: " + ", ".join(f"{i}={n}" for i, n in enumerate(ICONS)) + "\n" +
    "player/player_ppe/senior/nurse.png: 3 欄(站、左腳、右腳) x 4 列(下、左、右、上)，每格 16×32（約 2.8 頭身）\n" +
    "stand_*.png: 對話立繪 72×208（約 7 頭身），0=normal 1=happy 2=serious\n" +
    "portrait_*.png: 舊版 48px 頭像（已不使用）\n", encoding="utf-8")
print("v2 ok")
