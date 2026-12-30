"""Read a frozen three-gardens grid, check hand-rowed routes and find shore access.
Run from the project root: python boatcheck.py tmp/stage06/grid tmp/hydro/verify06
Only the requested report directory is written. Uses NumPy, OpenCV and blockstates.
"""
import argparse
import json
import math
from pathlib import Path
import zlib

import cv2
import numpy as np

from blockstates import AIR, NAME, WATER, mask, sid

ROOT = Path(__file__).resolve().parent
WIDTH, LENGTH = 5632, 4096
TILE, LOW = 512, 48
RADIUS = .69
SEARCH = 128
DIRECTIONS = ((0, 1, 0, '南'), (0, -1, 180, '北'), (1, 0, -90, '东'), (-1, 0, 90, '西'))
# Only full blocks. In particular exclude dirt paths, slabs, plants and railings.
DOCK = mask(lambda n: n.endswith('_planks') or n in {
    'smooth_stone', 'polished_diorite', 'polished_andesite', 'stone_bricks',
    'polished_granite', 'smooth_sandstone', 'polished_blackstone_bricks'})
GROUND = DOCK | mask(lambda n: n in {
    'grass_block', 'coarse_dirt', 'dirt', 'stone', 'andesite', 'tuff', 'gravel',
    'cobblestone', 'mossy_cobblestone', 'moss_block', 'packed_mud', 'sand'})


def check_pause():
    if (ROOT / 'PAUSE').exists():
        raise SystemExit('PAUSE')


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def routes_from(path):
    routes = read_json(path)
    if len(routes) != 6 or len({r['name'] for r in routes}) != 6:
        raise ValueError('需要六条不同名称的线路')
    for r in routes:
        pts = r['points']
        if len(pts) < 2 or any(a == b for a, b in zip(pts, pts[1:])):
            raise ValueError(r['name'] + ' 缺少有效线段')
        for x, y, z in pts:
            if (y != 66 or type(x) != int or type(z) != int or
                    not (0 <= x < WIDTH and 0 <= z < LENGTH)):
                raise ValueError(f'{r["name"]} 无效坐标 {(x,y,z)}')
        at = 0
        for label, *p in r['stops']:
            at = pts.index(p, at) + 1
    return routes


def rows(p, q, radius):
    """Inclusive ranges of every block row swept by an axis-aligned box.
    Face X,Z may denote either integer locations or block centers (+0.5).
    Clip the segment to each row expanded by the box, then project onto X.
    """
    x, z = p
    u, v = q
    if z > v:
        x, z, u, v = u, v, x, z
    j = np.arange(math.floor(z-radius), math.floor(v+.5+radius)+1)
    if z == v:
        left, right = np.full_like(j, min(x,u)), np.full_like(j, max(x,u))
    else:
        a = x + (u-x) * np.maximum(0, (j-z-.5-radius)/(v-z))
        b = x + (u-x) * np.minimum(1, (j+1-z+radius)/(v-z))
        left, right = np.minimum(a,b), np.maximum(a,b)
    return j, np.floor(left-radius).astype(int), np.floor(right+radius+.5).astype(int)


def obstruction(good, pts, radius, origin=(0, 0)):
    """First failing segment and cell. 'good' can also be a local window."""
    x0, z0 = origin
    height, width = good.shape
    for k, (p, q) in enumerate(zip(pts, pts[1:]), 1):
        j, left, right = rows(p, q, radius)
        for z, x, end in zip(j.tolist(), left.tolist(), right.tolist()):
            if z < z0 or z >= z0+height or x < x0 or end >= x0+width:
                return dict(segment=k, xz=[x if x < x0 else end, z], outside=True)
            row = good[z-z0, x-x0:end+1-x0]
            if not row.all():
                return dict(segment=k, xz=[x+int(row.argmin()), z])
    return None


def width_test(good, pts):
    # Search half-width to a hundredth. Keep the first failing coordinate.
    lo, hi = 0, 100
    while hi < WIDTH*100 and not obstruction(good, pts, hi/100):
        lo, hi = hi, 2*hi
    while hi-lo > 1:
        mid = (lo+hi)//2
        if obstruction(good, pts, mid/100):
            hi = mid
        else:
            lo = mid
    return {'width': 2*lo/100, 'limit': obstruction(good, pts, hi/100)}


def projection(routes):
    swept = np.zeros((LENGTH, WIDTH), 'u1')
    shores = []
    for i, r in enumerate(routes):
        pts = [(x,z) for x,_,z in r['points']]
        for p, q in zip(pts, pts[1:]):
            for z, x, end in zip(*rows(p, q, RADIUS)):
                if not (0 <= z < LENGTH and 0 <= x <= end < WIDTH):
                    raise ValueError(r['name'] + ' 船身超出地图')
                swept[z, x:end+1] |= 1 << i
        x, z = pts[0]
        a, b = max(0,x-SEARCH), max(0,z-SEARCH)
        w, h = min(WIDTH,x+SEARCH+1)-a, min(LENGTH,z+SEARCH+1)-b
        shores.append((a,b,np.empty((h,10,w), '<u2')))  # Y=65..74
    return swept, shores


def scan(grid, routes):
    """One sequential pass per grid. Store only water flags and local shore boxes."""
    swept, shores = projection(routes)
    flags = np.zeros_like(swept)
    m = [dict(clearance=None, depth=None, cells=0) for _ in routes]
    ceiling = None
    for z in range(0, LENGTH, TILE):
        for x in range(0, WIDTH, TILE):
            check_pause()
            f = grid / f'{x//TILE}-{z//TILE}.deflate'
            col = np.frombuffer(zlib.decompress(f.read_bytes()), '<u2').reshape(TILE,-1,TILE)
            if col.shape[1] < 75-LOW or ceiling not in (None, LOW+col.shape[1]):
                raise ValueError(f'{f} 区域高度不符')
            ceiling = LOW+col.shape[1]
            # Bits 0..3 are Y=65 water and Y=66..68 non-air. Bit 4 is Y=64 water.
            b = flags[z:z+TILE,x:x+TILE]
            b[:] = col[:,65-LOW] == WATER
            for y in (66,67,68):
                b[col[:,y-LOW] != AIR] |= 1 << (y-65)
            b[col[:,64-LOW] == WATER] |= 16
            b[col[:,66-LOW] == sid('lily_pad')] |= 32
            for a, d, box in shores:
                u, v = max(x,a), max(z,d)
                U, V = min(x+TILE,a+box.shape[2]), min(z+TILE,d+len(box))
                if U>u and V>v:
                    box[v-d:V-d,:,u-a:U-a] = col[v-z:V-z,65-LOW:75-LOW,u-x:U-x]
            hit = swept[z:z+TILE,x:x+TILE]
            for i, sample in enumerate(m):
                zz, xx = np.nonzero(hit & (1<<i))
                if not zz.size:
                    continue
                sample['cells'] += len(zz)
                stack = col[zz,:,xx]
                for key, occ in [('clearance', stack[:,66-LOW:] != AIR),
                                 ('depth', stack[:,65-LOW::-1] != WATER)]:
                    val = np.where(occ.any(axis=1), occ.argmax(axis=1), occ.shape[1])
                    k = int(val.argmin())
                    if sample[key] is None or val[k] < sample[key]:
                        sample[key] = int(val[k])
                        if val[k] < occ.shape[1]:
                            y = 66+int(val[k]) if key=='clearance' else 65-int(val[k])
                            sample[key+'_limit'] = [int(x+xx[k]),y,int(z+zz[k]),NAME[stack[k,y-LOW]]]
            del col
    return flags, shores, m, ceiling

def safe(flags, h, w, d):
    cells = flags & ((1 << (h+1))-1) == 1
    if d == 2:
        cells &= flags & 16 != 0
    if w == 1:
        return cells
    return cv2.erode(cells.astype('u1'),np.ones((w,w),'u1'),
                     borderType=cv2.BORDER_CONSTANT,borderValue=0)


def network(flags, routes):
    anchors = {r['name']: (r['points'][0][0],r['points'][0][2]) for r in routes}
    anchors.update({'方壶胜境南': (3170,702), '狮子林南': (4752,974), '东水关外': (5117,800),
                    '正觉寺东南': (3462,3420), '凤麟洲南': (3930,2580), '云漪馆南': (2990,3002)})
    report = []
    for h, w, d in ((0,1,1),(2,2,1),(3,2,1),(3,3,1),(3,3,2),(3,5,2)):
        check_pause()
        good = safe(flags,h,w,d)
        n, labels, st, _ = cv2.connectedComponentsWithStats(good.astype('u1'),connectivity=4)
        groups = {name:int(labels[z,x]) for name,(x,z) in anchors.items()}
        connected = {}
        for r in routes:
            ids = {int(labels[z,x]) for x,_,z in r['points']}
            connected[r['name']] = len(ids)==1 and 0 not in ids
        core = [groups[r['name']] for r in routes]
        report.append(dict(height=h, width=w, depth=d, components=n-1, count=int(good.sum()),
                           largest=int(st[1:,4].max()) if n>1 else 0, groups=groups,
                           parks=0 not in core and len(set(core))==1, routes=connected))
        del labels, good
    return report


def crossing(flags, limits, h, w, d, axis):
    """Search only inside a local crossing, disallowing roundabout connections."""
    x, z, X, Z = limits
    ok = safe(flags[z:Z+1,x:X+1],h,w,d)
    _, l = cv2.connectedComponents(ok.astype('u1'),connectivity=4)
    if axis == 'x':
        l = l.T
    return bool((set(l[w//2]) & set(l[len(l)-1-(w-1)//2])) - {0})


def gates(flags):
    boxes = [
        ('外河睡莲',(4240,2540,4308,2573),'x'),
        ('福海东北睡莲',(3335,838,3361,866),'x'),
        ('福海东北水口',(3387,839,3414,871),'x'),
        ('长春园东水关',(5091,782,5115,820),'x'),
        ('正觉寺东南口',(3446,3392,3476,3416),'z'),
        ('澄心堂东桥',(2941,3375,2972,3402),'z'),
        ('澹怀堂西北板桥',(4333,1810,4359,1920),'x')]
    return {name: {f'h{h}w{w}d{d}':crossing(flags,box,h,w,d,axis)
                   for h,w,d in ((0,1,1),(2,2,1),(3,2,1),(3,3,1),(3,5,1),(3,3,2))}
            for name,box,axis in boxes}


def launch_options(route, shore, published=None):
    """Find dry full-block edges with an unobstructed launch and a direct approach."""
    ox, oz, col = shore
    x0, _, z0 = route['points'][0]
    water = (col[:,0]==WATER) & (col[:,1:4]==AIR).all(axis=1)
    launch = cv2.erode(water.astype('u1'), np.ones((3,3),'u1'),
                       borderType=cv2.BORDER_CONSTANT, borderValue=0)
    # 放船者脚下仍须是干燥全砖。退路的半级踏步要按原版碰撞面实走，
    # 只有能回到另一块整砖再返回的单级台阶才能作为后方支撑。
    from walkshape import Walkable
    from blockstates import string
    walker=Walkable(col,ox,oz,65)
    slab=np.array([name.endswith('_slab')and 'type=bottom'in string(i)and 'waterlogged=false'in string(i)for i,name in enumerate(NAME)])
    ground = {}
    for y in (67,68,69):
        ground[y] = GROUND[col[:,y-66]] & (col[:,y-65:y-62] == AIR).all(axis=1)
    choices = []
    for y in (67,68):
        floor = col[:,y-66]
        stood = ground[y] & (col[:,y-65:y-61]==AIR).all(axis=1)
        rear = ground[67] | ground[68] | (ground[69] if y==68 else False)
        for dx,dz,yaw,face in DIRECTIONS:
            half=slab[col[:,y-65]] & (col[:,y-64:y-61]==AIR).all(axis=1) & GROUND[col[:,y-66]]
            ok = stood & np.roll(launch,(-2*dz,-2*dx),(0,1)) & np.roll(rear|half,(dz,dx),(0,1))
            ok[:4] = ok[-4:] = False
            ok[:,:4] = ok[:,-4:] = False
            zz, xx = np.nonzero(ok)
            for z,x in zip(zz.tolist(),xx.tolist()):
                u, v = ox+x, oz+z
                stepback=None
                if not rear[z-dz,x-dx]:
                    foot=(u,y,v)
                    mid=walker.step(foot,-dx,-dz)
                    if mid!=(u-dx,y+.5,v-dz):continue
                    end=walker.step(mid,-dx,-dz)
                    if not end or end[1]not in ground or not ground[end[1]][z-2*dz,x-2*dx]:continue
                    if not walker.reverse([foot,mid,end]):continue
                    stepback=[foot,mid,end]
                a, b = u+2*dx,v+2*dz
                dist2 = (x0-a)**2 + (z0-b)**2
                if dist2 > SEARCH**2:
                    continue
                # The boat starts 2 blocks out, with the first water block at shore.
                # Require a direct approach with extra steering clearance.
                if obstruction(water, [(a,b),(x0,z0)], .90, (ox,oz)):
                    continue
                pitch = round(math.degrees(math.atan2(y+1.62-65.9, 2)))
                turn = (x0-a)*(-dz)+(z0-b)*dx
                along = (x0-a)*dx+(z0-b)*dz
                if along < 0:
                    continue
                side = '右' if turn>0 else '左'
                cue = '直划' if abs(turn)*6 < along else f'向{side}前方划'
                note = f'面{face}低头约{pitch}°，在前方第二格水面放船，{cue}约{round(math.sqrt(dist2))}格接线。'
                record = dict(name=route['name'],feet=[u,y,v],yaw=yaw,water=[a,66,b],note=note)
                meta = dict(floor=NAME[floor[z,x]],pitch=pitch,
                            reach=round(math.hypot(y+1.62-65.9,2),2),
                            approach=round(math.sqrt(dist2),2))
                if stepback:meta['stepback']=stepback
                choices.append((dist2,not bool(DOCK[floor[z,x]]),u,v,yaw,record,meta))
    choices.sort(key=lambda e:e[:5])
    if not choices:
        return dict(count=0, nearest=None, choice=None, valid=False)
    nearest = choices[0]
    # Prefer a built landing within 12 blocks of the closest eligible edge.
    near = [v for v in choices if math.sqrt(v[0]) <= math.sqrt(nearest[0])+12]
    preferred = min(near,key=lambda v:(v[1],v[0]))
    if published is None:
        match = preferred
    else:
        match = next((v for v in choices if all(v[5][k]==published.get(k)
                      for k in ('name','feet','water','yaw'))),None)
    return dict(count=len(choices),nearest=nearest[5],choice=preferred[5],
                valid=match is not None,checked=published if published is not None else preferred[5],
                measurement=match[6] if match else None)


def calculate(grid, routes, published):
    flags, shores, metrics, ceiling = scan(grid, routes)
    groups = network(flags, routes)
    deep, shallow = safe(flags,3,1,2), safe(flags,3,1,1)
    results = []
    for i, r in enumerate(routes):
        check_pause()
        pts = [(x,z) for x,_,z in r['points']]
        d = metrics[i]
        d['name'] = r['name']
        d['length'] = round(sum(math.dist(p,q) for p,q in zip(pts,pts[1:])),3)
        d['width_deep'] = width_test(deep,pts)
        d['width_surface'] = width_test(shallow,pts)
        d['failure'] = obstruction(deep,pts,RADIUS)
        d['vertices_connected'] = groups[4]['routes'][r['name']]
        d['embark'] = launch_options(r,shores[i],published[i] if published else None)
        d['passed'] = (d['failure'] is None and d['clearance']>=3 and d['depth']>=2
                       and d['vertices_connected'] and d['embark']['valid'])
        results.append(d)
    return dict(grid=str(grid),top_y=ceiling-1,length=round(sum(v['length'] for v in results),3),
                routes=results,network=groups,gates=gates(flags),
                through_parks=groups[2]['parks'],
                bridge_5=bool(shallow[3378:3401,2951:2956].all()),
                lily_pads={f'{x},66,{z}': bool(flags[z,x]&32) for x,z in [(4271,2550),(3349,846)]},
                published_checked=published is not None, routes_ok=all(d['passed'] for d in results))

def summary(result):
    yn = lambda value: '通' if value else '未通'
    lines = ['# 舟游验收', '', f"缓存 `{result['grid']}`，六线共 {result['length']:,.1f} 格。",
             f"三园六处起点在三格净高、2×2 水平范围、一层水深时{yn(result['through_parks'])}。"
             f"澄心堂东桥桩西五格直水带{yn(result['bridge_5'])}。",
             '已核对发布的登船点。' if result['published_checked'] else '本次仅搜索候选登船点。','',
             '| 线路 | 长度 | 保证宽度，两层水 / 一层水 | 净高 | 最浅水深 | 登船脚点 | 放船水点 | 验收 |',
             '| --- | ---: | ---: | ---: | ---: | --- | --- | --- |']
    for d in result['routes']:
        port = d['embark'].get('checked') or {}
        high = str(d['clearance']) if 'clearance_limit' in d else '≥'+str(d['clearance'])
        lines.append(f"| {d['name']} | {d['length']:.1f} | {d['width_deep']['width']:.2f} / "
                     f"{d['width_surface']['width']:.2f} | {high} | {d['depth']} | "
                     f"{port.get('feet','无')} | {port.get('water','无')} | "
                     f"{'通过' if d['passed'] else '复查'} |")
    lines += ['', '保证宽度为以原折线为中心、全程保持三格净高的最大轴对齐方形边长下限。'
              '净高与水深按宽 1.38 格检查。≥ 表示检查至缓存顶。', '',
              '| 水平范围 | 净高 | 水深 | 连通片 | 最大一片 | 三园 |',
              '| --- | ---: | ---: | ---: | ---: | --- |']
    for g in result['network']:
        lines.append(f"| {g['width']}×{g['width']} | {g['height']} | {g['depth']} | "
                     f"{g['components']} | {g['largest']} | {yn(g['parks'])} |")
    lines += ['', '| 局部过水 | 单格水面 | 两格高 2×2 | 三格高 2×2 | 三格高 3×3 | 三格高 5×5 | 三格高 3×3 两层水 |',
              '| --- | --- | --- | --- | --- | --- | --- |']
    for name, tests in result['gates'].items():
        lines.append(f"| {name} | "+' | '.join(yn(v) for v in tests.values())+' |')
    lines += ['', '详见 [验收数据](boatcheck.json)。各线的瓶颈、净空、陆点与水点均按冻结方块静态测算。']
    return '\n'.join(lines)+'\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('grid', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--routes', type=Path, default=ROOT/'notes/boat.json')
    ap.add_argument('--embark', type=Path, default=ROOT/'notes/embark.json')
    ap.add_argument('--search', action='store_true', help='仅重新搜索候选点，忽略发布的登船点')
    ap.add_argument('--strict', action='store_true', help='还要求三园通航及澄心堂东桥五格水带')
    args = ap.parse_args()
    check_pause()
    if args.out.resolve().is_relative_to(args.grid.resolve()):
        ap.error('请把输出目录设在冻结缓存之外')
    cv2.setNumThreads(1)
    routes = routes_from(args.routes)
    published = None if args.search else read_json(args.embark)
    if published is not None and ([p['name'] for p in published] != [r['name'] for r in routes]):
        ap.error('发布的登船点必须与六条线路同名且同序')
    result = calculate(args.grid, routes, published)
    result['ok'] = result['routes_ok'] and (not args.strict or
                    (result['through_parks'] and result['bridge_5']))
    result['strict'] = args.strict
    choices = [r['embark']['choice'] for r in result['routes']]
    check_pause()
    args.out.mkdir(parents=True, exist_ok=True)
    for name, obj in [('boatcheck.json',result), ('embark.candidates.json',choices)]:
        (args.out/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    (args.out/'boatcheck.md').write_text(summary(result),encoding='utf8')
    print('routes:',result['routes_ok'],'parks:',result['through_parks'],
          'bridge:',result['bridge_5'],'ok:',result['ok'])
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

