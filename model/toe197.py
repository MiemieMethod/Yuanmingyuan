"""临湖三间屋西折低岸。料石据样031-10的图档研究，收头及靠台踏石推拟。"""
CASE = ('fuhai', '湖山在望一带临湖屋', 2261, 1771)
STEP = 'polished_andesite_slab[type=bottom,waterlogged=false]'
GRASS = 'grass_block[snowy=false]'


def layout():
    out = {}
    # 两端分别接西南堤桥既有东肩与低岸。X2266 上层是旧路，保留草面。
    top = (GRASS, GRASS, 'andesite', 'tuff', 'coarse_dirt',
           'gravel', 'gravel', 'coarse_dirt', 'gravel')
    for x in range(2257,2267):
        out[x,65,1771] = ('dirt','granite')
        out[x,66,1771] = ('dirt','andesite' if x in (2259,2260,2264) else 'polished_andesite')
        if x < 2266:
            cap = 'smooth_stone' if x in (2257,2260,2261,2262,2265) else 'polished_andesite'
            out[x,67,1771] = (top[x-2257],cap)
    # 里端两块回筑，不碰 X2256 桥脚，不向北扩水边。半级在背水面。
    for x,old in ((2257,GRASS),(2258,'coarse_dirt')):
        out[x,65,1772] = ('dirt','stone_bricks')
        out[x,66,1772] = ('dirt','andesite')
        out[x,67,1772] = (old,'polished_andesite' if x==2257 else 'smooth_stone')
    out[2257,68,1772] = ('air',STEP)
    # 与 X2256 旧石肩共边的西北端，原土格上压木梁。两面临水，只包到梁下。
    for y in (65,66,67):
        out[2255,y,1771] = ('dirt','granite' if y==65 else 'polished_andesite')
    return out


def apply(A, low, x0=0, z0=0, resolve=None):
    if resolve is None:
        from blockstates import sid as resolve
    todo = []
    for (x,y,z),(old,new) in layout().items():
        ix = z-z0, y-low, x-x0
        if int(A[ix]) != resolve(old):
            raise ValueError(('临湖屋西低岸旧格不符', x,y,z,old,int(A[ix])))
        todo.append((ix,resolve(new)))
    for ix,state in todo:
        A[ix] = state
    return len(todo)
