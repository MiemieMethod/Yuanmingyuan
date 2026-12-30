"""六个临水断点。所有高程以玩家脚面记。只在现有岸上放石，闸、水线和上下船点不变。"""
from blockstates import NAME, string, sid
# 位置按旧版三维实测给定。踏面横向有余量的地方取两列。
stones={
 'leg2.A':[(2729,68,1348,'andesite_slab'),(2729,68,1349,'stone_slab')],
 'leg10.A':[(2272,67,400,'polished_andesite_stairs[facing=west]')],
 'leg1.A':[(318,67,2574,'andesite_slab'),(319,67,2574,'mossy_cobblestone_slab')],
 'leg11.A':[(975,67,1402,'andesite_slab'),(976,67,1402,'stone_slab'),(975,68,1400,'stone_slab'),(976,68,1400,'andesite_slab'),
            (975,69,1398,'andesite_stairs[facing=north]'),(976,69,1398,'stone_stairs[facing=north]'),
            (975,70,1397,'stone_stairs[facing=north]'),(976,70,1397,'andesite_stairs[facing=north]'),
            (975,71,1396,'andesite_slab'),(976,71,1396,'stone_slab'),
            (975,72,1394,'stone_slab'),(976,72,1394,'andesite_slab')],
 'moon3.B':[(3077,67,604,'stone_slab'),(3077,67,605,'andesite_slab'),(3075,68,604,'andesite_slab'),(3075,68,605,'stone_slab')],
 'ring6':[(2524,67,3478,'andesite_slab'),(2525,67,3478,'stone_slab'),(2524,68,3473,'stone_slab'),(2525,68,3473,'andesite_slab')]}
def apply(A,low,key=None,x0=0,z0=0):
    changes=[]
    for k,lst in stones.items():
        if key and key!=k:continue
        for x,y,z,m in lst:
            c=A[z-z0,:,x-x0];h=y-low
            val=c[h]
            assert NAME[c[65-low]]!='water' and not c[h+1:h+3].any(),(k,x,y,z)
            assert NAME[val]==('polished_andesite' if k=='leg10.A' else 'grass_block' if k=='leg11.A' and z in (1394,1397,1398,1400) else 'gravel' if (x,y,z)==(3077,67,605) else 'air'),(k,x,y,z,string(val))
            below=c[h-1]
            assert NAME[below] in {'dirt','moss_block','mossy_cobblestone','grass_block','gravel','andesite','tuff','stone','cobblestone'},(k,x,y,z,string(below))
            if NAME[below] in ('grass_block','gravel'):
                changes.append([x,y-1,z,string(below),'andesite'if NAME[below]=='gravel'else'coarse_dirt'])
            changes.append([x,y,z,string(val),string(sid(m))])
    for x,y,z,old,new in changes:
        row=A[z-z0,:,x-x0];h=y-low
        assert row[h]==sid(old)
        row[h]=sid(new)
    return changes
