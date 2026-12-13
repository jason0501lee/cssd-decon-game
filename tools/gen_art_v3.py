"""第三版人物與物件（精緻版）。執行：python3 tools/gen_art_v3.py（gen_sprites.py 之後跑）
- 地圖小人：逐格手排像素樣板（16×32，約 2.3～2.5 頭身），參考掌機 RPG 地圖小人的作法：
  深色外框、三階明暗、2px 高的眼睛、3 格走路。換顏色就能做出不同角色、穿防護裝備的版本。
- 對話立繪：88×240（約 7.5 頭身）的動畫風像素立繪：大眼睛（虹膜＋高光）、頭髮光環與髮束、衣服皺褶、彩色外框。
- 地圖物件：16×48，底部對齊格子；高度以「人約 30px ≈ 160cm」換算（工作檯到腰、桶子到膝、櫃子比人高）。
全部是原創造型，只參考風格，不複製任何遊戲角色。
"""
from PIL import Image, ImageDraw
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets" / "sprites"


def C(h, a=255):
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# ====================================================================== 地圖小人樣板
# 字母：O 外框  h/H/k 頭髮(主/暗/亮)  s/S 皮膚(主/暗)  e 眼睛  c/C/l 上衣(主/暗/亮)
#       p/P 褲子  b/B 鞋  其餘 . 透明
DOWN = """
................
................
....OOOOOOOO....
...OhhhhhhhhO...
..OhhkkhhhhhhO..
..OhkhhhhhhhhO..
..OhhhhhhhhhhO..
..OhHhhhhhhHhO..
..OHsHhhhhHsHO..
..OHssssssssHO..
..OssessssessO..
..OssessssessO..
..OSssssssssSO..
...OSssssssSO...
....OOSSSSOO....
...OOccSSccOO...
..OlccccSccccO..
.OlccccccccccCO.
.OlcCcccccccCCO.
.OlcCcccccccCCO.
.OlcOcccccccOCO.
.OsOccccccccOsO.
..OOccccccccOO..
...OCCCCCCCCO...
...OppppppppO...
...OpppOOpppO...
...OpppOOpppO...
...OpPpOOpPpO...
...OpPpOOpPpO...
...ObbbOObbbO...
...ObBbOObBbO...
....OOO..OOO....
"""
UP = """
................
................
....OOOOOOOO....
...OhhhhhhhhO...
..OhhkkhhhhhhO..
..OhkhhhhhhhhO..
..OhhhhhhhhhhO..
..OhhhhhhhhhHO..
..OhhhhhhhhhHO..
..OhhhhhhhhhHO..
..OHhhhhhhhhHO..
..OHhhhhhhhHHO..
..OHHhhhhhhHHO..
...OHHhhhhHHO...
....OOSSSSOO....
...OOccccccOO...
..OlccccccccCO..
.OlccccccccccCO.
.OlcCccccccCCCO.
.OlcCccccccCCCO.
.OlcOcccccccOCO.
.OsOccccccccOsO.
..OOccccccccOO..
...OCCCCCCCCO...
...OppppppppO...
...OpppOOpppO...
...OpppOOpppO...
...OpPpOOpPpO...
...OpPpOOpPpO...
...ObbbOObbbO...
...ObBbOObBbO...
....OOO..OOO....
"""
LEFT = """
................
................
.....OOOOOOO....
....OhhhhhhhO...
...OhhkkhhhhhO..
..OhkhhhhhhhhO..
..OhhhhhhhhhhO..
..OHhhhhhhhhhO..
..OsHhhhhhhhhO..
.OsssHhhhhhhhO..
.OsesShhhhhhHO..
.OsesSShhhhhHO..
..OssSSShhhhHO..
...OSSSSHhhHO...
....OOSSSOOO....
....OccccccO....
...OcccccccCO...
...OccllcccCO...
...OcclllccCO...
...OcclllccCO...
...OccClCccCO...
...OccCsCccCO...
....OccCCccO....
....OCCCCCCO....
....OppppppO....
....OppppPPO....
....OppppPPO....
....OppppPPO....
....OpppPPPO....
...ObbbbbBBO....
...OBBBBBBBO....
....OOOOOOO.....
"""
# 側面走路：跨步的腿（取代 26～31 列）
STRIDE = """
...OppppPPPO....
..OpppOOPPPO....
..OppO..OPPO....
.ObbbO..OBBO....
.OBBBO..OBBBO...
..OOO....OOO....
"""


def rows(t):
    r = [l for l in t.strip("\n").split("\n")]
    for l in r:
        assert len(l) == 16, (len(l), l)
    assert len(r) in (32, 6), len(r)
    return [list(l) for l in r]


def flip(g):
    return [list(reversed(r)) for r in g]


def lift(g, cols, n=1):
    """把某隻腳（欄位範圍）往上抬 n 格：走路的那一步。"""
    g = [r[:] for r in g]
    for x in cols:
        for y in range(24, 32):
            src = y + n
            g[y][x] = g[src][x] if src < 32 else "."
    return g


def frames(base, side=False):
    if side:
        f1 = [r[:] for r in base]
        st = rows(STRIDE)
        for i in range(6):
            f1[26 + i] = st[i][:]
        f2 = [r[:] for r in f1]
        for y in range(26, 32):                                   # 另一隻腳在前：明暗互換
            f2[y] = [{"p": "P", "P": "p", "b": "B", "B": "b"}.get(ch, ch) for ch in f2[y]]
        # 手臂前後擺
        for y in (17, 18, 19):
            f1[y] = [("c" if ch == "l" else ch) for ch in f1[y]]
        return [base, f1, f2]
    return [base, lift(base, range(3, 8)), lift(base, range(8, 13))]


def paint(g, pal, rules):
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    px = im.load()
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            ch = rules(ch, x, y)
            if ch != "." and ch in pal:
                px[x, y] = pal[ch]
    return im


def look_rules(ppe=False, cap_rows=7, mask=False, gown=False, nurse_cap=False):
    def f(ch, x, y):
        if ppe and ch in "hHk" and y <= cap_rows:
            return {"h": "x", "H": "X", "k": "y"}[ch]
        if nurse_cap and ch in "hHk" and y <= 4:
            return {"h": "x", "H": "X", "k": "y"}[ch]
        if mask and ch in "sS" and 12 <= y <= 13:
            return "m" if ch == "s" else "M"
        if gown:
            if ch in "cl": return "g"
            if ch == "C": return "G"
            if ch in "pP" and y <= 27: return "g" if ch == "p" else "G"
            if ch in "sS" and y >= 17: return "t"
        return ch
    return f


BASE_PAL = {"O": C("1d2430"), "e": C("1d2430"), "s": C("f6d2b4"), "S": C("dfae8c"),
            "b": C("f4f6f7"), "B": C("c9d1d6"),
            "x": C("8fd0e3"), "X": C("5fa9c2"), "y": C("c8eef7"),          # 髮帽（淺藍）
            "m": C("a9dceb"), "M": C("7cbcd0"),                             # 口罩
            "g": C("f0d46e"), "G": C("c9a940"), "t": C("6fb6d8")}           # 隔離衣、手套


def pal(**kw):
    p = dict(BASE_PAL)
    for k, v in kw.items():
        p[k] = C(v)
    return p


CHARS = {
    # 主角：短髮、藍綠色刷手衣
    "player": (pal(h="3b2a22", H="261a15", k="6b4c3c", c="3f9aa8", C="2b7280", l="74c3cf", p="2f7c89", P="215a64"), {}),
    "player_ppe": (pal(h="3b2a22", H="261a15", k="6b4c3c", c="3f9aa8", C="2b7280", l="74c3cf", p="2f7c89", P="215a64"),
                   {"ppe": True, "mask": True, "gown": True}),
    # 學姊：紅棕長髮、粉紅刷手衣、全套防護
    "senior": (pal(h="7a3b25", H="52261a", k="a8644a", c="e08aa5", C="b9607d", l="f2b5c8", p="d77996", P="ac5571"),
               {"ppe": True, "mask": True, "gown": True}),
    # 病房護理師：白色制服、小護士帽
    "nurse": (pal(h="2e2626", H="1a1515", k="5b4b4b", c="f4f6f7", C="c7d0d6", l="ffffff", p="eef1f3", P="c4ccd2",
                  x="ffffff", X="d5dde2", y="ffffff"), {"nurse_cap": True}),
}


def sheet(palette, opts):
    rule = look_rules(**opts)
    order = [(rows(DOWN), False), (rows(LEFT), True), (flip(rows(LEFT)), True), (rows(UP), False)]
    im = Image.new("RGBA", (48, 128), (0, 0, 0, 0))
    for r, (g, side) in enumerate(order):
        for f, fr in enumerate(frames(g, side)):
            im.paste(paint(fr, palette, rule), (f * 16, r * 32))
    return im


for name, (p, o) in CHARS.items():
    sheet(p, o).save(OUT / f"{name}.png")


# ====================================================================== 對話立繪（88×240，約 7.5 頭身）
def outline(im, col):
    px = im.load(); w, h = im.size; add = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 200:
                        add.append((x, y)); break
    for p in add:
        px[p] = col
    return im


def stand(L, emo):
    W, H = 88, 240
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx = 44
    sk, sk2, sk3 = C("f7d6ba"), C("e6b393"), C("cf9677")
    top, top2, top3 = C(L["top"]), C(L["top2"]), C(L["top3"])
    pa, pa2 = C(L["pants"]), C(L["pants2"])
    hair, hair2, hair3 = C(L["hair"]), C(L["hair2"]), C(L["hair3"])
    ppe = L.get("ppe", False)
    # ---------- 腿、鞋
    d.polygon([(cx - 13, 132), (cx - 1, 132), (cx - 2, 226), (cx - 12, 226)], fill=pa)
    d.polygon([(cx + 1, 132), (cx + 13, 132), (cx + 12, 226), (cx + 2, 226)], fill=pa)
    d.line([(cx - 5, 140), (cx - 6, 224)], fill=pa2); d.line([(cx + 9, 140), (cx + 10, 224)], fill=pa2)
    d.polygon([(cx + 4, 132), (cx + 13, 132), (cx + 12, 226), (cx + 8, 226)], fill=pa2)
    for sx in (-1, 1):
        x0, x1 = (cx - 14, cx - 1) if sx < 0 else (cx + 1, cx + 14)
        d.rounded_rectangle([x0, 224, x1, 236], 4, fill=C("f4f6f7")); d.line([(x0 + 2, 236), (x1 - 2, 236)], fill=C("aeb8bf"))
        d.line([(x0 + 2, 228), (x1 - 3, 228)], fill=C("dfe5e9"))
    # ---------- 身體（刷手衣）
    torso = [(cx - 19, 54), (cx + 19, 54), (cx + 17, 136), (cx - 17, 136)]
    d.polygon(torso, fill=top)
    d.polygon([(cx + 8, 56), (cx + 19, 54), (cx + 17, 136), (cx + 9, 136)], fill=top2)               # 右側陰影
    d.polygon([(cx - 7, 54), (cx + 7, 54), (cx, 70)], fill=sk); d.line([(cx - 7, 54), (cx, 70)], fill=top3); d.line([(cx + 7, 54), (cx, 70)], fill=top3)
    d.rectangle([cx - 15, 96, cx - 5, 108], outline=top3); d.line([(cx - 15, 99), (cx - 5, 99)], fill=top3)  # 口袋
    d.line([(cx - 3, 84), (cx - 6, 132)], fill=top2); d.line([(cx + 3, 90), (cx + 1, 130)], fill=top2)     # 皺褶
    d.rectangle([cx + 8, 76, cx + 11, 86], fill=C("f2c14e")); d.line([(cx + 9, 64), (cx + 9, 76)], fill=C("5c666d"))  # 識別證
    if ppe:   # 隔離衣：蓋到小腿，袖子有鬆緊袖口
        g, g2, g3 = C("f3d873"), C("d4b44a"), C("ad8f2f")
        d.polygon([(cx - 21, 56), (cx + 21, 56), (cx + 25, 184), (cx - 25, 184)], fill=g)
        d.polygon([(cx + 8, 58), (cx + 21, 56), (cx + 25, 184), (cx + 11, 184)], fill=g2)
        for fx in (-14, -4, 6, 16):
            d.line([(cx + fx // 2, 120), (cx + fx, 182)], fill=g2)
        d.line([(cx - 20, 116), (cx + 20, 116)], fill=g3); d.line([(cx - 20, 117), (cx + 20, 117)], fill=g2)   # 腰帶
        d.line([(cx + 20, 117), (cx + 26, 128)], fill=g3)                                                       # 綁帶
        d.polygon([(cx - 8, 56), (cx + 8, 56), (cx, 62)], fill=top)                                            # 領口露出刷手衣
    # ---------- 手臂
    for s in (-1, 1):
        x0 = cx + s * 19
        sleeve = C("f3d873") if ppe else top
        sleeve2 = C("d4b44a") if ppe else top2
        arm = [(x0, 56), (x0 + s * 9, 66), (x0 + s * 8, 130), (x0 + s * 1, 130)]
        d.polygon(arm, fill=sleeve)
        d.line([(x0 + s * 7, 70), (x0 + s * 6, 128)], fill=sleeve2)
        if not ppe:
            d.polygon([(x0 + s * 1, 80), (x0 + s * 9, 80), (x0 + s * 8, 130), (x0 + s * 1, 130)], fill=sk)
            d.line([(x0 + s * 7, 84), (x0 + s * 6, 128)], fill=sk2)
            d.line([(x0 + s * 1, 80), (x0 + s * 9, 80)], fill=top2)
        hand = C("78bfdf") if ppe else sk
        hx0, hx1 = sorted((x0 + s * 1, x0 + s * 9))
        d.rounded_rectangle([hx0, 128, hx1, 142], 4, fill=hand)
        if ppe:
            d.rectangle([hx0, 126, hx1, 129], fill=C("5aa6c9"))                                               # 手套袖口
    # ---------- 後髮（先畫，臉會蓋在上面）
    if L.get("long"):
        d.polygon([(cx - 19, 16), (cx + 19, 16), (cx + 21, 70), (cx + 13, 74), (cx + 15, 44), (cx - 15, 44), (cx - 13, 74), (cx - 21, 70)], fill=hair2)
    d.ellipse([cx - 19, 0, cx + 19, 44], fill=hair2)
    # ---------- 脖子
    d.rectangle([cx - 5, 46, cx + 5, 58], fill=sk2)
    # ---------- 臉（動畫風：下巴尖一點）
    face = [(cx - 14, 16), (cx + 14, 16), (cx + 14, 36), (cx + 9, 46), (cx + 3, 50), (cx - 3, 50), (cx - 9, 46), (cx - 14, 36)]
    d.polygon(face, fill=sk)
    d.polygon([(cx + 10, 42), (cx + 14, 36), (cx + 14, 28), (cx + 12, 42)], fill=sk2)
    d.line([(cx - 14, 18), (cx + 14, 18)], fill=sk2)                                                      # 瀏海陰影
    # ---------- 前髮：頭頂＋髮束（只蓋到額頭）
    d.chord([cx - 18, 0, cx + 18, 34], 180, 360, fill=hair)
    bangs = [[(cx - 17, 14), (cx - 7, 12), (cx - 13, 27)], [(cx - 9, 12), (cx + 1, 12), (cx - 4, 23)],
             [(cx - 1, 12), (cx + 9, 12), (cx + 5, 22)], [(cx + 7, 12), (cx + 17, 14), (cx + 14, 28)]]
    for bg in bangs:
        d.polygon(bg, fill=hair)
    d.polygon([(cx - 18, 14), (cx - 14, 14), (cx - 14, 40), (cx - 18, 34)], fill=hair)                    # 鬢角
    d.polygon([(cx + 18, 14), (cx + 14, 14), (cx + 14, 40), (cx + 18, 34)], fill=hair2)
    d.arc([cx - 14, 3, cx + 12, 21], 200, 320, fill=hair3, width=2)                                       # 光環高光
    d.line([(cx - 10, 8), (cx - 6, 6)], fill=hair3)
    # ---------- 帽子
    if L.get("cap") == "bouffant":
        cc, cc2, cc3 = C("8fd0e3"), C("5fa9c2"), C("c8eef7")
        d.ellipse([cx - 21, -2, cx + 21, 22], fill=cc); d.rectangle([cx - 20, 13, cx + 20, 16], fill=cc2)
        for k in range(-16, 17, 6): d.line([(cx + k, 2), (cx + k + 2, 12)], fill=cc2)
        d.arc([cx - 14, 0, cx + 6, 10], 190, 300, fill=cc3, width=2)
    elif L.get("cap") == "nurse":
        d.polygon([(cx - 12, 5), (cx + 12, 5), (cx + 9, -1), (cx - 9, -1)], fill=C("ffffff"))
        d.rectangle([cx - 12, 5, cx + 12, 7], fill=C("dfe5e9")); d.line([(cx - 3, 1), (cx + 3, 1)], fill=C("e07a7a"))
    # ---------- 眼睛（動畫風：粗上睫毛、虹膜漸層、瞳孔、兩個高光）
    iris, iris2, iris3 = C(L.get("eye", "6b4630")), C(L.get("eye2", "3d2618")), C(L.get("eye3", "a87a55"))
    lash = C("2a1d1a")
    ey = 30
    for s_ in (-1, 1):
        ex = cx + s_ * 7
        x0, x1 = ex - 3, ex + 2
        if emo == "happy":
            d.arc([x0 - 1, ey - 2, x1 + 1, ey + 5], 200, 340, fill=lash, width=2)
        else:
            d.rectangle([x0, ey - 2, x1, ey + 4], fill=C("ffffff"))                       # 眼白
            d.rectangle([x0 + (1 if s_ < 0 else 0), ey - 2, x1 - (0 if s_ < 0 else 1), ey + 4], fill=iris)
            d.rectangle([x0 + (1 if s_ < 0 else 0), ey - 2, x1 - (0 if s_ < 0 else 1), ey - 1], fill=iris2)
            d.line([(x0 + 1, ey + 4), (x1 - 1, ey + 4)], fill=iris3)                     # 下方反光
            d.rectangle([ex - 1, ey, ex, ey + 2], fill=C("1d1412"))                       # 瞳孔
            d.rectangle([ex - 2, ey - 1, ex - 1, ey], fill=C("ffffff"))                   # 大高光
            d.point([ex + 1, ey + 3], fill=C("ffffff"))                                   # 小高光
            d.rectangle([x0 - 1, ey - 4, x1 + 1, ey - 3], fill=lash)                      # 上睫毛（2px）
            tail = x0 - 2 if s_ < 0 else x1 + 2
            d.point([tail, ey - 2], fill=lash)                                            # 眼尾
        bx0, bx1 = ex - 3, ex + 3
        if emo == "serious":
            inner = bx1 if s_ < 0 else bx0
            outer = bx0 if s_ < 0 else bx1
            d.line([(outer, ey - 8), (inner, ey - 6)], fill=hair2)
        else:
            d.line([(bx0, ey - 7), (bx1, ey - 7)], fill=hair2)
    # ---------- 嘴、口罩、腮紅
    if L.get("mask"):
        m, m2 = C("a9dceb"), C("7cbcd0")
        d.polygon([(cx - 14, 36), (cx + 14, 36), (cx + 12, 48), (cx, 51), (cx - 12, 48)], fill=m)
        for y in (40, 44): d.line([(cx - 12, y), (cx + 12, y)], fill=m2)
        d.line([(cx - 14, 38), (cx - 17, 30)], fill=C("e8eef1")); d.line([(cx + 14, 38), (cx + 17, 30)], fill=C("e8eef1"))
        if emo == "happy":
            d.line([(cx - 12, 35), (cx - 9, 35)], fill=C("f19a9a")); d.line([(cx + 9, 35), (cx + 12, 35)], fill=C("f19a9a"))
    else:
        d.point([cx, 38], fill=sk3)
        if emo == "happy":
            d.chord([cx - 4, 40, cx + 4, 46], 0, 180, fill=C("b84f4f")); d.line([(cx - 4, 43), (cx + 4, 43)], fill=C("7a2f2f"))
            d.line([(cx - 12, 37), (cx - 9, 37)], fill=C("f19a9a")); d.line([(cx + 9, 37), (cx + 12, 37)], fill=C("f19a9a"))
        elif emo == "serious":
            d.line([(cx - 3, 44), (cx + 3, 44)], fill=C("8a4a3a"))
        else:
            d.line([(cx - 2, 44), (cx + 2, 44)], fill=C("c07a64"))
    return outline(im, C(L.get("line", "3a2a2a")))


LOOKS = {
    "senior": {"top": "e08aa5", "top2": "b9607d", "top3": "93445f", "pants": "d77996", "pants2": "ac5571",
               "hair": "7a3b25", "hair2": "52261a", "hair3": "b06a4c", "long": True, "ppe": True, "cap": "bouffant", "mask": True,
               "eye": "7a4a2e", "eye2": "4a2a18", "line": "4a2c2c"},
    "nurse": {"top": "f4f6f7", "top2": "d0d8dd", "top3": "a9b3ba", "pants": "eef1f3", "pants2": "c4ccd2",
              "hair": "2e2626", "hair2": "1a1515", "hair3": "6a5a5a", "long": True, "cap": "nurse",
              "eye": "4a3630", "eye2": "2a1d1a", "line": "3a3440"},
    "player": {"top": "3f9aa8", "top2": "2b7280", "top3": "1f5660", "pants": "2f7c89", "pants2": "215a64",
               "hair": "3b2a22", "hair2": "261a15", "hair3": "7a5a48", "eye": "5a3a28", "eye2": "2f1d14", "line": "2a3036"},
}
for who, L in LOOKS.items():
    sh = Image.new("RGBA", (88 * 3, 240), (0, 0, 0, 0))
    for i, emo in enumerate(["normal", "happy", "serious"]):
        sh.paste(stand(L, emo), (i * 88, 0))
    sh.save(OUT / f"stand_{who}.png")
print("v3 chars ok")


# ====================================================================== 地圖物件（16×48，底部對齊格子）
# 比例：人 ≈ 30px ≈ 160cm → 1px ≈ 5.3cm。工作檯 75cm≈14px、垃圾桶 65cm≈12px、
#       置物櫃 190cm≈36px、清洗鍋 200cm≈38px、門 210cm≈32px（嵌在牆面裡）、牆面 32px。
import importlib.util
spec = importlib.util.spec_from_file_location("gs", pathlib.Path(__file__).parent / "gen_sprites.py")
TILES = ["floor", "wall", "window", "worktable", "sink", "washer", "locker", "door",
         "floor_clean", "bin_red", "bin_blue", "bin_linen", "cart", "shelf", "plant", "sign",
         "floor_decon", "floor_corridor", "floor_wood", "floor_orange", "floor_blue",
         "shutter", "elevator", "table_green", "deep_sink", "washer_pt", "locker_gray",
         "handwash", "hamper", "tv_desk", "desk", "fridge", "machine", "door_red", "mop_sink", "cart_door", "pack_shelf", "wall_top",
         # 辦公區實景（第 38 格起）
         "iv_pole", "med_device", "walker", "lamp", "corkboard", "bench_white", "water_dispenser", "steel_cabinet", "poster_flow", "poster_quality", "poster_ppe", "poster_safety", "wc_f", "wc_m", "room_sign", "bookcase", "entrance", "meeting_table", "rack_cart", "corkboard2"]
K = {k: C(v) for k, v in {
    "ink": "1d2430", "st": "a3adb4", "hi": "e3e9ec", "dk": "5f6a72", "dk2": "434c53",
    "tile": "eee6d6", "tile2": "e2d8c4", "beige": "e7dcc6", "beige2": "d6c7aa", "rail": "c79a63", "top": "2b3238",
    "green": "3f8f5a", "greenhi": "6cc28a", "blue": "2f6fb3", "bluehi": "5b98d6", "amber": "f2c14e",
    "red": "c0392b", "redhi": "e0614f", "white": "f4f6f7", "whitesh": "cfd6da", "water": "5fb6d6", "waterhi": "a6e1f0",
    "wood": "8a6a4a", "woodhi": "a8845e", "door": "b77f52", "doorred": "b8322e", "doorred2": "8e2522",
    "gown": "f0d46e", "mask": "a9dceb", "gray": "a7b0a3", "gray2": "8a9488", "black": "1b1f22"}.items()}


def prop48(name):
    im = Image.new("RGBA", (16, 48), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    st, hi, dk = K["st"], K["hi"], K["dk"]
    F = 47   # 地面那一列

    def wallface():
        d.rectangle([0, 16, 15, F], fill=K["tile"]); d.line([0, 16, 15, 16], fill=K["top"])
        for y in (21, 26, 31, 36): d.line([0, y, 15, y], fill=K["tile2"])
        d.rectangle([0, 39, 15, F], fill=K["beige2"]); d.line([0, 38, 15, 38], fill=K["rail"])
        d.line([7, 39, 7, F], fill=K["beige"]); d.line([0, F, 15, F], fill=K["ink"])

    def legs(y0, col=None):
        d.rectangle([1, y0, 2, F], fill=col or dk); d.rectangle([13, y0, 14, F], fill=col or dk)

    if name == "wall":
        wallface()
    elif name == "sign":
        wallface(); d.rectangle([2, 22, 13, 31], fill=K["amber"]); d.rectangle([2, 22, 13, 31], outline=K["ink"])
        d.line([4, 25, 11, 25], fill=K["ink"]); d.line([4, 28, 9, 28], fill=K["ink"])
    elif name in ("door", "door_red", "cart_door"):
        wallface()
        if name == "cart_door":
            d.rectangle([0, 17, 15, F], fill=st); d.line([7, 17, 7, F], fill=dk); d.line([8, 17, 8, F], fill=hi)
            d.rectangle([2, 30, 5, 31], fill=hi); d.rectangle([10, 30, 13, 31], fill=hi); d.rectangle([0, 40, 15, 41], fill=dk)
        else:
            c, c2 = (K["doorred"], K["doorred2"]) if name == "door_red" else (K["door"], K["wood"])
            d.rectangle([1, 17, 14, F], fill=K["ink"]); d.rectangle([2, 18, 13, F], fill=c)
            d.rectangle([3, 19, 12, 29], outline=c2); d.rectangle([3, 32, 12, 44], outline=c2)
            if name == "door": d.rectangle([5, 21, 10, 27], fill=K["waterhi"])
            d.point([11, 34], fill=K["amber"]); d.point([11, 35], fill=K["amber"])
    elif name == "shutter":
        wallface()
        d.rectangle([1, 19, 14, 34], fill=(166, 225, 240, 80)); d.rectangle([1, 19, 14, 34], outline=dk)
        for y in range(20, 24): d.line([2, y, 13, y], fill=st if y % 2 else hi)          # 捲起來的鐵捲門
        d.rectangle([0, 35, 15, 40], fill=st); d.rectangle([0, 35, 15, 36], fill=K["green"]); d.line([0, 40, 15, 40], fill=dk)
    elif name == "elevator":
        d.rectangle([0, 8, 15, F], fill=K["dk2"]); d.rectangle([1, 12, 14, F], fill=st)
        d.line([7, 12, 7, F], fill=dk); d.line([8, 12, 8, F], fill=hi); d.rectangle([5, 9, 10, 10], fill=K["redhi"])
        d.line([1, 12, 14, 12], fill=hi)
    elif name == "locker":                     # 著裝區：隔離衣櫃（玻璃門）
        d.rectangle([0, 11, 15, F], fill=K["blue"]); d.rectangle([1, 13, 14, 44], fill=K["bluehi"])
        d.rectangle([2, 14, 13, 26], fill=K["gown"]); d.rectangle([2, 29, 13, 42], fill=K["mask"])
        d.line([7, 11, 7, F], fill=K["ink"]); d.line([0, 11, 15, 11], fill=K["ink"])
    elif name == "locker_gray":
        d.rectangle([0, 11, 15, F], fill=K["gray"]); d.line([0, 11, 15, 11], fill=K["ink"])
        d.line([7, 11, 7, F], fill=K["gray2"])
        for y0 in (11, 23, 35): d.line([0, y0, 15, y0], fill=K["gray2"])
        for y in (14, 26, 38):
            for x in (3, 11): d.rectangle([x - 1, y, x + 1, y + 1], fill=K["white"])
    elif name == "washer_pt":
        d.rectangle([0, 9, 15, F], fill=st); d.line([0, 9, 15, 9], fill=hi)
        d.rectangle([2, 18, 13, 42], fill=K["ink"]); d.rectangle([3, 19, 12, 41], fill=dk)
        for y in (23, 28, 33, 38): d.line([4, y, 11, y], fill=hi)
        d.rectangle([3, 11, 7, 14], fill=K["white"]); d.point([12, 12], fill=K["greenhi"]); d.point([12, 14], fill=K["amber"])
    elif name in ("shelf", "pack_shelf"):
        d.rectangle([0, 10, 15, F], fill=K["dk2"])
        for y in (10, 19, 28, 37, 46): d.line([0, y, 15, y], fill=hi)
        for y in (12, 21, 30, 39):
            if name == "pack_shelf":
                d.rectangle([1, y, 6, y + 5], fill=K["green"]); d.rectangle([8, y, 14, y + 5], fill=K["greenhi"])
            else:
                d.rectangle([2, y + 1, 4, y + 5], fill=K["blue"]); d.rectangle([6, y + 2, 9, y + 5], fill=K["amber"]); d.rectangle([11, y, 13, y + 5], fill=K["white"])
    elif name == "fridge":
        d.rectangle([2, 13, 13, F], fill=hi); d.rectangle([2, 13, 13, F], outline=dk)
        d.line([2, 24, 13, 24], fill=dk); d.line([11, 16, 11, 21], fill=dk); d.line([11, 27, 11, 34], fill=dk)
    elif name == "machine":
        d.rectangle([1, 11, 14, F], fill=K["blue"]); d.rectangle([3, 14, 8, 21], fill=K["bluehi"])
        d.point([11, 15], fill=K["greenhi"]); d.point([11, 17], fill=K["amber"]); d.rectangle([6, 4, 8, 11], fill=st)
    elif name in ("table_green", "worktable"):
        d.rectangle([0, 33, 15, 39], fill=st)
        if name == "table_green": d.rectangle([1, 33, 14, 37], fill=K["green"]); d.line([1, 33, 14, 33], fill=K["greenhi"])
        else: d.line([0, 33, 15, 33], fill=hi)
        d.rectangle([0, 39, 15, 42], fill=dk); d.rectangle([3, 40, 6, 40], fill=K["amber"]); legs(43)
    elif name == "deep_sink":
        d.rectangle([0, 22, 15, 32], fill=K["tile"]); d.line([12, 18, 12, 33], fill=K["black"]); d.rectangle([10, 18, 14, 20], fill=dk)
        d.rectangle([0, 33, 15, F], fill=st); d.rectangle([2, 34, 13, 39], fill=dk); d.rectangle([3, 36, 12, 39], fill=K["water"])
        d.line([0, 33, 15, 33], fill=hi); d.rectangle([2, 42, 6, 44], fill=hi)
    elif name == "handwash":
        d.rectangle([2, 18, 13, 28], fill=K["waterhi"]); d.rectangle([2, 18, 13, 28], outline=hi)
        d.rectangle([1, 34, 14, 39], fill=K["white"]); d.ellipse([4, 34, 11, 38], fill=K["whitesh"])
        d.rectangle([7, 31, 8, 34], fill=hi); d.rectangle([6, 40, 9, F], fill=K["whitesh"])
    elif name == "mop_sink":
        d.rectangle([3, 38, 12, 44], fill=K["white"]); d.rectangle([5, 39, 10, 42], fill=K["whitesh"])
        d.rectangle([12, 22, 13, F], fill=K["wood"]); d.rectangle([1, 42, 4, F], fill=K["red"])
    elif name == "hamper":
        d.rectangle([3, 36, 12, F], fill=dk); d.rectangle([2, 34, 13, 36], fill=K["white"]); d.rectangle([4, 38, 11, 45], fill=K["gown"])
    elif name in ("bin_red", "bin_blue", "bin_linen"):
        c = {"bin_red": "red", "bin_blue": "blue", "bin_linen": "green"}[name]
        d.rectangle([3, 37, 12, F], fill=K[c]); d.rectangle([2, 35, 13, 37], fill=K[c + "hi"]); d.rectangle([5, 41, 10, 42], fill=K["white"])
    elif name == "tv_desk":
        d.rectangle([1, 18, 14, 28], fill=K["black"]); d.rectangle([2, 19, 13, 27], fill=C("2c3e50")); d.rectangle([7, 29, 8, 33], fill=K["black"])
        d.rectangle([0, 34, 15, 38], fill=K["woodhi"]); legs(39, K["wood"])
    elif name == "desk":
        d.rectangle([0, 34, 15, 38], fill=K["woodhi"]); d.line([0, 38, 15, 38], fill=K["wood"])
        d.rectangle([4, 35, 7, 36], fill=K["red"]); d.rectangle([9, 27, 13, 33], fill=K["white"]); legs(39, K["wood"])
    elif name == "cart":
        for y in (28, 36, 44): d.rectangle([1, y, 14, y + 1], fill=hi)
        d.line([1, 28, 1, 46], fill=dk); d.line([14, 28, 14, 46], fill=dk); d.rectangle([3, 31, 12, 35], fill=K["green"])
        d.point([2, F], fill=K["ink"]); d.point([13, F], fill=K["ink"])
    # ---------------- 辦公區（依實景照片）
    elif name == "iv_pole":                    # 點滴架：細桿＋上方掛鉤＋五爪輪腳
        d.rectangle([7, 6, 8, 44], fill=st); d.line([7, 6, 7, 44], fill=hi)
        d.line([3, 7, 12, 7], fill=dk); d.point([3, 8], fill=dk); d.point([12, 8], fill=dk)
        d.line([2, 45, 13, 45], fill=dk); d.point([2, F], fill=K["ink"]); d.point([13, F], fill=K["ink"]); d.point([7, F], fill=K["ink"])
    elif name == "med_device":                 # 推車上的紅橘色機器，掛黃色牌子
        d.rectangle([2, 22, 13, 31], fill=C("d9542b")); d.rectangle([3, 23, 12, 26], fill=C("ef7a45"))
        d.rectangle([4, 27, 9, 29], fill=K["white"]); d.rectangle([10, 32, 13, 37], fill=K["amber"])
        d.line([7, 32, 7, 44], fill=st); d.line([3, 44, 12, 44], fill=dk); d.point([3, F], fill=K["ink"]); d.point([12, F], fill=K["ink"])
    elif name == "walker":                     # 助行器
        d.rectangle([2, 28, 13, 29], fill=st); d.line([2, 28, 2, F], fill=st); d.line([13, 28, 13, F], fill=st)
        d.line([4, 30, 4, F], fill=dk); d.line([11, 30, 11, F], fill=dk); d.line([2, 38, 13, 38], fill=dk)
        d.rectangle([1, 27, 3, 28], fill=K["black"]); d.rectangle([12, 27, 14, 28], fill=K["black"])
    elif name == "lamp":                       # 落地照護燈（雙燈頭）
        d.line([8, 10, 8, 44], fill=K["white"]); d.line([9, 10, 9, 44], fill=K["whitesh"])
        d.ellipse([1, 8, 7, 14], fill=K["whitesh"]); d.ellipse([10, 6, 15, 12], fill=K["whitesh"])
        d.line([3, 45, 13, 45], fill=K["black"]); d.point([3, F], fill=K["ink"]); d.point([13, F], fill=K["ink"])
    elif name in ("corkboard", "corkboard2"):  # 牆上的軟木公告欄
        wallface(); d.rectangle([1, 19, 14, 34], fill=C("c79a63")); d.rectangle([1, 19, 14, 34], outline=K["wood"])
        for x, y in ((3, 21), (8, 22), (4, 27), (10, 28)): d.rectangle([x, y, x + 3, y + 4], fill=K["white"])
        if name == "corkboard2": d.rectangle([10, 21, 12, 25], fill=K["red"])
    elif name == "bench_white":                # 白色工作桌（抽屜）＋桌上器械
        d.rectangle([0, 32, 15, 34], fill=K["white"]); d.rectangle([0, 35, 15, F], fill=K["whitesh"])
        d.line([7, 35, 7, F], fill=dk); d.rectangle([2, 38, 5, 38], fill=dk); d.rectangle([10, 38, 13, 38], fill=dk)
        d.rectangle([2, 29, 7, 31], fill=st); d.rectangle([9, 30, 13, 31], fill=dk)
    elif name == "water_dispenser":            # 飲水機（不鏽鋼、紅色數字面板）
        d.rectangle([2, 10, 13, F], fill=st); d.line([2, 10, 13, 10], fill=hi); d.rectangle([3, 13, 12, 17], fill=K["black"])
        d.rectangle([4, 14, 7, 15], fill=K["redhi"]); d.rectangle([4, 24, 11, 30], fill=dk); d.rectangle([5, 31, 10, 32], fill=K["whitesh"])
    elif name == "steel_cabinet":              # 不鏽鋼櫃
        d.rectangle([0, 22, 15, F], fill=st); d.line([0, 22, 15, 22], fill=hi); d.line([7, 24, 7, F], fill=dk)
        d.rectangle([4, 30, 5, 33], fill=hi); d.rectangle([10, 30, 11, 33], fill=hi); d.rectangle([1, 24, 14, 26], fill=dk)
    elif name in ("poster_flow", "poster_quality", "poster_ppe", "poster_safety"):   # 走廊上的看板
        wallface()
        bg = {"poster_flow": C("f3e3f0"), "poster_quality": K["white"], "poster_ppe": K["white"], "poster_safety": C("dfe9f7")}[name]
        d.rectangle([0, 18, 15, 33], fill=bg); d.rectangle([0, 18, 15, 33], outline=K["dk2"]); d.line([1, 20, 14, 20], fill=K["green"])
        if name == "poster_flow":
            for x in (2, 6, 10): d.rectangle([x, 23, x + 2, 31], fill=C("8fb7e3"))
        elif name == "poster_quality":
            for x, y in ((2, 22), (7, 22), (11, 22), (2, 27), (7, 27), (11, 27)): d.rectangle([x, y, x + 2, y + 3], fill=K["green"])
        elif name == "poster_ppe":
            d.rectangle([6, 22, 9, 31], fill=K["blue"]); d.rectangle([6, 21, 9, 22], fill=C("e8b4c8")); d.rectangle([2, 24, 4, 26], fill=K["greenhi"]); d.rectangle([11, 27, 13, 29], fill=K["greenhi"])
        else:
            d.rectangle([2, 22, 13, 31], fill=C("8a7bb5")); d.line([4, 25, 11, 25], fill=K["white"]); d.line([4, 28, 9, 28], fill=K["white"])
    elif name in ("wc_f", "wc_m"):              # 洗手間門（木門＋霧玻璃＋百葉＋男女標示）
        wallface(); d.rectangle([1, 17, 14, F], fill=K["ink"]); d.rectangle([2, 18, 13, F], fill=K["door"])
        d.rectangle([3, 20, 6, 30], fill=C("9fb8c4")); d.rectangle([8, 20, 12, 23], fill=K["white"])
        d.rectangle([9, 21, 11, 22], fill=K["red"] if name == "wc_f" else K["blue"])
        for y in (36, 38, 40, 42): d.line([3, y, 12, y], fill=K["wood"])
        d.point([12, 33], fill=K["amber"])
    elif name == "room_sign":                  # 門旁的房間名牌
        wallface(); d.rectangle([2, 23, 13, 29], fill=K["white"]); d.rectangle([2, 23, 13, 29], outline=K["dk2"])
        d.line([4, 25, 11, 25], fill=K["ink"]); d.rectangle([2, 28, 13, 29], fill=K["amber"])
    elif name == "bookcase":                   # 會議室：玻璃書櫃
        d.rectangle([0, 12, 15, F], fill=C("cfc6b0")); d.rectangle([1, 14, 14, 30], fill=C("e9f2f4"))
        for y in (18, 24): d.line([1, y, 14, y], fill=C("b8ad94"))
        for x in (3, 6, 10): d.rectangle([x, 15, x + 1, 17], fill=K["blue"]); d.rectangle([x, 21, x + 1, 23], fill=K["red"])
        d.rectangle([1, 32, 14, 45], fill=C("b8ad94")); d.line([7, 32, 7, 45], fill=C("9c917a"))
    elif name == "entrance":                   # 員工出入口：雙開木門
        wallface(); d.rectangle([0, 17, 15, F], fill=K["ink"]); d.rectangle([1, 18, 7, F], fill=K["door"]); d.rectangle([8, 18, 14, F], fill=K["door"])
        d.rectangle([3, 21, 5, 28], fill=K["waterhi"]); d.rectangle([10, 21, 12, 28], fill=K["waterhi"]); d.point([6, 34], fill=K["amber"]); d.point([9, 34], fill=K["amber"])
    elif name == "meeting_table":              # 會議桌（淺木色）＋文件
        d.rectangle([0, 33, 15, 37], fill=C("d9b98c")); d.line([0, 33, 15, 33], fill=C("ecd2a8")); d.rectangle([4, 34, 8, 35], fill=K["white"])
        legs(38, K["dk2"])
    elif name == "rack_cart":                  # 不鏽鋼多層架推車
        for y in (14, 22, 30, 38): d.rectangle([1, y, 14, y + 1], fill=hi); d.line([1, y + 1, 14, y + 1], fill=dk)
        d.line([1, 12, 1, 45], fill=dk); d.line([14, 12, 14, 45], fill=dk); d.rectangle([3, 16, 12, 20], fill=st)
        d.point([1, F], fill=K["ink"]); d.point([14, F], fill=K["ink"])
    elif name == "plant":
        d.rectangle([5, 39, 10, F], fill=K["wood"]); d.ellipse([2, 23, 13, 40], fill=K["green"]); d.point([6, 28], fill=K["greenhi"]); d.point([9, 32], fill=K["greenhi"])
    else:
        return im
    if name not in ("wall", "sign", "door", "door_red", "cart_door", "shutter", "corkboard", "corkboard2", "poster_flow",
                    "poster_quality", "poster_ppe", "poster_safety", "wc_f", "wc_m", "room_sign", "entrance"):
        im = outline(im, K["ink"])
    return im


props = Image.new("RGBA", (16 * len(TILES), 48), (0, 0, 0, 0))
for i, n in enumerate(TILES):
    props.paste(prop48(n), (i * 16, 0))
props.save(OUT / "props.png")

(OUT / "atlas_index.txt").write_text(
    "tiles.png 16×16 地板層: " + ", ".join(f"{i}={n}" for i, n in enumerate(TILES)) + "\n"
    "props.png 16×48 物件層（同一索引，底部對齊格子，依 y 排前後；人≈30px≈160cm）\n"
    "player/player_ppe/senior/nurse.png: 16×32，3 欄(站、左腳、右腳) x 4 列(下、左、右、上)，約 2.3～2.5 頭身\n"
    "stand_*.png: 對話立繪 88×240（約 7.5 頭身），0=normal 1=happy 2=serious\n"
    "icons.png 32px: 工作檯物品圖示\n", encoding="utf-8")
print("v3 props ok")
