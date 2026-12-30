"""西洋楼第十八幅，用相同清单覆盖原亭与西侧夹道，保留既有盘道。"""
from pathlib import Path
import json


def apply(b):
    fn = Path(__file__).resolve().parents[1] / "data" / "summit18.json"
    p = json.loads(fn.read_text(encoding="utf-8-sig"))
    if p["object"] != 806 or p["origin"] != [4476, 92, 648] or p["unit"] != "m039":
        raise ValueError("线法山亭心不符")
    for x, y, z, t in p["anchors"]:
        if b.get(x, y, z) != t:
            raise ValueError(("线法山旧亭或路面有变", x, y, z, b.get(x, y, z), t))
    total = nonair = 0
    for x, y, z, X, Y, Z, idx in p["boxes"]:
        if not (4364 <= x <= X <= 4488 and 68 <= y <= Y <= 125 and 595 <= z <= Z <= 701):
            raise ValueError("线法山亭及树阵越界")
        n = (X - x + 1) * (Y - y + 1) * (Z - z + 1)
        total += n
        if p["palette"][idx] != "air":
            nonair += n
    if (total, nonair, len(p["trees"])) != (19207, 10810, 58):
        raise ValueError("线法山八角亭与夹道清单有变")
    for x, y, z, X, Y, Z, idx in p["boxes"]:
        b.fill(x, y, z, X, Y, Z, p["palette"][idx])
    for x, y, z, dh in p["trees"]:
        if b.get(x, y, z) != "spruce_log":
            raise ValueError(("复核线法山树木", x, y, z))
        if y > 69 and b.get(x, y - 1, z) in (None, "air", "water[level=0]"):
            raise ValueError(("复核线法山树脚", x, y, z))
    for u in range(-2, 3):
        for v in range(-10, 11):
            for y in range(92, 97):
                for x, z in ((4476 + u, 648 + v), (4476 + v, 648 + u)):
                    if b.get(x, y, z) not in (None, "air"):
                        raise ValueError(("线法山八角亭中路受阻", x, y, z))
