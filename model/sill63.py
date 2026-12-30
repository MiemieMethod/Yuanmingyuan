"""两垣夹道。过门灰土路缺排与单格收窄，仅动旧路脚下地被，不加高路床。"""
from blockstates import sid,NAME
from pathlib import Path
import json
from collections import Counter
def apply(A,low,ox=0,oz=0,book=None):
    source=json.loads((Path(__file__).resolve().parent/'data/relief60/sill63.json').read_bytes())
    moves=source['moves']
    assert len(moves)==len({(x,z)for x,z,*_ in moves})==127 and not source['skips']
    assert len(source['tests'])==82
    summary=Counter()
    inside=lambda x,y,z:int(A[z-oz,y-low,x-ox])
    for x,z,base,cap,mat,title in moves:
        assert NAME[base]in ('grass_block','moss_block')
        assert 3350<=x<=5140 and 114<=z<=2240
        assert inside(x,68,z)==base and inside(x,69,z)==cap and inside(x,70,z)==0,(x,z,base,cap,inside(x,68,z),inside(x,69,z))
        assert mat in ('packed_mud','gravel','andesite','coarse_dirt')
        if cap:
            # 花移向西侧草肩，门轴中间不留草。
            assert (x,z,NAME[cap])==(3368,217,'blue_orchid')
            assert NAME[inside(3366,68,217)]=='grass_block' and inside(3366,69,217)==0
            A[217-oz,69-low,3366-ox]=cap
            A[217-oz,69-low,3368-ox]=0
        A[z-oz,68-low,x-ox]=sid(mat)
        summary[title]+=1
    if book is not None:book.update(moves=moves,counts=summary)
    study=json.loads((Path(__file__).resolve().parent/'data/relief60/stone63.json').read_bytes())
    assert len(study['moves'])==135 and len(study['tests'])==3
    for x,y,z,base,cap,mat,title in study['moves']:
        assert 3356<=x<=3390 and 480<=z<=1238 and y in (66,68)
        assert inside(x,y,z)==base and NAME[base]in ('grass_block','moss_block')
        assert inside(x,y+1,z)==cap and not inside(x,y+2,z),(x,y,z,cap)
        assert mat in ('packed_mud','gravel','andesite','coarse_dirt','stone','polished_andesite','stone_bricks','smooth_stone')
        if cap:
            assert x==3367 and z in (643,645)and y==66 and NAME[cap]in ('grass','fern')
            assert NAME[inside(3369,67,z)]=='grass_block'and not inside(3369,68,z)
            A[z-oz,68-low,3369-ox]=cap
            A[z-oz,67-low,x-ox]=0
        A[z-oz,y-low,x-ox]=sid(mat)
        summary[title]+=1
    if book is not None:book.update(west=study['moves'])
    return dict(summary)
