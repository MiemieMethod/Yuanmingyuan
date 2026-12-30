"""春和镇。按样 1196、1203、1704 的方位与群落取整，关身参照园内渊镜城关的尺度关系。"""
from math import cos, sin
from timber import _Frame, _roof, _grid, hall, wall
from perimeter import bridge
from random import Random

def lane(b,x,z,X,Z,w=5,t='andesite'):
    """中心线连续踏面。以石板接桥头，标高一律到基准地面。"""
    n=max(abs(X-x),abs(Z-z),1)
    for j in range(n+1):
        u=x+round((X-x)*j/n);v=z+round((Z-z)*j/n)
        r=w//2
        b.land(u-r,v-r,u+r,v+r)
        b.fill(u-r,68,v-r,u+r,68,v+r,t)

def route(b,points,w=5,t='andesite'):
    for a,c in zip(points,points[1:]):
        lane(b,*a,*c,w,t)

def west_span(b):
    """通饮练长虹东南的低桥。柱脚离开曲院东汊，桥下三格净空。"""
    Z=1971
    b.water(2026,Z-5,2082,Z+5)
    for x in range(2019,2090):
        run=min(x-2019,2089-x)
        y=68+min(3,run)
        if run<3:b.land(x,Z-4,x,Z+4)
        # 三格缓升。桥身板顺行铺，横梁从桥旁露出榫头。
        west=x<=2054
        mat='spruce_planks' if run>3 else ('polished_andesite' if not run else 'spruce_stairs[facing='+('east' if west else 'west')+']')
        b.fill(x,y,Z-4,x,y,Z+4,mat)
        if run>=1:
            b.fill(x,y-1,Z-4,x,y-1,Z+4,'stripped_dark_oak_log[axis=z]' if x%5==2 else 'dark_oak_planks')
        for z in (Z-4,Z+4):
            b.set(x,y,z,'stripped_dark_oak_wood')
            b.set(x,y+1,z,'spruce_fence')
            if run==0 or x%5==2:
                b.set(x,y+1,z,'stripped_dark_oak_log')
                b.set(x,y+2,z,'dark_oak_slab')
        if run>=3:
            for z in (Z-4,Z-2,Z+2,Z+4):
                b.set(x,y-2,z,'dark_oak_log[axis=x]')
        elif run>0:
            b.fill(x,68,Z-4,x,y-1,Z+4,'stone_bricks')
    for x in (2023,2029,2054,2067,2079,2085):
        for z in (Z-3,Z+3):
            b.fill(x,61,z,x,65,z,'stone_bricks')
            b.fill(x,66,z,x,69,z,'stripped_dark_oak_log')
            for h in (-1,1):
                b.set(x+h,69,z,'dark_oak_stairs[facing='+('west' if h>0 else 'east')+',half=top]')
        b.fill(x,69,Z-4,x,69,Z+4,'dark_oak_log[axis=z]')
    for x in (2019,2089):
        b.fill(x,65,Z-5,x,68,Z+5,'stone_bricks')
        b.fill(x,68,Z-3,x,68,Z+3,'polished_andesite')

def watch(b,x,z):
    """城关为灰石夹土，方门洞、平过梁。上层窗扉与垛口按同园小城关类比。"""
    t=_Frame(b,x,z,'s')
    for u in range(-8,9):
        t.f(u,68,-6,u,70,6,'stone_bricks')
        t.f(u,71,-6,u,75,6,'cobblestone')
        t.f(u,76,-6,u,76,6,'polished_andesite')
        t.f(u,77,-6,u,77,6,'stone_bricks')
        if abs(u)>2:
            for v in (-6,6):
                for y in range(71,76):
                    h=(u*7+y*11+v*5)%13
                    t.s(u,y,v,'andesite' if h<4 else ('stone_bricks' if h==10 else 'cobblestone'))
    for u in (-3,3):
        t.f(u,69,-6,u,75,6,'smooth_stone')
        t.f(u,69,-7,u,70,-7,'polished_andesite')
        t.f(u,69,7,u,70,7,'polished_andesite')
    t.f(-2,69,-6,2,75,6,'air')
    t.f(-2,68,-7,2,68,7,'polished_andesite')
    for v in (-6,6):
        t.f(-4,76,v,4,76,v,'smooth_stone')
        t.f(-8,78,v,8,78,v,'stone_bricks')
        for u in (-8,-4,0,4,8):
            t.f(u-1 if u>-8 else -8,79,v,u+1 if u<8 else 8,79,v,'stone_brick_slab')
    for v in (-4,0,4):
        t.f(-2,75,v,2,75,v,'dark_oak_log[axis=x]')
    for u in (-2,2):
        t.f(u,69,3,u,74,3,'stripped_dark_oak_log')
        t.f(u,69,2,u,74,2,'dark_oak_planks')
        for y in (70,73):
            t.s(u,y,4,'dark_oak_button[face=wall,facing=south]')
    t.s(0,74,0,'lantern[hanging=true]')
    t.f(-5,78,-4,5,78,4,'stone_bricks')
    t.f(-4,78,-3,4,78,3,'spruce_planks')
    for u in range(-4,5):
        for v in range(-3,4):
            if abs(u)!=4 and abs(v)!=3: continue
            if abs(u)==4 and abs(v)==3:
                t.f(u,79,v,u,84,v,'stripped_mangrove_log')
                t.s(u,79,v,'polished_andesite')
            elif not (u==-4 and abs(v)<=1):
                t.s(u,79,v,'dark_oak_planks')
                t.f(u,80,v,u,82,v,'mangrove_fence' if abs(v)==3 and u%3==0 else 'white_stained_glass_pane')
                t.s(u,83,v,'dark_oak_planks')
            else:t.s(u,83,v,'dark_oak_planks')
    for s in (-1,1):
        t.f(4*s,84,-3,4*s,84,3,'dark_oak_log[axis=z]')
        t.f(-4,84,3*s,4,84,3*s,'stripped_spruce_log[axis=x]')
        for u in (-2,2):
            t.s(u,83,4*s,t.stairs('dark_oak',0 if s<0 else 2,True))
    t.f(-3,84,-2,3,84,2,'spruce_planks')
    t.s(0,83,0,'lantern[hanging=true]')
    for v in (-2,2):
        t.f(1,79,v,3,79,v,'spruce_slab')
    _roof(t,85,9,7,2,'xie','gray','garden',_grid(-4,4,1))
    # 上楼通道在背水一面。墙头步道接到楼西侧，留南北通行。
    for u in (-8,8):
        for v in range(-5,6):
            if u<0 and 1<=v<=3: continue
            t.s(u,78,v,'stone_bricks')
            if v%4==0:t.s(u,79,v,'stone_brick_slab')
    for i in range(9):
        u=i-17
        t.f(u,68,0,u,68+i,4,'stone_bricks')
        t.f(u,69+i,1,u,69+i,3,'stone_brick_stairs[facing=east]')
        for v in (0,4):
            t.s(u,69+i,v,'stone_bricks')
            t.s(u,70+i,v,'stone_brick_slab')
    t.f(-6,78,-1,-6,78,1,'stone_brick_stairs[facing=east]')


def hills(b):
    """地盘南侧为不规则土山，留山口与通向东楼门的纵道。"""
    from grove import tree
    from blockstates import string
    rng=Random(18401860)
    m={}
    shapes=[
        (2098,1982,9,11,5),(2112,1973,16,13,7),(2128,1966,18,10,7),
        (2145,1963,14,10,9),(2160,1966,15,9,6),(2175,1969,12,9,5),
        (2208,1969,10,13,5),(2225,1968,19,14,7),(2240,1960,20,17,8),
        (2257,1965,24,13,6),(2276,1975,22,9,6),(2298,1978,16,8,4),
        (2095,2018,7,16,5),(2102,2045,12,20,6),(2092,2061,13,15,4)]
    for x,z,w,d,h in shapes:
        for u in range(-w,w+1):
            for v in range(-d,d+1):
                a=x+u;c=z+v
                # Keep the narrow lane between the houses open, especially at the western bend.
                if (c<=1980 and 2085<=a<2097)or (c<=1965 and a<2115)or (c<=1956 and a>=2115 and a<2226):continue
                if 2099<=a<=2128 and c>=1986 and c<=2012:continue
                if 2195<=a<2230 and c>1979 or 2209<=a<=2221 and c<=1961:continue
                l=round(h*(1-((u/w)**2+(v/d)**2))+.43*sin(a*.35+c*.49)+.27*cos(u)+rng.uniform(-.15,.15))
                if l>0:m[a,c]=max(m.get((a,c),0),l)
    for (x,z),h in m.items():
        b.land(x,z,x,z)
        edge=min(m.get(t,0) for t in ((x-1,z),(x+1,z),(x,z-1),(x,z+1)))+1<h
        if h>1:b.fill(x,69,z,x,67+h,z,'tuff' if edge else 'dirt')
        b.set(x,68+h,z,'andesite' if edge and (x+z)%5 else 'grass_block')
    for j,(x,z,style)in enumerate([(2099,1982,2),(2120,1970,1),(2136,1963,2),(2150,1965,1),(2177,1968,7),
            (2210,1970,0),(2225,1969,2),(2243,1958,1),(2265,1968,7),(2279,1976,2),(2104,2044,1),(2091,2062,7)]):
        dx,dy,dz,states=tree(style,(j*7+2)%13)
        parts=[(x+int(i),68+m[x,z]+int(k),z+int(v),string(int(s),True))for i,k,v,s in zip(dx,dy,dz,states)]
        if not any(b.get(a,c,d)for a,c,d,_ in parts):
            for a,c,d,s in parts:b.set(a,c,d,s)

def build(b):
    west_span(b)
    # 北桥轴与图 90 关墙方位对读，桥头接山坡，不压两边水线。
    bridge(b,2156,1892,'s',4,17,3,11)
    route(b,[(2024,1909),(2023,1929),(2020,1954),(2020,1971)],5)
    route(b,[(2090,1971),(2094,1956),(2111,1951),(2123,1944),(2156,1941),(2195,1941),(2195,1998),(2306,2007)])
    route(b,[(2156,1941),(2156,1907)],5,'polished_andesite')
    route(b,[(2156,1878),(2156,1859),(2170,1838),(2181,1811)],5,'polished_andesite')
    route(b,[(2092,1972),(2089,2001),(2105,2016),(2118,2043),(2118,2077),(2107,2099),(2104,2144)])
    route(b,[(2112,1937),(2112,1951)],3)
    route(b,[(2114,1948),(2122,1936),(2137,1936),(2137,1928)],3)
    route(b,[(2120,1984),(2123,1997),(2125,2013),(2110,2019)],3)
    # 短轴入门、关旁西列与东院。不把嘉庆、道光平面重复堆叠。
    b.land(2101,1916,2209,1951)
    b.land(2146,1906,2172,1922)
    b.land(2223,1989,2298,2003)
    for a,c,u,v in [(2104,1924,2119,1924),(2105,1924,2105,1934),
                    (2137,1924,2148,1924),(2164,1924,2175,1924),
                    (2173,1924,2173,1933),(2173,1933,2181,1933),
                    (2201,1923,2201,1934),(2201,1951,2208,1951),
                    (2176,1948,2178,1948),(2182,1954,2202,1954),
                    (2100,1955,2100,1960),(2100,1960,2105,1960)]:
        wall(b,a,69,c,u,v,5,'white')
    # 横列间数按图中分格模拟。城关正楼另作，不据此给侧屋命名。
    for x,z,w,d,n,f,side in [
        (2127,1924,19,9,3,'s','garden'),(2105,1942,17,9,3,'e','service'),
        (2106,1958,9,7,1,'e','service'),(2170,1950,15,7,3,'n','service'),
        (2189,1926,23,9,5,'s','garden'),(2190,1950,21,7,3,'n','service'),
        (2205,1938,17,7,3,'w','service'),(2214,1919,13,7,3,'w','service'),
        (2110,1988,17,7,3,'s','service'),(2110,2006,17,7,3,'n','service'),
        (2259,1992,59,9,9,'s','service')]:
        hall(b,x,69,z,w,d,n,1,'gable','gray',side,f,1,7 if side=='garden' else 6,1,side=='garden')
    # 室内窄榻、板桌，未见相应陈设档，留出通行位置。
    for x,z in [(2170,1950),(2190,1950),(2110,2006),(2110,1988)]:
        b.fill(x-6,70,z-1,x-4,70,z+1,'spruce_planks')
        b.fill(x-6,71,z-1,x-4,71,z+1,'brown_carpet')
        b.fill(x+3,70,z,x+5,70,z,'dark_oak_slab[type=top]')
        b.set(x+4,71,z,'lantern')
    watch(b,2156,1924)
    hills(b)
    b.mark('春和镇',2156,69,1948)
    b.mark('春和镇北桥',2156,72,1882)
