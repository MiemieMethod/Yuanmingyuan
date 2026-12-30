"""武陵东湾。依样 026-001 与样 1203 的陆脊，尝试从石洞上方向东岸小亭通行。
路径与铺面为游览推拟。本段不动石洞内壁和水面。下层另按近人记录核对东口与船道。
"""
from pathlib import Path
from blockstates import sid,NAME,string
from collections import Counter
import json
def apply(A,low,ox=0,oz=0,book=None):
 f=Path(__file__).resolve().parent/'data/relief60/headland64.json'
 info=json.loads(f.read_bytes())
 changes=info['cells']
 assert len(changes)==674 and len({tuple(row[:3])for row in changes})==len(changes)
 done=Counter()
 for x,y,z,old,new in changes:
    assert 880<=x<=1130 and 1249<=z<=1450 and 66<=y<=89,(x,y,z)
    p=A[z-oz,:,x-ox]
    ident=int(p[y-low])
    assert ident==sid(old),(x,y,z,string(ident),old,new)
    assert NAME[ident]not in ('water','lava')and NAME[sid(new)]!='water'
    if p[65-low]==sid('water'):
        # 经过原石洞的部分只动洞背表面，核实下层并非空腔。
        assert y>70 and NAME[p[y-1-low]] not in ('air','water'),(x,y,z)
    done[new]+=1
 for x,y,z,old,new in changes:A[z-oz,y-low,x-ox]=sid(new)
 if book is not None:book.update(changes=len(changes),material=done,steps=info['steps'],above=len(info['water']))
 return len(changes)

def passage(A,low,book=None):
 # 参资料152第72页。只在东段试足十六排，每排保留六格水宽、七格净高。
 # 收口石脚下接天然砂石床。二十五片莲叶就近挪开，保留总数。
 f=Path(__file__).resolve().parent/'data/relief60/paddle64.json'
 obj=json.loads(f.read_bytes())
 edits=obj['cells']
 assert len(edits)==len({tuple(e[:3])for e in edits})==1344
 assert len(obj['hops'])==25
 m=Counter()
 for x,y,z,was,after in edits:
    v=int(A[z,y-low,x])
    assert v==sid(was),(x,y,z,string(v),was)
    if after=='lily_pad'or was=='lily_pad':
        assert y==66 and A[z,65-low,x]==sid('water') and {was,after}=={'air','lily_pad'}
        m[after]+=1
    else:
        assert 902<=x<=925 and 1420<=z<=1438 and 64<=y<=73
        assert was.startswith('water[') if y<66 else was=='air'
        if y<66:m['bed']+=1
        m['stone']+=1
 assert m=={'lily_pad':25,'air':25,'bed':232,'stone':1294}
 for x,y,z,was,after in edits:A[z,y-low,x]=sid(after)
 for x in range(905,921):
    mid=1428 if x<=907 else 1429 if x<=912 else 1430
    assert (A[mid-3:mid+3,65-low,x]==sid('water')).all()
    assert not A[mid-3:mid+3,66-low:73-low,x].any()
    assert A[mid-3:mid+3,73-low,x].all() and A[mid-4,67-low,x] and A[mid+3,67-low,x]
 for x,y,z,was,after in edits:
    if y<=65:
        assert NAME[int(A[z,y-low-1,x])] not in ('air','water')
        assert NAME[int(A[z,y-low+1,x])] not in ('air','water')
 if book is not None:
    book.update(lithic=m['stone'],depth=m['bed'],pads=m['lily_pad'],footStones=16,columns=obj['route']['columns'])
 return len(edits)
