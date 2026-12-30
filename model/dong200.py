"""武陵春色洞南池。只收西屋东北、北轩西侧三道草坎，保留原岸与洞上蹬道。"""


def cases():
    return [('west', '洞南池西小屋', 906, 1453)]


def blocks():
    # 样 026-001 池西屋北端与北轩之间的折石，贴原有三层坡。
    # 每列自原表土向上读，东肩留土，西南尾渐低，不压树，不把石脚接到屋墙。
    letters = dict(a=6, t=20940, m=22388, c=2353, s=1, h=13998)
    for z, start, line in (
        (1444, 912, ('ah', 't', 'c')),
        (1445, 911, ('c', 'sa', 'th')),
        (1446, 910, ('ah', 'at', 'csh', 'm')),
        (1447, 909, ('t', 'ca', 'tsm', 'at', 'ah')),
        (1448, 909, ('sh', 'at', 'stc', 'sh')),
        (1449, 908, ('a', 'tc', 'asa', 'tah', 'c')),
        (1450, 907, ('ch', 'tsa', 'atc', 'stah', 'sa')),
        (1451, 906, ('a', 'ts', 'atc', 'tsm', 'ca', 't')),
        (1452, 906, ('ah', 'ca', 'tsh', 'at', 'c')),
        (1453, 907, ('a', 'th', 's', 'ah')),
    ):
        for j, stack in enumerate(line):
            x = start+j
            y = 68 + (x >= 909) + (x >= 911) + (x >= 913)
            for k, letter in enumerate(stack):
                yield x, y+k, z, 0 if k else 9, letters[letter]

    # 转折以下的碎石嵌在露土中，外侧随坡收低，保留几处原草面。
    for z, x, layer in ((1454, 909, 'acsh'), (1455, 910, 'ch'), (1456, 911, 'ac'), (1457, 913, 'a')):
        for j, c in enumerate(layer):
            y = 69 + (x+j >= 911) + (x+j >= 913)
            yield x+j, y, z, 9, 20940 if c == 'h' else letters[c]
            if c == 'h':
                yield x+j, y+1, z, 0, 13998

    # 不作砌筑长阶。石尾转向既有水榭阶前，三处半高露石的落步位置为游览推拟。
    for x, y, z in ((908, 68, 1454), (910, 69, 1456), (912, 70, 1457)):
        yield x, y, z, 9, 20940
        yield x, y+1, z, 0, 13998


def apply(A, low, ox=0, oz=0):
    if ox > 906 or oz > 1444 or low > 68 or ox+A.shape[2] <= 914 or oz+A.shape[0] <= 1457 or low+A.shape[1] <= 72:
        raise ValueError('dong200 bounds')
    pending = {}
    for x, y, z, old, new in blocks():
        key = z-oz, y-low, x-ox
        actual = int(A[key])
        if actual == new:
            continue
        if actual != old or key in pending:
            raise ValueError(('dong200 conflict', x, y, z, actual, old))
        pending[key] = new
    for key, value in pending.items():
        A[key] = value
    return len(pending)
