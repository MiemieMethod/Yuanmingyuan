"""Frozen-grid checks for the three-garden links in notes/connectors.json.

python -B connectorcheck.py tmp/stage07/grid tmp/hydro07
Coordinates describe the boat's center in world space. Do not add 0.5.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np

from boatcheck import ROOT, RADIUS, check_pause, read_json, scan, safe

# Bound the search for the nearest obstacle in open water. This is not a
# ceiling on permitted width. Clearances above this value are lower bounds.
CAP = 12
REQUIRED = RADIUS + .08  # extra steering tolerance, in blocks per horizontal axis


def contact(p, q, x, z):
    """Smallest axis-aligned box radius touching the given unit blocks.

    Separating axes for a segment and box are X, Z and the segment normal.
    Expanding the box by r adds r*(abs(dx)+abs(dz)) to the normal projection.
    This checks the continuous segment, including both endpoints.
    """
    a, c = p
    u, v = q
    dx, dz = u-a, v-c
    width = abs(dx)+abs(dz)
    gap_x = np.maximum(min(a,u)-x-1, x-max(a,u))
    gap_z = np.maximum(min(c,v)-z-1, z-max(c,v))
    normal = np.abs((x+.5-a)*dz - (z+.5-c)*dx)/width - .5
    return np.maximum(0., np.maximum(normal, np.maximum(gap_x, gap_z)))


def measure(flags, water, p, q):
    """Check Y=65 sources and 66..68 air. Detect shallows separately."""
    x, z = p
    u, v = q
    radius = min(CAP, x, z, u, v, water.shape[1]-max(x,u), water.shape[0]-max(z,v))
    barrier = None if radius == CAP else {'cause':'格网边界'}
    shallow = False
    count = max(1, math.ceil(max(abs(x-u),abs(z-v))/64))
    for j in range(count):
        a = x+(u-x)*j/count
        c = z+(v-z)*j/count
        b = x+(u-x)*(j+1)/count
        d = z+(v-z)*(j+1)/count
        x0 = max(0, math.floor(min(a,b))-CAP)
        z0 = max(0, math.floor(min(c,d))-CAP)
        sl = np.s_[z0:math.ceil(max(c,d))+CAP+1,x0:math.ceil(max(a,b))+CAP+1]
        zz, xx = np.nonzero(~water[sl])
        if len(xx):
            r = contact(p,q,xx+x0,zz+z0)
            k = int(r.argmin())
            if r[k] < radius:
                radius = float(r[k])
                i, h = int(xx[k]+x0), int(zz[k]+z0)
                f = int(flags[h,i])
                if not f&1:
                    y, cause = 65, '岸脚、实体或非水源'
                elif f&32:
                    y, cause = 66, '睡莲'
                else:
                    y, cause = next(y for y in (66,67,68) if f & (1<<(y-65))), '净空不足'
                barrier = dict(xyz=[i,y,h], cause=cause)
        if not shallow:
            zz, xx = np.nonzero(water[sl] & (flags[sl] & 16 == 0))
            if len(xx) and np.min(contact(p,q,xx+x0,zz+z0)) <= RADIUS:
                shallow = True
    return dict(radius=round(radius,6),reserve=round(radius-RADIUS,6),limit=barrier,
                shallow=shallow,ok=radius>=REQUIRED-1e-9)


def turn(p, q, r):
    a = np.array(q)-p
    b = np.array(r)-q
    return round(math.degrees(math.acos(np.clip(float(a@b)/(math.hypot(*a)*math.hypot(*b)),-1,1))),2)


def validate(flags, links, tours):
    water = safe(flags,3,1,1)
    result = []
    previous = None
    all_pts = []
    names = set()
    for link in links:
        check_pause()
        name = link['name']
        pts = link['points']
        if not name or name in names or not link['intro'] or len(pts)<2:
            raise ValueError('线路名称或折线有误')
        names.add(name)
        if previous is not None and previous != pts[0]:
            raise ValueError(f'{name} 未接上前段 {previous}')
        previous = pts[-1]
        if (link['stops'][0][1:] != pts[0] or link['stops'][-1][1:] != pts[-1]):
            raise ValueError(f'{name} 两端须是观景点')
        idx = 0
        for label,*stop in link['stops']:
            idx = pts.index(stop,idx)+1
        for x,y,z in pts:
            if not (type(x)==int and type(z)==int and y==66 and
                    0<x<water.shape[1] and 0<z<water.shape[0]):
                raise ValueError(f'{name} 坐标超界或格式错误')
        xy = [(x,z) for x,_,z in pts]
        all_pts.extend(xy[1:] if all_pts else xy)
        parts = []
        length = 0.
        for j,(p,q) in enumerate(zip(xy,xy[1:]),1):
            if p == q:
                raise ValueError(f'{name} 第{j}段重叠')
            length += math.dist(p,q)
            item = measure(flags,water,p,q)
            item['segment'] = j
            parts.append(item)
        narrow = min(parts,key=lambda e:e['radius'])
        result.append(dict(name=name,points=len(pts),length=round(length,3),
                           minimum=narrow,shallow_segments=sum(p['shallow'] for p in parts),
                           passed=all(p['ok'] for p in parts),segments=parts))
    angles = [dict(at=q,angle=turn(p,q,r)) for p,q,r in zip(all_pts,all_pts[1:],all_pts[2:])]
    angles.sort(key=lambda item:-item['angle'])
    pts = set(all_pts)
    junctions = {r['name']:[p for p in r['points'] if (p[0],p[2]) in pts] for r in tours}
    # A course change over 65 degrees must be an explicit stop shared by two
    # links. Both such stops on the published course are marked for pivoting.
    pause = {tuple((v['points'][-1][0],v['points'][-1][2])) for v in links[:-1]
             if '停转' in v['stops'][-1][0]}
    turns_ok = all(e['angle']<=65 or (e['at'] in pause and e['angle']<=90) for e in angles)
    ok = bool(result and all(junctions.values()) and turns_ok and all(r['passed'] for r in result))
    return dict(ok=ok,points=len(all_pts),length=round(sum(r['length'] for r in result),3),
                required_radius=REQUIRED,limit_cap=CAP,junctions=junctions,
                turns_ok=turns_ok,sharpest=angles[:15],routes=result)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('grid',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('--links',type=Path,default=ROOT/'notes/connectors.json')
    ap.add_argument('--tours',type=Path,default=ROOT/'notes/boat.json')
    args = ap.parse_args()
    check_pause()
    if args.out.resolve().is_relative_to(args.grid.resolve()):
        ap.error('报告目录不能在冻结格网中')
    links, tours = read_json(args.links), read_json(args.tours)
    flags,_,_,_ = scan(args.grid,[])
    data = validate(flags,links,tours)
    data['grid'] = str(args.grid)
    check_pause()
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'connectorcheck.json').write_text(
        json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    for r in data['routes']:
        print(r['name'],r['length'],r['minimum']['reserve'],r['passed'])
    print('points',data['points'],'length',data['length'],'ok',data['ok'])
    return 0 if data['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())

