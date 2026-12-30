"""铜版第二十幅及样式房图59。双牌坊、五对画墙、尽端画面和方河东边干阶。"""
from pathlib import Path
import json


def apply(b):
    fn = Path(__file__).resolve().parents[1] / "data" / "street20.json"
    p = json.loads(fn.read_text(encoding="utf-8-sig"))
    if p["object"] != 814 or p["origin"] != [4962, 69, 648] or p["unit"] != "m041":
        raise ValueError("画街定位不符")
    for x, y, z, t in p["anchors"]:
        if b.get(x, y, z) != t:
            raise ValueError(("湖东原身位置有变", x, y, z, b.get(x, y, z), t))
    total = nonair = 0
    for x, y, z, X, Y, Z, idx in p["boxes"]:
        if not (4956 <= x <= X <= 5077 and 66 <= y <= Y <= 93 and 602 <= z <= Z <= 694):
            raise ValueError(("湖东线法画越界", x, y, z, X, Y, Z))
        if y < 68 and (X > 4961 or z < 635 or Z > 661):
            raise ValueError("低层只能在方河东岸阶石内")
        n = (X - x + 1) * (Y - y + 1) * (Z - z + 1)
        total += n
        if p["palette"][idx] != "air":
            nonair += n
        if y <= 69:
            for a in range(x, X + 1):
                for c in range(z, Z + 1):
                    for h in range(y, min(Y, 69) + 1):
                        original = b.get(a, h, c)
                        if isinstance(original, str) and original.startswith("water"):
                            raise ValueError(("保持方河水位", a, h, c))
    if (total, nonair, len(p["walls"])) != (23546, 17412, 10):
        raise ValueError("线法画清单有变")
    for x, y, z, X, Y, Z, idx in p["boxes"]:
        b.fill(x, y, z, X, Y, Z, p["palette"][idx])
    for z0 in (614, 682):
        for x in range(4978, 4987):
            for u in range(-2, 3):
                for y in range(69, 80):
                    if b.get(x, y, z0 + u) not in (None, "air"):
                        raise ValueError(("牌坊通道有阻", x, y, z0 + u))
    for side, number, depth, inner, width, thick in p["walls"]:
        for i in range(width):
            for j in range(thick):
                if b.get(4962 + depth + j, 69, 648 + side * (inner + i)) in (None, "air"):
                    raise ValueError(("画墙缺格", side, number, i, j))
    for x in range(4964, 5075):
        for z in range(645, 652):
            for y in range(69, 72):
                if b.get(x, y, z) not in (None, "air"):
                    raise ValueError(("画街中路有阻", x, y, z))
