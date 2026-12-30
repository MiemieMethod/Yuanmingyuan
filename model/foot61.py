"""两墙夹道与过水前后的土石路。按通过实地验算的中线续接断铺，留门槛、挡土和自然驳岸。
旧迹只给走向关系，材质、宽度皆据相邻成路推拟。东门南北的支线绝不延到外河。
"""
from blockstates import NAME, sid
from collections import Counter

# 夹道中线各折点均落在地表实格上，夹道坡口保留旧高程。
traces={
 '西角楼支线':[(3404,820),(3404,823),(3403,823),(3403,835)],
 '蕊珠宫北':[(3412,458),(3412,466)],
 '蕊珠宫南':[(3412,498),(3412,507)],
 '大东门内':[(5097,1436),(5097,1454),(5098,1454),(5098,1457),(5099,1457),(5099,1461),(5100,1461),(5100,1464),(5101,1464),(5101,1467),(5102,1467),(5102,1519),(5101,1519),(5101,1520),(5100,1520),(5100,1521),(5098,1521),(5098,1522),(5097,1522),(5097,1523),(5096,1523),(5096,1524),(5095,1524),(5095,1543)],
 '横沟北汊':[(4992,2225),(4991,2225),(4991,2222),(4990,2222),(4990,2220),(4989,2220),(4989,2219),(4981,2219)]
}
def axes(points):
    yield points[0]
    for (x,z),(X,Z) in zip(points,points[1:]):
        assert (x==X)^(z==Z)
        while (x,z)!=(X,Z):
            x+=(X>x)-(x>X);z+=(Z>z)-(z>Z)
            yield x,z
def apply(A,low,ox=0,oz=0,include=None):
    def nm(x,y,z):
        return NAME[int(A[z-oz,y-low,x-ox])]
    old={'grass_block','moss_block','dirt'}
    paved={'stone_bricks','polished_andesite','coarse_dirt','smooth_stone','gravel','andesite','packed_mud','cobblestone'}
    allowed={'grass','fern','air'}
    changes=Counter()
    for label,pts in traces.items():
        if include and label not in include:continue
        center=set(axes(pts))
        section=set()
        for x,z in center:
            section.update(((x-1,z),(x,z),(x+1,z),(x,z+1),(x,z-1)))
        for x,z in sorted(section):
            if label=='西角楼支线' and (z>=836 or x==3405 and z>=824):continue
            if label=='横沟北汊' and z<2218:continue
            b=nm(x,68,z)
            if b not in old:continue
            if nm(x,67,z)in ('water','air','cave_air') or any(nm(x,y,z)not in allowed for y in (69,70)):continue
            r=(x*37+z*19+x*z*13)%29
            stone=(label=='西角楼支线' and z>=833)or(label=='横沟北汊' and x<=4983)
            mat=(('andesite' if r%5 else 'gravel')if stone else
                 'gravel' if r in (1,4,16,21,23) else 'andesite' if r in (9,14,18) else
                 'packed_mud' if (x,z)in center and r%2 else 'coarse_dirt')
            A[z-oz,68-low,x-ox]=sid(mat)
            changes[label]+=1
            if nm(x,69,z)in ('grass','fern'):
                A[z-oz,69-low,x-ox]=sid('air')
                changes['杂草']+=1
        for x,z in center:
            assert nm(x,68,z)in paved and all(nm(x,y,z)in allowed for y in (69,70)),(label,x,z,[nm(x,y,z)for y in (67,68,69,70)])
    if not include and ox==0 and oz==0:
        import json
        from pathlib import Path
        jobs=json.loads((Path(__file__).parent/'data/relief60/paving61.json').read_bytes())
        assert len(jobs)==79
        for x,y,z,grass,plant,mat in jobs:
            assert grass=='grass_block'and plant=='air'
            assert nm(x,y,z)==grass and nm(x,y+1,z)==plant and nm(x,y+2,z)=='air',(x,y,z)
            assert nm(x,y-1,z)not in ('air','water')and nm(x,65,z)!='water'
            assert mat in paved or mat=='stone'
            A[z,y-low,x]=sid(mat)
            changes['北墙门前' if z<300 else '新墙和院脚复铺']+=1
    return dict(changes)
