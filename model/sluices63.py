"""沿绮春园东墙的夹岸。仅在东墙五孔闸外旧踏上方续一列，通到原草肩。
异于西洋楼以西五孔闸。标高与踏脚选位是通行推拟，不作遗物断定。
"""
from blockstates import NAME,sid
THRESHOLD=tuple((4195,68,z,old,'andesite_slab')for z,old in ((3114,'coarse_dirt'),(3115,'tuff'),(3116,'tuff')))
def apply(A,low,ox=0,oz=0):
    hit=[]
    for x,y,z,base,what in THRESHOLD:
        assert ox<=x<ox+A.shape[2]and oz<=z<oz+A.shape[0]
        p=A[z-oz,:,x-ox]
        assert NAME[p[y-1-low]]==base and NAME[p[65-low]]!='water'
        assert p[y+1-low]==p[y+2-low]==0
        assert int(p[y-low])in(0,sid(what))
        if int(p[y-low])==0:hit.append((p,y-low,sid(what)))
    for p,y,v in hit:p[y]=v
    return len(hit)
