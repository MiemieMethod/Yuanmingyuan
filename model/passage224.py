"""濂溪乐处。给宝莲航南接廊原木台补桩并补齐东阶边脚，不改石舫与桥。"""
TITLE224 = '宝莲航'
CASES224 = (('west', TITLE224, 1092, 950),)
OLD224 = ((1090, 937), (1090, 944), (1090, 951), (1090, 958))
NEW224 = ((1094, 937), (1094, 944), (1094, 951), (1094, 958),
          (1090, 964), (1094, 964))
# 旧桩单排。按原纵距对下另一排，岸端余六格补一对。
# 图示廊位、舫位有据，桩数、余距和材质仅为构造推拟。
DELTA224 = tuple((x, y, z, 80 if y == 65 else 0, 163)
                 for x, z in NEW224 for y in (65, 66, 67)) + ((1096, 67, 962, 9, 10), (1096, 68, 962, 0, 6))

def apply(A, LOW, X=0, Z=0):
    def key(x, y, z):
        q = z-Z, y-LOW, x-X
        if not all(0 <= i < n for i, n in zip(q, A.shape)):
            raise ValueError(('R224越界', x, y, z))
        return q

    def require(x, y, z, v):
        if int(A[key(x, y, z)]) != v:
            raise ValueError(('R224邻接已变', x, y, z))

    for x, z in OLD224:
        for y in (65, 66, 67):
            require(x, y, z, 163)
    for x, z in OLD224 + NEW224:
        require(x, 68, z, 11165 if z == 937 else 21)
    for (x, z), b in zip(NEW224, (118, 5798, 112, 5798, 5798, 112)):
        require(x, 64, z, b)
    for z in range(937, 965):
        for x in (1091, 1092, 1093):
            require(x, 65, z, 80)
            require(x, 66, z, 0)
            require(x, 67, z, 0)
    require(1095, 69, 962, 7160)
    require(1096, 68, 963, 6)
    require(1097, 68, 962, 118)
    for y in (69, 70, 71):
        require(1096, y, 962, 0)
    todo = []
    for x, y, z, b, v in DELTA224:
        i = key(x, y, z)
        a = int(A[i])
        if a == b:
            todo.append((i, v))
        elif a != v:
            raise ValueError(('R224前态改变', x, y, z, a, b))
    if todo and len(todo) != len(DELTA224):
        raise ValueError('R224不接受混合前态')
    for i, v in todo:
        A[i] = v
    return len(todo)
