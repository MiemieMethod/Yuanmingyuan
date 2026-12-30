"""R199 · 船池北弧。只在 lay62 末段写入，实格行由 layout.make 与 emit.py 生成。
样1370、1196、1203及书00005462只定缓弧与转角，半踏、泥石、植被按旧落点推拟。
西北退方土，中央首水至 Z485，东北从两层浅水收脚。南界 Z495，桩和泊舟均不动。
"""

PANES = [('north', '大船坞船池', x, 489) for x in (2618,2649,2680,2711,2742)]
STATE = {
    'A': 'air',
    'B': 'stone',
    'C': 'andesite',
    'D': 'polished_andesite',
    'E': 'grass_block[snowy=false]',
    'F': 'dirt',
    'G': 'coarse_dirt',
    'H': 'cobblestone',
    'I': 'water[level=0]',
    'J': 'sand',
    'K': 'gravel',
    'L': 'grass',
    'M': 'fern',
    'N': 'dandelion',
    'O': 'white_tulip',
    'P': 'mossy_cobblestone',
    'Q': 'clay',
    'R': 'sugar_cane[age=0]',
    'S': 'andesite_slab[type=bottom,waterlogged=false]',
    'T': 'tuff',
    'U': 'moss_block',
}

# 各行依次为起 X、Y、Z、连续改前、连续改后。点号不校验不写入。
ROWS = [
    (2648, 67, 483, "G", "E"),
    (2709, 67, 483, "C", "G"),
    (2616, 68, 483, "A", "M"),
    (2648, 68, 483, "A", "L"),
    (2678, 68, 483, "A", "M"),
    (2649, 66, 484, "FFFFFFFFFFFFFFFFFFFFFFFFFFFFFF", "EEEEEKCEEEEEKCEEEEEKCUEEEEKCEE"),
    (2626, 67, 484, "E", "C"),
    (2647, 67, 484, "EEEEEEEEEEEEEEGGEEEEEEGUEEEEEEEEEEE", "GSAAAAAAAAAAAAAAAAAAAAAAAAAAAAAASGC"),
    (2650, 64, 485, "FFF..F.FFF.FFFFFFF.FF.FFF.FFF", "CBK..K.QBQ.CKJQBQK.KJ.BTK.KCK"),
    (2631, 65, 485, "F", "G"),
    (2646, 65, 485, "FF.FFFFFFFFFFFFFFFFFFFFFFFFFFFFFF", "GG.IIIIIIIIIIIIIIIIIIIIIIIIIIIIII"),
    (2631, 66, 485, "E", "R"),
    (2642, 66, 485, "G...EE.ECEEEEEGEGUECEUEUUEEEGEETUEECK", "E...RR.AAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"),
    (2616, 67, 485, "M", "A"),
    (2626, 67, 485, "A...AA.......A..A....AA", "S...NR.......M..O....RL"),
    (2687, 67, 485, "A", "L"),
    (2714, 67, 485, "E", "G"),
    (2647, 68, 485, "A", "R"),
    (2627, 64, 486, "FFF..F.FFF..F.FFF..FFFFFF.FF.FFF.FF.FFF.FF.FFFF.F.FFFF.FFFFFF.FF.F", "QQK..J.QBK..K.QBQ..CJQTQK.KC.BQK.KJ.QQK.TJ.QBKK.K.QBKK.KJQBQK.KK.B"),
    (2620, 65, 486, "F......FFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF", "G......IIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII"),
    (2614, 66, 486, "E....KE......EEEEEEEUEEEEEEEEEEECEETEEEECEEEUEEEEEEEETEEEUEKEEEUEKKEEEEGGEEEKUE........K", "G....ER......AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA........E"),
    (2616, 67, 486, "A..AA", "L..LR"),
    (2639, 67, 486, "M........L", "A........A"),
    (2701, 67, 486, "A", "L"),
    (2620, 68, 486, "A", "R"),
    (2613, 64, 487, "FF.F.FFF..F.FFF.FFFFFFF.FFFFFF.FF.FFF..F.FFF..F.FFF..FFFFFF.FF.FFF.FF.FFF..FFFFF..FFFFF..FFFFFF", "KC.J.QBK..K.QBQ.CKJQBQK.KJKBQK.CJ.QQK..J.TTK..K.QBQ..KJQBKK.KJ.BQK.KJ.KQK..JKCBK..CKQBQ..KKQBQK"),
    (2613, 65, 487, "FFFFFFFGFFFFFFFFFFGFFFFFFFFFFFFFFGGFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFF", "IIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIIII"),
    (2606, 66, 487, "E......ECEEEEEREEEEEEEUCERGEEEUEEKEGEECERREUEEEETTUEEEUEEEEEEUGGKEGEEEEEEEEEEKEEEEEKCEEEECKEEEEEUKEEEE", "K......AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"),
    (2616, 67, 487, "L..LR", "A..AA"),
    (2630, 67, 487, "NR", "AA"),
    (2642, 67, 487, "O....RL", "A....AA"),
    (2678, 67, 487, "M........L", "A........A"),
    (2701, 67, 487, "L", "A"),
    (2715, 67, 487, "E...E.A", "S...S.S"),
    (2620, 68, 487, "R", "A"),
    (2647, 68, 487, "R", "A"),
    (2607, 65, 488, "F", "Q"),
    (2724, 65, 488, "IIIIIIIII", "TCBFFFFFF"),
    (2606, 66, 488, "E", "T"),
    (2724, 66, 488, "AAAAAAAAA", "PTKUECEUE"),
    (2604, 67, 488, "EA", "CS"),
    (2727, 64, 489, "IIIII", "BBBQQ"),
    (2606, 65, 489, "FF", "TI"),
    (2727, 65, 489, "IIIIII", "BHTFFF"),
    (2607, 66, 489, "E", "A"),
    (2727, 66, 489, "AAAAAA", "BPTEUE"),
    (2603, 67, 489, "E", "G"),
    (2606, 64, 490, "FF", "QB"),
    (2730, 64, 490, "II", "BQ"),
    (2605, 65, 490, "FFF", "BII"),
    (2730, 65, 490, "III", "TFF"),
    (2605, 66, 490, "FEE", "TAA"),
    (2730, 66, 490, "AAA", "CUE"),
    (2732, 67, 490, "AE", "ST"),
    (2603, 68, 490, "A", "S"),
    (2606, 64, 491, "FF", "QK"),
    (2731, 64, 491, "I", "B"),
    (2605, 65, 491, "FFF", "CII"),
    (2731, 65, 491, "II", "TF"),
    (2605, 66, 491, "FEE", "UAA"),
    (2731, 66, 491, "AA", "PE"),
    (2605, 67, 491, "U", "A"),
    (2603, 68, 491, "E", "G"),
    (2733, 68, 491, "A", "S"),
    (2605, 64, 492, "F.F", "K.K"),
    (2604, 65, 492, "FFFF", "BIII"),
    (2732, 65, 492, "IF", "TB"),
    (2604, 66, 492, "FFFK", "CAAA"),
    (2732, 66, 492, "AF", "KT"),
    (2604, 67, 492, "FEE", "TAA"),
    (2733, 67, 492, "F", "B"),
    (2603, 68, 492, "E", "C"),
    (2733, 68, 492, "E", "C"),
    (2606, 64, 493, "FF", "KJ"),
    (2604, 65, 493, "FFFF", "TIII"),
    (2604, 66, 493, "FFFE", "BAAA"),
    (2604, 67, 493, "FEE", "CAA"),
    (2604, 68, 493, "E", "S"),
    (2605, 64, 494, "F.F", "J.Q"),
    (2604, 65, 494, "FFFF", "TIII"),
    (2604, 66, 494, "FFFG", "HAAA"),
    (2604, 67, 494, "FEU", "BAA"),
    (2604, 68, 494, "E", "A"),
    (2605, 64, 495, "FFF", "QBQ"),
    (2604, 65, 495, "FFFF", "IIII"),
    (2604, 66, 495, "FFEE", "AAAA"),
    (2604, 67, 495, "EE", "AA"),
]


def plan():
    cells = {}
    for x,y,z,before,after in ROWS:
        assert len(before)==len(after)
        for j,(b,a) in enumerate(zip(before,after)):
            if b==a=='.':
                continue
            key=x+j,y,z
            assert key not in cells and b!=a
            cells[key]=STATE[b],STATE[a]
    return cells


def apply(A, low, book=None, ox=0, oz=0, *, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    changes=[]
    for (x,y,z),(expected,material) in plan().items():
        old=int(A[z-oz,y-low,x-ox])
        new=int(resolve(material))
        if old==new:
            continue
        if old!=resolve(expected):
            raise ValueError(('大船坞船池北岸原态不符',x,y,z,old,expected))
        changes.append([x,y,z,old,new])
    for x,y,z,_,new in changes:
        A[z-oz,y-low,x-ox]=new
    if book is not None:
        book.extend(changes)
    return len(changes)
