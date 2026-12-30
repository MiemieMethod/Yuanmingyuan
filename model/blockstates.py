"""原版 Java 1.20.1 状态表，以数据版本 3465 写 Anvil 和 Archivox。
来源见 data/Archivox-NOTICE.md 及 data/Archivox-LICENSE。
"""
import json, itertools, functools, re
from pathlib import Path
import numpy as np
DATA_VERSION = 3465
CAT = json.loads((Path(__file__).parent/'data'/'java-1.20.1.json').read_text(encoding='utf8'))
N = max(v[0]+int(np.prod([len(field[2]) for field in v[1:]])) for v in CAT.values())
NAME=['']*N
PROP=[None]*N
DEF={}
SPAN={}
for key,(start,*fields) in CAT.items():
    DEF[key]={k:v for k,v,_ in fields}
    for j,vs in enumerate(itertools.product(*(f[2] for f in fields))):
        NAME[start+j]=key
        PROP[start+j]=dict(zip(DEF[key],vs))
    SPAN[key]=slice(start,start+j+1)
assert NAME[0]=='air'
ALIAS={'short_grass':'grass','iron_chain':'chain','grass_path':'dirt_path'}
@functools.lru_cache(65536)
def sid(state):
    name, sep, args=state.strip().removeprefix('minecraft:').partition('[')
    name=ALIAS.get(name,name)
    if name not in CAT:
        raise ValueError('1.20.1 无此方块 '+state)
    vals={}
    if sep:
        if not args.endswith(']'):
            raise ValueError(state)
        for kv in args[:-1].split(','):
            k,eq,v=kv.partition('=')
            if not eq or k not in DEF[name] or k in vals:
                raise ValueError('属性名有误 '+state)
            vals[k]=v
    start,*fields=CAT[name]
    stride=0
    for k,default,domain in fields:
        v=vals.get(k,default)
        if v not in domain:
            raise ValueError(f'1.20.1 非法取值 {state} ({k}: {domain})')
        stride=stride*len(domain)+domain.index(v)
    return start+stride
def combine(n,props):
    return n+('['+','.join(k+'='+str(v) for k,v in props.items())+']' if props else '')
@functools.lru_cache(65536)
def string(i,compact=False):
    vals=PROP[i]
    n=NAME[i]
    if compact:vals={k:v for k,v in vals.items() if DEF[n][k]!=v}
    return combine(n,vals)
def setprop(i,**attrs):
    return sid(combine(NAME[i],{**PROP[i],**attrs}))
def mask(pred):
    lut=np.zeros(N,dtype=bool)
    for k,sl in SPAN.items():
        if pred(k):lut[sl]=True
    return lut
def lut(spec):
    return np.asarray([sid(x) for x in spec.split()],dtype='u2')
def bedef(n):
    if n.endswith('_wall_hanging_sign') or n.endswith('_hanging_sign'):return 'hanging_sign'
    if n.endswith('_wall_sign') or n.endswith('_sign'):return 'sign'
    if n.endswith('_bed'):return 'bed'
    if n.endswith('_banner'):return 'banner'
    if n.endswith('_skull') or n.endswith('_head'):return 'skull'
    if n.endswith('shulker_box'):return 'shulker_box'
    if n.endswith('_campfire'):return 'campfire'
    if n in {'barrel','chest','trapped_chest','furnace','ender_chest','brewing_stand','smoker','blast_furnace','lectern','beacon','campfire','decorated_pot','chiseled_bookshelf','enchanting_table','bell','dispenser','dropper','daylight_detector','jukebox','hopper','conduit','comparator','jigsaw','structure_block','beehive','sculk_sensor','calibrated_sculk_sensor','sculk_catalyst','sculk_shrieker','end_portal','end_gateway'}:return n
    if n=='bee_nest':return 'beehive'
    return None
BE=tuple(bedef(n) for n in NAME)
BE_MASK=np.array([bool(b) for b in BE])
AIR=sid('air')
CAVE_AIR=sid('cave_air')
VOID_AIR=sid('void_air')
WATER=sid('water')
GRASS=sid('grass_block')
DIRT=sid('dirt')
STONE=sid('stone')
BEDROCK=sid('bedrock')
ICE=sid('ice')
LIQUID=mask(lambda n:n in {'water','lava','kelp','kelp_plant','seagrass','tall_seagrass','bubble_column'})
LEAVES=mask(lambda n:n.endswith('_leaves'))
PLANT=mask(lambda n:n.startswith('potted_') or n.endswith(('_tulip','_sapling','_roots','_fungus','_mushroom','_bush','_orchid','_fern')) or n in 'short_grass grass tall_grass fern bamboo sugar_cane large_fern vine cave_vines cave_vines_plant twisting_vines twisting_vines_plant weeping_vines weeping_vines_plant wheat carrots potatoes sweet_berry_bush beetroots melon_stem pumpkin_stem dandelion poppy allium azure_bluet oxeye_daisy cornflower lily_of_the_valley wither_rose sunflower lilac peony torchflower pitcher_plant pitcher_crop pink_petals spore_blossom glow_lichen hanging_roots'.split())
PASS=mask(lambda n:n in {'air','cave_air','void_air','light','tripwire','redstone_wire','lever','ladder','scaffolding','end_portal','cobweb','snow','rail'} or n.endswith(('_torch','torch','_sign','_button','_banner','_pressure_plate','_carpet','_rail','_coral_fan','_coral_wall_fan'))) | PLANT
MOTION=~PASS | LIQUID
FLOOR=MOTION & ~LIQUID
WALL=mask(lambda n:n.endswith('_wall'))
PANE=mask(lambda n:n.endswith('_pane') or n=='iron_bars')
FENCE=mask(lambda n:n.endswith('_fence'))
GATE=mask(lambda n:n.endswith('_fence_gate'))
STAIR=mask(lambda n:n.endswith('_stairs'))
SLAB=mask(lambda n:n.endswith('_slab'))
SOLID=FLOOR & ~(WALL|PANE|FENCE|GATE|STAIR|SLAB|LEAVES|mask(lambda n:n.endswith(('_door','_trapdoor','_lantern','_head','_skull','_bed','_chain','_candle','_end_rod','_cauldron','_chest','_anvil','_campfire','_wall_fan')) or n in 'end_rod chain lantern candle flower_pot chest anvil bell hopper lightning_rod lily_pad campfire brewing_stand amethyst_cluster cake lectern grindstone scaffolding iron_bars conduit soul_lantern'.split()))
STAND=FLOOR & ~(WALL|PANE|FENCE|GATE|LEAVES|mask(lambda n:n.endswith(('_door','_trapdoor','_lantern','_head','_skull','_candle','_campfire','_anvil')) or n in 'end_rod chain lantern candle flower_pot anvil bell hopper lightning_rod campfire brewing_stand amethyst_cluster cake lectern grindstone scaffolding iron_bars conduit soul_lantern cactus'.split()))
for i,(n,props) in enumerate(zip(NAME,PROP)):
    if not n:continue
    if SLAB[i] and props['type']=='double':SOLID[i]=True
    if ('open' in props and props['open']=='true' and (GATE[i] or n.endswith('_door'))) or n=='light':
        PASS[i]=True
        STAND[i]=False
    if props.get('waterlogged')=='true':MOTION[i]=True
if __name__=='__main__':
    for i in range(N):
        if NAME[i]:
            assert sid(string(i))==i and sid(string(i,True))==i,(i,string(i),NAME[i])
    print(len(CAT),'block types /',sum(bool(n)for n in NAME),'canonical states checked, maximum',N-1)
