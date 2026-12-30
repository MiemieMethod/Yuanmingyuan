"""长春园西南隅小院西山脚。studyL 后接，地面等高复草，不改廊阶与墙。"""

# Z1956..1964 每行自所列 X 至 X3442。旧材按 studyL 实格次序核对。
_ROWS = (
    (3440, (6, 6, 6538)),
    (3438, (11165, 6, 6, 6, 11165)),
    (3437, (6, 7, 6, 11165, 6538, 6)),
    (3437, (11165, 11165, 1, 7, 1, 11165)),
    (3436, (6538, 1, 6, 1, 6, 11165, 6)),
    (3437, (11165, 6, 1, 11165, 6, 11165)),
    (3437, (6, 6, 6538, 6, 11165, 11165)),
    (3438, (11165, 1, 6, 11165, 1)),
    (3440, (6, 6, 6)),
)
PATCH = tuple((x, 68, z, old, 9)
              for z, (start, row) in enumerate(_ROWS, 1956)
              for x, old in enumerate(row, start))


def apply(A, low, ox=0, oz=0):
    """A[z-oz, y-low, x-ox]。先检查全片再落格。返回 47 或已合入时的 0。"""
    if not (ox <= 3436 and ox + A.shape[2] > 3442
            and oz <= 1956 and oz + A.shape[0] > 1964
            and low <= 66 and low + A.shape[1] > 71):
        raise ValueError("R164 缺西廊外完整复核区")

    def get(x, y, z):
        return int(A[z-oz, y-low, x-ox])

    for x, y, z, _, _ in PATCH:
        if (get(x, 66, z), get(x, 67, z)) != (10, 10):
            raise ValueError(("R164 土基有异", x, z))
        if any(get(x, h, z) for h in range(69, 72)):
            raise ValueError(("R164 草肩净空有异", x, z))
    now = tuple(get(x, y, z) for x, y, z, _, _ in PATCH)
    if now == tuple(p[4] for p in PATCH):
        return 0
    if now != tuple(p[3] for p in PATCH):
        raise ValueError("R164 材料或版本不同，勿覆盖混合面")
    for x, y, z, _, new in PATCH:
        A[z-oz, y-low, x-ox] = new
    return len(PATCH)
