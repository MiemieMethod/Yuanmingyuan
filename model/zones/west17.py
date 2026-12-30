"""第十七图西门。须在 hill(b) 修建门墙、涡卷及盘道后落位。"""
import json
from pathlib import Path

PLAN = Path(__file__).resolve().parents[1] / "data" / "west17.json"


def apply(b):
    p = json.loads(PLAN.read_text(encoding="utf-8-sig"))
    if p["object"] != 807 or p["origin"] != [4358, 69, 648] or p["unit"] != "m039":
        raise ValueError("线法山西门基点不符")
    for x, y, z, t in p["anchors"]:
        if b.get(x, y, z) != t:
            raise ValueError(("线法山西门旧墙位置有变", x, y, z, b.get(x, y, z), t))
    total = nonair = 0
    for x, y, z, X, Y, Z, i in p["boxes"]:
        if not (4298 <= x <= X <= 4362 and 68 <= y <= Y <= 94 and 589 <= z <= Z <= 707):
            raise ValueError("线法山西门越界")
        volume = (X - x + 1) * (Y - y + 1) * (Z - z + 1)
        total += volume
        if p["palette"][i] != "air":
            nonair += volume
    if (total, nonair, len(p["trees"])) != (10952, 7676, 50):
        raise ValueError("线法山西门清单长度异常")
    for x, y, z, X, Y, Z, i in p["boxes"]:
        b.fill(x, y, z, X, Y, Z, p["palette"][i])
    for u in (-12, -11, -10, *range(-3, 4), 10, 11, 12):
        for x in range(4356, 4362):
            for y in range(69, 77):
                if b.get(x, y, 648 + u) not in (None, "air"):
                    raise ValueError(("线法山西门门洞受阻", x, y, 648 + u))
