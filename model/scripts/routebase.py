"""导航制图公用参数。用已生成的同版游戏层与碰撞形状。"""
from pathlib import Path
import os,sys,json
from collections import Counter
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root),str(root/'scripts')]
import compose
import walkroute as w
from blockstates import NAME
from walkshape import corners
cache=w.AUDIT/'步行网络'
cache.mkdir(parents=True,exist_ok=True)
lib=root/'tmp'/'walklib'
compose.load_region=lru_cache(8)(compose.load_region)
