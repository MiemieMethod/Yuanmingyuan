"""应用经过筛选的第 70 版屋面。表格中的 Y 为游戏世界高度。"""
from pathlib import Path
import hashlib
import json
import zlib

import numpy as np

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / 'model' / 'data' / 'roof70'
NAMES = ['x', 'y', 'z', 'before', 'after']


def apply(folder):
    """只替换校验值、坐标和旧状态均匹配的瓦面。"""
    expected = json.loads((BASE / 'catalog' / '静态网格.json').read_bytes())['regions']
    previous = json.loads((DATA / 'baseline.json').read_bytes())
    with np.load(DATA / 'edits.npz', allow_pickle=False) as values:
        xyz = np.stack([values[name] for name in NAMES]).astype(np.int64)
    x, y, z, old, new = xyz
    if not (((0 <= x) & (x < 5632) & (0 <= z) & (z < 4096)
             & (74 <= y) & (y <= 107) & (old != new)).all()
            and len(np.unique((z * 5632 + x) * 256 + y)) == len(x)):
        raise ValueError('屋面表含越界项或重复坐标')
    count = 0
    for name, key in previous.items():
        if (BASE / 'model' / 'PAUSE').exists():
            raise InterruptedError('暂停')
        region = folder / name
        i, j = map(int, region.stem.split('-'))
        select = (x // 512 == i) & (z // 512 == j)
        if not select.any():
            if expected[name] != key:
                raise ValueError(name)
            continue
        raw = zlib.decompress(region.read_bytes())
        if hashlib.sha256(raw).hexdigest() != key:
            raise ValueError(f'{name} 与施工前的网格不符')
        data = np.frombuffer(raw, dtype='<u2').reshape(512, 144, 512).copy()
        where = (z[select] % 512, y[select] - 48, x[select] % 512)
        if not np.array_equal(data[where], old[select]):
            raise ValueError(f'{name} 存在非预期方块')
        data[where] = new[select]
        if hashlib.sha256(data).hexdigest() != expected[name]:
            raise ValueError(f'{name} 施工后校验失败')
        pending = region.with_suffix('.partial')
        with pending.open('xb') as file:
            file.write(zlib.compress(data, 1))
        pending.replace(region)
        count += int(select.sum())
    if count != len(x):
        raise ValueError('屋面表与分区数不符')
    path = folder / 'model.json'
    meta = json.loads(path.read_bytes())
    meta['bytes'] = sum(p.stat().st_size for p in folder.glob('*.deflate'))
    path.write_text(json.dumps(meta, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'第 70 版已核实并应用 {count:,} 个屋面方块')
