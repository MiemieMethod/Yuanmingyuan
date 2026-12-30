"""R200 慈云普护前殿。图咏以扇窗、山墙、藤格相对定石，样1203只校石带。"""

# 北往南，各柱从下到上。小写 h 仅作露出半格的卧石，不转作台阶。
_STONES = (
    # 台沿下短卧石。中央五格明阶与架内原路不动。
    (1606, 1367, ("h", "a", "t", "h")),
    (1607, 1368, ("h", "h")),
    # 扇窗南，东斜格外。瘦峰、矮峰间下凹，东肩错出。
    (1614, 1377, ("h", "ta", "s")),
    (1615, 1376, ("a", "st", "tash", "ta", "h")),
    (1616, 1375, ("h", "sth", "m", "ats", "sh", "t")),
    (1617, 1375, ("a", "mt", "h", "a", "t", "h")),
    (1618, 1376, ("h", "a", "", "", "m", "h")),
)
_PALETTE = {"a": "andesite", "m": "mossy_cobblestone", "s": "stone",
            "t": "tuff", "h": "andesite_slab[type=bottom,waterlogged=false]"}


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 1367 and ox + A.shape[2] > 1381 and
            oz <= 1606 and oz + A.shape[0] > 1619 and
            low <= 68 and low + A.shape[1] > 72):
        raise ValueError("R200 缺慈云前院局部实格")
    todo = {}

    def put(x, y, z, old, state):
        key = (z - oz, y - low, x - ox)
        v = int(A[key])
        if v == sid(state):
            return
        if v != sid(old) or key in todo:
            raise ValueError(("R200 原位有异", x, y, z, v, old))
        todo[key] = sid(state)

    turf = "grass_block[snowy=false]"
    for z, start, row in _STONES:
        for x, stack in enumerate(row, start):
            if not stack:
                continue
            put(x, 68, z, turf, "tuff" if stack[0] != "t" else "andesite")
            for dy, ch in enumerate(stack):
                put(x, 69+dy, z, "air", _PALETTE[ch])

    # 既有花丛向立石脚下疏接，株数、品种和盛花时相均为推拟。
    for x, z in ((1375, 1618), (1379, 1619)):
        if int(A[z-oz, 68-low, x-ox]) != sid(turf):
            raise ValueError(("R200 花根有异", x, z))
        put(x, 69, z, "air", "peony[half=lower]")
        put(x, 70, z, "air", "peony[half=upper]")
    for key, state in todo.items():
        A[key] = state
    return len(todo)
