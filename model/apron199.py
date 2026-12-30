"""R199 旧桥址北侧石岸。按 studyP 格号在整合末段敷设，不向湖床扩岸。"""

# 南临旧桩的乱石岸保留高低。四个半石只消解山嘴两侧的整格落差。
# 东肩在原岸的内列折一下，以共面接两侧石脚，不削过水列。
_PATCH = (
    (1166, 67, 1666, 9, 20940),
    (1166, 68, 1666, 0, 13998),
    (1166, 67, 1670, 0, 13998),
    (1171, 67, 1665, 9, 6),
    (1171, 68, 1665, 0, 13998),
    (1171, 67, 1669, 0, 13998),
    (1166, 65, 1672, 10, 1),
    (1167, 65, 1672, 10, 20940),
    (1168, 65, 1672, 10, 6),
    (1169, 65, 1672, 10, 1),
    (1198, 65, 1668, 10, 6),
    (1198, 66, 1668, 10, 20940),
    (1198, 67, 1668, 9, 11084),
    (1249, 65, 1668, 10, 1),
    (1249, 66, 1668, 10, 6),
    (1249, 65, 1669, 10, 6),
    (1249, 66, 1669, 10, 1),
    (1249, 67, 1669, 9, 11084),
)


def apply(A, low, ox=0, oz=0):
    if not (ox <= 1166 and oz <= 1665 and ox + A.shape[2] > 1250
            and oz + A.shape[0] > 1673 and low <= 64 and low + A.shape[1] > 70):
        raise ValueError('R199 石岸裁框不足')

    def get(x, y, z):
        return int(A[z - oz, y - low, x - ox])

    todo = []
    for x, y, z, old, new in _PATCH:
        now = get(x, y, z)
        if now == new:
            continue
        if now != old or get(x, 65, z) == 80 or get(x, y - 1, z) in (0, 80):
            raise ValueError(('R199 岸脚有异', x, y, z, now))
        if old == 0 and any(get(x, j, z) for j in (y + 1, y + 2)):
            raise ValueError(('R199 贴岸净空有异', x, z))
        todo.append((x, y, z, new))
    for x, z in [(1169, 1673), (1198, 1669), (1248, 1669)]:
        if get(x, 65, z) != 80:
            raise ValueError(('R199 近水有异', x, z))
    for x, y, z, new in todo:
        A[z - oz, y - low, x - ox] = new
    return len(todo)
