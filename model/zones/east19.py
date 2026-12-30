"""铜版第十九幅。西面向方河观察，沿用两座六角亭的位置和各自开门方向。"""
from pathlib import Path
import json


def apply(b):
    fn = Path(__file__).resolve().parents[1] / "data" / "east19.json"
    p = json.loads(fn.read_text(encoding="utf-8-sig"))
    if p["object"] != 808 or p["origin"] != [4602, 69, 648] or p["unit"] != "m039":
        raise ValueError("螺蛳牌楼位置不符")
    for x, y, z, t in p["anchors"]:
        if b.get(x, y, z) != t:
            raise ValueError(("东门原身位置有变", x, y, z, b.get(x, y, z), t))
    total = nonair = 0
    for x, y, z, X, Y, Z, idx in p["boxes"]:
        if not (4560 <= x <= X <= 4629 and 68 <= y <= Y <= 94 and 600 <= z <= Z <= 696):
            raise ValueError("螺蛳牌楼与池石越界")
        n = (X - x + 1) * (Y - y + 1) * (Z - z + 1)
        total += n
        if p["palette"][idx] != "air":
            nonair += n
        if y <= 69:
            for u in range(x, X + 1):
                for v in range(z, Z + 1):
                    original = b.get(u, 68, v)
                    if isinstance(original, str) and original.startswith("water"):
                        raise ValueError(("保持原池水位", u, v))
    if (total, nonair, len(p["trees"])) != (24670, 16901, 24):
        raise ValueError("螺蛳牌楼清单有变")
    for x, y, z, X, Y, Z, idx in p["boxes"]:
        b.fill(x, y, z, X, Y, Z, p["palette"][idx])
    for k in (-1, 1):
        for u, v in ((0, 0), (3 * k, 5), (-3 * k, -5), (5 * k, 0), (9 * k, 0)):
            for y in range(69, 75):
                if b.get(4602 - v, y, 648 + k * 12 + u) not in (None, "air"):
                    raise ValueError(("东门六角亭出口有阻", k, u, v, y))
    for u in range(-3, 4):
        for v in range(-4, 5):
            for y in range(69, 77):
                if b.get(4602 - v, y, 648 + u) not in (None, "air"):
                    raise ValueError(("螺蛳牌楼中券受阻", u, v, y))
