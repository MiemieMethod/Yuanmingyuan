"""重建并核验圆明三园第 70 版的静态模型。输出在 model/tmp/stage79。"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zlib

BASE = Path(__file__).resolve().parents[1]
MODEL = BASE / 'model'
TARGET = MODEL / 'tmp' / 'stage79'
ZONES = 'palace lake west north fuhai changchun europe qichun enclosure'.split()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true', help='直接核对已生成的格网')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('复核依赖 assert，请勿用 -O 模式。')
    if TARGET.resolve() != TARGET or (MODEL / 'PAUSE').exists():
        raise RuntimeError('请检查输出目录或暂停标记')
    if not args.verify_only:
        if TARGET.exists() and any(TARGET.iterdir()):
            raise FileExistsError(f'构建目录已有内容，另存后再重建，或使用 --verify-only。{TARGET}')
        env = os.environ.copy()
        env.update(YMY_BUILD='stage79', PYTHONPATH=str(MODEL), PYTHONDONTWRITEBYTECODE='1',
                   PYTHONUTF8='1', PYTHONIOENCODING='utf-8', PYTHONUNBUFFERED='1')
        env.pop('YMY_SHAPE', None)
        for step in (['stage.py', *ZONES], ['compose.py']):
            subprocess.run([sys.executable, '-X', 'utf8', *step], env=env, cwd=MODEL, check=True)
        from apply70 import apply
        apply(TARGET / 'grid')
    manifest = json.loads((BASE / 'catalog/静态网格.json').read_bytes())
    folder = TARGET / 'grid'
    refs = manifest['regions']
    assert set(refs) == {f'{x}-{z}.deflate' for x in range(11) for z in range(8)}
    assert set(refs) == {p.name for p in folder.glob('*.deflate')}
    errors = []
    for name, expected in refs.items():
        data = zlib.decompress((folder / name).read_bytes())
        if len(data) != 512 * 144 * 512 * 2 or hashlib.sha256(data).hexdigest() != expected:
            errors.append(name)
        del data
    for name, expected in manifest['metadata'].items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected:
            errors.append(name)
    if errors:
        raise ValueError('与发布版存在差异 ' + '、'.join(errors))
    print(f'模型一致，已核对 88 个分区、{len(manifest["metadata"])} 份配套数据，{folder}')


if __name__ == '__main__':
    main()
