"""绮春园东南，服务院北夹路东头的东西向短跨。studyP，后置一次。"""
from hashlib import sha256
from struct import pack

NAME = "宫门外夹路东沟短桥"
CENTER = (4332, 3336)
BEFORE = "1707eb90494ceb2e196be8dbb44adb00d6120861173285ad69f2fbb9d185ac0b"
AFTER = "3e1f7da20119b9839336181268011279329dac3b7e9ee479f630a746f6950947"
BRICK, STONE, CUT, HALF, ROCK = 6538, 6, 7, 11126, 13998


def signature(at):
    b = bytearray()
    for z in range(3330, 3341):
        for y in range(63, 73):
            for x in range(4286, 4356):
                b.extend(pack('<H', at(x, y, z)))
    return sha256(b).hexdigest()


def profile(at):
    cx, cz = CENTER
    dst = {}
    for dz in range(-4, 5):
        z = cz+dz
        wet = [x for x in range(4311, 4354) if at(x, 65, z) == 80]
        left, right = wet[0], wet[-1]
        if wet != list(range(left, right+1)) or not 20 <= len(wet) <= 22:
            raise ValueError(('R198 东沟变动',z))
        for x in range(4311, 4354):
            d, rim = abs(x-cx), abs(dz)
            # 由湿边入岸的格数。边石在干地略展，末梢收为三格。
            t = max(left-x, x-right)
            if rim == 4 and not 2 <= t <= 5:
                continue
            if (d > 18 and rim > 2) or (d > 19 and rim > 1):
                continue
            if t > 0:
                if at(x,66,z) in (0,80):
                    raise ValueError(('R198 悬肩',x,z))
                if at(x,66,z) == 9:
                    dst[x,66,z] = 10
                if t <= 4 or at(x,67,z) in (0,9):
                    dst[x,67,z] = BRICK if t <= 3 else 10
                dst[x,68,z] = BRICK if t == 1 or rim == 4 else CUT if (d+dz)%4 else STONE
                if rim == 4:
                    dst[x,69,z] = HALF
                    continue
            else:
                if t >= -1 and d >= 9:
                    dst[x,67,z] = BRICK if rim == 3 else STONE
                if d >= 9:
                    dst[x,68,z] = BRICK if rim == 3 else CUT
            # 航迹上方留四格。上下两层搭接两格，矮缘跟随半级。
            if 8 <= d <= 10:
                dst[x,69,z] = BRICK if rim == 3 else STONE if d >= 10 else CUT
            if d <= 8:
                dst[x,70,z] = BRICK if rim == 3 else CUT
            if d in (9, 11):
                dst[x,70 if d == 9 else 69,z] = BRICK if rim == 3 else HALF
            if rim == 3:
                if d <= 8:
                    dst[x,71,z] = HALF
                elif d == 10:
                    dst[x,70,z] = HALF
                elif 12 <= d <= 16:
                    dst[x,69,z] = HALF
    # 夹路东端原有两侧整级，坡底不填平。
    for x,z in ((4287,3331),(4299,3331)):
        dst[x,68,z] = ROCK
    return dst


def apply(A, LOW, *, ox=0, oz=0):
    def at(x,y,z):
        k = z-oz, y-LOW, x-ox
        if any(i < 0 or i >= n for i,n in zip(k,A.shape)):
            raise IndexError(('R198 范围',x,y,z))
        return int(A[k])
    sig = signature(at)
    if sig == AFTER:
        return 0
    if sig != BEFORE:
        raise ValueError(('R198 东沟或两岸已有变更',sig))
    edits = {p:v for p,v in profile(at).items() if at(*p) != v}
    if signature(lambda x,y,z: edits.get((x,y,z),at(x,y,z))) != AFTER:
        raise ValueError('R198 断面不一致')
    for (x,y,z),v in edits.items():
        A[z-oz,y-LOW,x-ox] = v
    return len(edits)
