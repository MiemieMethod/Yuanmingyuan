"""R199 样011-3排房西外折石。平地收口，角部短线只示低脚，不据后图穿门或起屋。"""

# 从北往南，逐排给最西 X。石面从下往上。空位为原生花草或夹路。
_EDGE = (
    (1347, ("a",)),                          # 2176
    (1345, ("m", "ta", "s")),
    (1345, ("ta", "sta", "t")),
    (1344, ("a", "st", "ta", "at")),
    (1344, ("m", "ta", "s")),
    (1345, ("st", "a")),
    (1345, ("t", "as", "m")),
    (1346, ("st", "a")),
    (1345, ("t", "stm", "a")),
    (1344, ("m", "st", "ta")),              # 2185
    (1344, ("a", "st")),
    (1344, ("t", "a", "m")),
    (1345, ("a", "t")),
    (1345, ("st", "as")),
    (1345, ("a", "sta", "t")),
    (1344, ("t", "sm", "ta")),
    (1344, ("m", "at", "s")),
    (1344, ("at", "ts", "", "a")),
    (1344, ("t", "asm", "st", "ta")),
    (1344, ("m", "st", "tsa", "am")),     # 2195
    (1344, ("a", "ts", "sa", "t")),
    (1344, ("m", "", "ta", "st")),
    (1344, ("a", "mt", "tsa", "", "t")),  # 2198  下转低肩
    (1345, ("t", "st", "a", "tm", "a")),
    (1347, ("m", "ta", "as", "t", "m", "a")),
)
_MATERIAL = {"a": "andesite", "m": "mossy_cobblestone", "t": "tuff", "s": "stone"}


def apply(A, low, ox=0, oz=0, sid=None):
    if sid is None:
        from blockstates import sid
    if not (ox <= 1344 and ox + A.shape[2] > 1352 and
            oz <= 2176 and oz + A.shape[0] > 2200 and
            low <= 67 and low + A.shape[1] > 71):
        raise ValueError("R199 西石不在完整窗口")
    todo = {}

    def put(x, y, z, old, state):
        key = (z - oz, y - low, x - ox)
        v = int(A[key])
        if v == sid(state):
            return
        if v != sid(old) or key in todo:
            raise ValueError(("R199 原位有异", x, y, z, v, old))
        todo[key] = sid(state)

    turf = "grass_block[snowy=false]"
    # 沿现有干坡顺落一格。完整土基只压低面石，不往水下扎柱。
    for z, (start, row) in enumerate(_EDGE, 2176):
        for x, stack in enumerate(row, start):
            if not stack:
                continue
            y = 69 - int(z >= 2198 and x < 1348 + z - 2198)
            put(x, y-1, z, turf, "tuff" if stack[0] != "t" else "andesite")
            for dy, ch in enumerate(stack):
                put(x, y+dy, z, "air", _MATERIAL[ch])

    # 北划与夹道同坪。南端短回笔取半高，不堵通向西首小院的口。
    for x in range(1348, 1351):
        put(x, 68, 2179, turf, "andesite")
        for z in (2193, 2196):
            put(x, 68, z, turf, "andesite")
            put(x, 69, z, "air", "andesite_slab[type=bottom,waterlogged=false]")
    for key, state in todo.items():
        A[key] = state
    return len(todo)
