"""R155 绿油门南折角至茜园门。仅在冻结成品层处理一次，不改分区或生成次序。"""
import hashlib
import struct
from collections import Counter

# 基于 studyK。墙线中八个错一格处有两列墙心。两头借用原转角和茜园门西山。
_TURNS=(3435,3501,3567,3623,3671,3718,3766,3839)
_BEFORE='11e2aea0dcc48e4669659e6eaf0fb4c1cad3cf56ebb4bebabfe9562e7daba267'
_AFTER='e6aaed5f558f7e7dce278dcbacd9203b318835ee68c03d80f87d0f1fc931c1ca'


def target():
    out={}
    def setv(x,y,z,v,why):
        p=x,y,z
        if p in out:
            raise ValueError(('重复坐标',p))
        out[p]=v,why

    # 只取 PAIRS66 附加的一道墙和本墙两檐。Y67 原垫层埋藏不扰。
    spine=set()
    z=2048
    for x in range(3404,3888):
        spine.add((x,z))
        if x in _TURNS:
            z+=1
            spine.add((x,z))
    rim={(x+i,z+j) for x,z in spine for i,j in ((-1,0),(1,0),(0,1),(0,-1))}
    rim-=spine|{(3403,2048),(3888,2056),(3887,2055),(3887,2057)}
    if (len(spine),len(rim))!=(492,966):
        raise ValueError('附加墙线有误')
    for x,z in sorted(spine):
        setv(x,68,z,9,'墙下复土')
        for y in range(69,77):
            # 恢复被原墙吃掉的两格瓦边，竖墙和原灰垣的瓦口不动。
            edge={(3404,75,2048):23358,(3887,74,2056):23356}.get((x,y,z))
            setv(x,y,z,edge or 0,'还瓦口' if edge else '退墙心')
    for x,z in sorted(rim):
        setv(x,68,z,9,'檐下复土')
        setv(x,74,z,0,'退挑石')

    # 折点西侧的南向小口与茜园门西墙原短框。沿原墙帽嵌木过梁。
    # 7磨制安山岩，178竖深色橡木，177/179分别为东西/南北横置。
    for k in range(-2,3):
        for w in (True,False):
            x,z,beam,why=(3395+k,2048,177,'西口') if w else (3888,2054+k,179,'东口')
            setv(x,73,z,beam,why)
            for y in range(69,73):
                v=(7 if y==69 else 178) if abs(k)==2 else 0
                setv(x,y,z,v,why)
            if abs(k)==2:
                continue
            setv(x,68,z,7,why)
            if w:
                for j in (-1,1):
                    setv(x,68,z+j,6,why)
            else:
                # 旧木隔仅取中三列。内侧保留旧边柱、两窄格与横枋，外檐随墙。
                for y in range(69,73):
                    setv(x+1,y,z,0,why)
                setv(x+1,68,z,7,why)
                for j in (-1,2):
                    setv(x+j,68,z,6,why)
    return out


def digest(rows):
    h=hashlib.sha256()
    for row in rows:
        h.update(struct.pack('<HHHH',*row))
    return h.hexdigest()


def plan(A,low,ox=0,oz=0):
    """先核全部待写格，受其他批次影响时零写退出。支持局部试验。"""
    def at(x,y,z):
        if not (0<=z-oz<A.shape[0] and 0<=x-ox<A.shape[2] and 0<=y-low<A.shape[1]):
            raise ValueError(('局部数组不足',x,y,z))
        return int(A[z-oz,y-low,x-ox])
    rows=[(x,y,z,at(x,y,z),v,g) for (x,y,z),(v,g) in sorted(target().items())]
    old=digest((x,y,z,b) for x,y,z,b,v,g in rows)
    new=digest((x,y,z,v) for x,y,z,b,v,g in rows)
    if new!=_AFTER or old not in (_BEFORE,_AFTER):
        raise ValueError(('秀清东岸叠改或版本变化，未写入',old,new))
    return [r for r in rows if r[3]!=r[4]]


def apply(A,low,ox=0,oz=0):
    rows=plan(A,low,ox,oz)
    for x,y,z,b,v,g in rows:
        A[z-oz,y-low,x-ox]=v
    return dict(合计=len(rows),分项=dict(Counter(r[-1] for r in rows)))
