"""Model inspection with sub-block geometry. All view coordinates refer to the joined Java grid."""
from pathlib import Path
import sys,os,ctypes,time,json,functools
import numpy as np
from compose import region_box,check
from blockstates import *
from stage import ROOT,CACHE,L,W
from anvil import LOW
from PIL import Image,ImageFont
SWATCHES={
'water':'367f89','spruce_leaves':'355c41','flowering_azalea_leaves':'738d42','cherry_leaves':'ffaec6','birch_leaves':'7a9d57','acacia_leaves':'708f39','azalea_leaves':'66863d','oak_leaves':'547c32','dark_oak_leaves':'477337','leaves':'497239',
'grass_block':'86ad59','lily_pad':'54802f','grass':'87af51','dirt_path':'ac925a','coarse_dirt':'85623f','dirt':'906943','farmland':'714c32','podzol':'735234','gravel':'958f88','clay':'a5b0b6','packed_mud':'93745a','mud_brick':'8b6554',
'blue_terracotta':'465170','cyan_terracotta':'567573','white_terracotta':'eee4d5','light_gray_terracotta':'91847b','gray_terracotta':'50453e','red_terracotta':'a43e2c','orange_terracotta':'ae5731','yellow_terracotta':'bc852e','brown_terracotta':'693f2a',
'red_nether_brick':'642336','nether_brick':'3b212a','dark_prismarine':'316155','prismarine_brick':'63a18f','prismarine':'67a695',
'oxidized':'4b9e87','weathered':'718f79','exposed':'a56f56','copper':'c47954','purpur':'ad85af','quartz':'f4f0e3','gold':'f7ce44','iron_bars':'8e938e','iron_block':'d7d7d3','lapis':'2d52a5','chain':'484752',
'smooth_stone':'b0aea6','sandstone':'e2cdaa','sand':'dccc98','stone_brick':'8b8d88','mossy_stone':'6c7962','mossy_cobble':'738066','polished_andesite':'969995','andesite':'838684','tuff':'717368','diorite':'c4c5bf','granite':'a87868','calcite':'d7d5ce','polished_deepslate':'53585b','deepslate_tile':'353d43','deepslate':'404348','blackstone':'343038','cobble':'777973','stone':'858784','bricks':'a46754','brick':'a06850','moss':'657f36',
'azalea':'5c8129','fern':'65913d','bamboo_block':'b2b453','bamboo_planks':'dcb556','bamboo_mosaic':'d9b765','bamboo':'64933d','sugar_cane':'87ac4d','flower_pot':'a25235','wheat':'ceb258','hay_block':'ceaa30','melon':'98a43d',
'stripped_mangrove':'a34131','mangrove_log':'5f4a39','mangrove':'8b3c32','stripped_dark_oak':'66432a','dark_oak_log':'493124','dark_oak':'533823','stripped_spruce':'775633','spruce_log':'533c29','spruce':'815930','birch_log':'d4d1bb','birch':'cabc88','oak_log':'685034','oak':'a77b47','acacia':'b66039','cherry':'ce9998','warped':'246a66','crimson':'762e42',
'bookshelf':'855d3b','barrel':'91613c','crafting':'91613d','cauldron':'494a48','furnace':'686a68','smoker':'74584a','ladder':'ab854b','bell':'eecb38','lantern':'ffd896','froglight':'fff0c6','glowstone':'ffd985','candle':'f4d891','sea_lantern':'e5fffc',
'white_stained_glass':'e9ddc3','light_blue_stained_glass':'9ac2cf','blue_stained_glass':'627ea5','gray_stained_glass':'829297','glass':'b0ced2','red':'ab2e26','yellow':'e6b631','orange':'e57a2a','purple':'763273','pink':'f5a4bd','cyan':'238089','green':'616e30','white':'e2dfd6','light_blue':'7396be','blue':'425294','light_gray':'aba59b','gray':'585852','black':'26282d','brown':'815335','poppy':'fc3c28','tulip':'ede1cc','allium':'eb81c9','cornflower':'5177e3','peony':'ee9ac0','dandelion':'faf16d','lily_of_the_valley':'eeeedd','oxeye_daisy':'f6f2db'}
def tint(n):
    if n=='amethyst_cluster':return 'd3b3ff'
    if n=='amethyst_block':return '8966b9'
    if n.endswith('_amethyst_bud'):return 'bd91ef'
    if n=='lilac':return 'cb97cb'
    if n=='pink_tulip':return 'ffadc0'
    if n=='bamboo_fence':return 'c4ae52'
    if n=='jungle_leaves':return '47802d'
    if n=='rooted_dirt':return '956b4f'
    if n=='pointed_dripstone':return '987963'
    if n=='sea_lantern':return 'e5fffc'
    if 'mossy_'in n:return '697758'
    if 'glass'in n and n.startswith('brown'):return 'ad936b'
    if n.startswith('potted'):return '974a2e'
    for k,s in SWATCHES.items():
        if k in n:return s
    return '988673'
def geometry(unique):
    pal=np.zeros((N,4),'f')
    boxes=[]
    dirs=['north','east','south','west']
    for i in unique:
        n=NAME[i];p=PROP[i]
        def add(*v):boxes.append([i,*v])
        def arm(d,w,y1,y2,j=.5,k=1):
            a,b=.5-w/2,.5+w/2
            if d==0:add(a,y1,1-k,b,y2,1-j)
            elif d==1:add(j,y1,a,k,y2,b)
            elif d==2:add(a,y1,j,b,y2,k)
            else:add(1-k,y1,a,1-j,y2,b)
        flags=0
        if n=='water':flags|=1
        if 'glass'in n:flags|=2
        if LEAVES[i]:flags|=4
        if any(s in n for s in ['bricks','brick_slab','brick_wall','brick_stair','quartz','cut_sandstone']):flags|=8
        if any(s in n for s in ['deepslate_tile','prismarine','waxed','red_nether','blackstone_slab']):flags|=16
        if n=='grass_block':flags|=32
        if any(s in n for s in ['_planks','_log','_wood','_stem','_trapdoor']):flags|=64
        if 'lantern'in n or 'froglight'in n or n in ('glowstone','shroomlight') or n.endswith('torch'):
            flags|=128+4096*(10 if n.startswith('soul')else 14 if n.endswith('torch')else 15)
        if n.endswith('candle') and p.get('lit')=='true':flags|=128+4096*3*int(p['candles'])
        if n.endswith('_wall_sign'):flags|=256
        if PASS[i] or SLAB[i] and p.get('type')!='double' or STAIR[i] or FENCE[i] or 'trapdoor'in n:flags|=512
        if n in ('light_blue_stained_glass','white_stained_glass'):flags|=1024
        if n=='bookshelf':flags|=2048
        pal[i]=list(bytes.fromhex(tint(n)))+[flags]
        if SLAB[i]:
            if p['type']=='bottom':add(0,0,0,1,.5,1)
            elif p['type']=='top':add(0,.5,0,1,1,1)
        elif STAIR[i]:
            top=p['half']=='top';a,b=(0,.5)if top else(.5,1)
            add(0,1-b,0,1,1-a,1)
            d=dirs.index(p['facing'])
            if not p['shape'].startswith('outer'):arm(d,1,a,b)
            if p['shape']!='straight':
                d2=(d+(1 if 'right'in p['shape']else -1))%4
                if p['shape'].startswith('inner'):arm(d2,1,a,b)
                else:
                    x=.5 if 1 in (d,d2)else 0
                    z=.5 if 2 in (d,d2)else 0
                    add(x,a,z,x+.5,b,z+.5)
        elif n=='iron_bars':
            add(.4375,0,.4375,.5625,1,.5625)
            for d,key in enumerate(dirs):
                if p.get(key)=='true':
                    arm(d,.10,.08,.185);arm(d,.10,.815,.92)
                    arm(d,.10,0,1,.94,1.)
        elif WALL[i] or FENCE[i] or PANE[i]:
            w=.12 if PANE[i] else (.5 if WALL[i]else .25)
            if p.get('up','true')=='true' or PANE[i]:
                add(.5-w/2,0,.5-w/2,.5+w/2,1,.5+w/2)
            for d,key in enumerate(dirs):
                if p.get(key) not in ('true','low','tall'):continue
                if WALL[i]:arm(d,.38,0,.82 if p[key]=='low'else 1)
                if PANE[i]:arm(d,w,0,1)
                if FENCE[i]:
                    arm(d,.135,.36,.54);arm(d,.135,.72,.9)
        elif n.endswith('_trapdoor'):
            if p['open']=='true':arm((dirs.index(p['facing'])+2)%4,1,0,1,.82,1)
            elif p['half']=='top':add(0,.82,0,1,1,1)
            else:add(0,0,0,1,.18,1)
        elif n.endswith('_carpet') or n=='lily_pad' or n=='pink_petals' or n.endswith('_pressure_plate'):
            add(0,0,0,1,.07,1)
        elif n in ('lantern','soul_lantern'):
            t=.13 if p['hanging']=='true'else 0
            add(.28,t,.28,.72,.61+t,.72);add(.4,.59+t,.4,.6,.87+t,.6)
        elif n.endswith('candle'):
            for a,b,h in [(0,0,.5),(.18,.1,.41),(-.15,.1,.38),(.07,-.16,.33)][:int(p['candles'])]:
                add(.435+a,0,.435+b,.565+a,h,.565+b)
        elif n=='pointed_dripstone' and p.get('thickness')=='tip':
            # 洞顶尖端用六层渐缩外廓。静帧不画水滴粒子。
            for j,t in enumerate((.5,1,1.5,2,2.45,3)):
                a,b=j/6,(j+1)/6
                if p.get('vertical_direction')=='up':a,b=1-b,1-a
                r=t/16
                add(.5-r,a,.5-r,.5+r,b,.5+r)
        elif 'amethyst' in n and p.get('facing') in ('down','up'):
            r,h={'medium_amethyst_bud':(.20,4/16),'large_amethyst_bud':(.25,5/16),'small_amethyst_bud':(.15,3/16),'amethyst_cluster':(.31,7/16)}[n]
            for dx,dz,H,R in ((.0,.0,1.0,.46),(-.61,.18,.7,.35),(.44,-.54,.53,.31),(.46,.62,.63,.34)):
                for b in range(3):
                    w=r*R*(1-.26*b);x=.5+dx*r;z=.5+dz*r
                    bot=b*h*H/3;top=(b+1)*h*H/3
                    if p['facing']=='down':bot,top=1-top,1-bot
                    add(x-w,bot,z-w,x+w,top,z+w)
        elif n=='bamboo':
            r=.09 if p['age']=='1'else .065
            add(.5-r,0,.5-r,.5+r,1,.5+r)
            if p['leaves']!='none':
                w=.44 if p['leaves']=='large'else .29
                for d in range(4):
                    q=.16+d*.155
                    arm(d,.075,q,q+.16,.52,.5+w*.55)
                    arm(d,.044,q+.14,q+.29,.5+w*.49,.5+w)
        elif n in ('lilac','rose_bush','peony'):
            if p['half']=='lower':
                pal[i,:3]=list(bytes.fromhex('608033'))
                add(.19,0,.42,.81,1,.58);add(.42,0,.19,.58,1,.81)
            else:
                add(.14,.1,.435,.86,.76,.565);add(.435,.1,.14,.565,.76,.86)
                add(.36,0,.37,.64,.90,.63)
        elif n=='chain' or n=='lightning_rod':
            if p.get('axis')=='x':add(0,.43,.43,1,.57,.57)
            elif p.get('axis')=='z':add(.43,.43,0,.57,.57,1)
            else:add(.42,0,.42,.58,1,.58)
        elif n.endswith('_door'):
            d=dirs.index(p['facing'])
            if p['open']=='true':d=(d+(1 if p['hinge']=='left'else -1))%4
            arm((d+2)%4,1,0,1,.8125,1)
        elif n.endswith('_fence_gate'):
            d=dirs.index(p['facing'])
            for h0 in (.36,.74):
                if p['open']=='true':
                    if d%2==0:
                        add(0,h0,.2,.125,h0+.16,.9);add(.875,h0,.2,1,h0+.16,.9)
                    else:
                        add(.2,h0,0,.9,h0+.16,.125);add(.2,h0,.875,.9,h0+.16,1)
                elif d%2==0:add(0,h0,.44,1,h0+.16,.56)
                else:add(.44,h0,0,.56,h0+.16,1)
        elif n.endswith('_wall_sign'):
            arm((dirs.index(p['facing'])+2)%4,1,.22,.78,.875,1)
        elif n=='ladder':
            d=(dirs.index(p['facing'])+2)%4
            for i_ in range(4):arm(d,.875,i_*.25+.06,i_*.25+.16,.875,.98)
            for k in [.125,.75]:
                if d in (0,2):
                    j=0 if d==0 else .875;add(k,0,j,k+.125,1,j+.125)
                else:
                    j=0 if d==3 else .875;add(j,0,k,j+.125,1,k+.125)
        elif n.endswith('cauldron'):
            add(0,.19,0,1,.31,1)
            for d in range(4):arm(d,1,.19,1,.875,1)
            for x in [0,.75]:
                for z in [0,.75]:add(x,0,z,x+.25,.19,z+.25)
            if n!='cauldron':add(.13,.3,.13,.87,.37+.18*int(p.get('level',3)),.87)
        elif n=='bell':
            add(.25,.25,.25,.75,.72,.75);add(.19,.17,.19,.81,.31,.81)
            add(.4,.72,.4,.6,1,.6)
        elif n=='lectern':
            add(0,0,0,1,.125,1);add(.25,0,.25,.75,.85,.75)
            d=dirs.index(p['facing'])
            for k in range(4):arm(d,1,.925-.075*k,1-.075*k,k*.25,(k+1)*.25)
        elif n=='end_rod':
            d=p['facing']
            if d in dirs:
                arm(dirs.index(d),.13,.435,.565,0,1)
                arm(dirs.index(d),.25,.375,.625,0,.075)
            else:
                add(.43,0,.43,.57,1,.57)
                k=.925 if d=='down'else 0;add(.38,k,.38,.62,k+.075,.62)
        elif n.startswith('potted') or n=='flower_pot':
            add(.29,0,.29,.71,.41,.71)
            if n!='flower_pot':add(.39,.41,.39,.61,.96,.61)
        elif n.endswith('_bed'):
            add(0,.18,0,1,.56,1)
            for k in (0,.83):
                for j in (0,.83):add(k,0,j,k+.17,.18,j+.17)
        elif n.endswith('_button'):
            t=.0625 if p['powered']=='true'else .125
            if p['face']=='wall':arm((dirs.index(p['facing'])+2)%4,.375,.375,.625,1-t,1)
            else:
                w,b=(.1875,.125)if p['facing']in ('north','south')else(.125,.1875)
                c=0 if p['face']=='floor'else 1-t
                add(.5-w,c,.5-b,.5+w,c+t,.5+b)
        elif PLANT[i]:
            add(.14,0,.47,.86,.78,.53);add(.47,0,.14,.53,.78,.86)
        elif n=='farmland' or n=='dirt_path':add(0,0,0,1,.9375,1)
    return pal,np.array(boxes,'f').reshape((-1,7))
@functools.lru_cache(512)
def inscription(lines):
    out=np.zeros((128,256),'u1')
    words=[str(v)for v in lines if v]
    if not words:return out
    size=min(92//len(words),212//max(len(v) for v in words))
    font=ImageFont.truetype("C:/Windows/Fonts/simkai.ttf",size)
    for index,text in enumerate(words):
        mask=font.getmask(text,mode='L',stroke_width=1)
        w,h=mask.size
        if not 0<w<=252 or not 0<h<124:continue
        y=(128-size*len(words))//2+index*size+(size-h)//2
        x=(256-w)//2
        out[y:y+h,x:x+w]=np.asarray(mask,'u1').reshape(h,w)
    return out
@functools.lru_cache(3)
def mounted_centres(root):
    plan=json.loads((root/'tablets.json').read_text('utf8'))
    pixels=np.load(root/'ink.npy',mmap_mode='r',allow_pickle=False)
    assert pixels.shape==(plan['frames'],128,128,3) and pixels.dtype==np.uint8 and pixels.flags.c_contiguous
    return plan,pixels

@functools.lru_cache(1)
def flower_tiles(root):
    plan,ink=mounted_centres(root)
    extra=np.load(root/'flower-rgb.npy',allow_pickle=False)
    assert extra.dtype==np.uint8 and extra.shape==(15,128,128,3)
    return np.concatenate((ink,extra),axis=0)

def render(dest,eye,target,w=1280,h=800,ss=1,ortho=0,fov=64,sun=(-.57,.86,.44),fog=.00034,radius=420,threads=16,folder=CACHE/'grid',night=0.):
    check()
    eye=np.array(eye,dtype='d');target=np.array(target,dtype='d')
    x0=max(0,int(target[0]-radius));x1=min(W,int(target[0]+radius))
    z0=max(0,int(target[2]-radius));z1=min(L,int(target[2]+radius))
    a=region_box(x0,z0,x1,z1,folder)
    if x1>4148 and x0<4261 and z1>675 and z0<714 and os.environ.get('YMY_ENTITIES','1')!='0':
        # 总装取整格，近景与 Java 用同一组浮点变换。只在有配套模型时去掉占位块。
        for label in ['urn','obelisk','baroque']:
            if not (Path(folder).parent/'tablets'/(label+'.json')).is_file() or os.environ.get('YMY_'+label.upper(),'1')=='0':continue
            lookup=__import__(label+'base')
            for x,y,z,*_ in lookup.cells():
                if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>3485 and x0<3518 and z1>637 and z0<779 and (Path(folder).parent/'tablets/fountain.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_FOUNTAIN','1')!='0':
        from fountainbase import cells as fountain_cells
        for x,y,z,*_ in fountain_cells():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>4164 and x0<4246 and z1>608 and z0<641 and (Path(folder).parent/'tablets/hunt.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_HUNT','1')!='0':
        from huntbase import cells as hunt_cells
        for x,y,z,*_ in hunt_cells():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if z1>628 and z0<661 and any(x1>x-16 and x0<x+16 for x in (4143,4265)) and (Path(folder).parent/'tablets/spires.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_SPIRES','1')!='0':
        from spirebase import cells as spire_cells
        for x,y,z,*_ in spire_cells():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>4184 and x0<4225 and z1>598 and z0<622 and (Path(folder).parent/'tablets/cascade.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_CASCADE','1')!='0':
        from cascadebase import cells as cascade_cells
        for x,y,z,*_ in cascade_cells():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>4178 and x0<4231 and z1>676 and z0<703 and (Path(folder).parent/'tablets/screen.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_SCREEN','1')!='0':
        from screenbase import cells as screen_cells
        for x,y,z,*_ in screen_cells():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>1723 and x0<1726 and z1>1292 and z0<1295 and (Path(folder).parent/'tablets/lan-visible').is_file() and os.environ.get('YMY_ENTITIES','1')!='0':
        from lanbase import cells as lan_mask
        for x,y,z in lan_mask():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>1276 and x0<1317 and z1>2685 and z0<2695 and (Path(folder).parent/'tablets/lion.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_LION','1')!='0':
        from lionbase import cells as lion_mask
        for x,y,z,*_ in lion_mask():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>1458 and x0<1498 and z1>735 and z0<775 and (Path(folder).parent/'tablets/wen.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_WEN','1')!='0':
        from wenbase import cells as wen_mask
        for x,y,z,*_ in wen_mask():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>1505 and x0<1513 and z1>961 and z0<968 and (Path(folder).parent/'tablets/feather.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_FAN','1')!='0':
        from featherbase import cells as fan_mask
        for x,y,z,*_ in fan_mask():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>3861 and x0<3894 and z1>622 and z0<674 and (Path(folder).parent/'tablets/zodiac.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_ZODIAC','1')!='0':
        from zodiacbase import mask as zodiac_mask
        for x,y,z,*_ in zodiac_mask():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    if x1>298 and x0<383 and z1>882 and z0<963 and (Path(folder).parent/'tablets/columns.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_COLUMNS','1')!='0':
        from pillarbase import positions
        for x,y,z in positions():
            if x0<=x<x1 and z0<=z<z1:a[z-z0,y-LOW,x-x0]=AIR
    maze=(x1>3496 and x0<3505 and z1>478 and z0<488 and (Path(folder).parent/'tablets/rotunda.json').is_file()
        and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_MAZE','1')!='0')
    if maze:
        from rotundabase import changes
        for x,y,z,b,r in changes():
            if x0<=x<x1 and z0<=z<z1:
                a[z-z0,y-LOW,x-x0]=AIR if r=='barrier'else sid(r)
    # Java 版石塔以底脚与屏障定位。普通导览也读配套细件，略去透明碰撞范围。
    if x1>2902 and x0<2919 and z1>496 and z0<517 and (Path(folder).parent/'tablets/moons.json').is_file() and os.environ.get('YMY_ENTITIES','1')!='0' and os.environ.get('YMY_MOONS','1')!='0':
        from moonbase import towers
        for x,z in towers:
            for u in range(x-1,x+2):
                for v in range(z-1,z+2):
                    if x0<=u<x1 and z0<=v<z1:
                        a[v-z0,66-LOW:(71 if (x,z)==(u,v)else 67)-LOW,u-x0]=AIR
                        if u!=x and v!=z:
                            a[v-z0,65-LOW,u-x0]=sid('water')
    if x1>4290 and x0<4320 and z1>1498 and z0<1567 and os.environ.get('YMY_ENTITIES','1')!='0':
        tab=Path(folder).parent/'tablets/xiawei-slots63.json'
        if tab.is_file():
            from xiaweislot63 import shade
            if not a.flags.writeable:a=a.copy()
            shade(a,tab,x0,z0,x1,z1,LOW)
    # Use a boolean lookup over vertical slices; only instantiate geometry present in this view.
    active=np.zeros(N,bool)
    dlib='ray_marks20.dll' if (ROOT/'tmp/ray_marks20.dll').is_file() else 'ray_map18.dll' if (ROOT/'tmp/ray_map18.dll').is_file() else 'raygrid.dll'
    if (ROOT/'tmp/ray_fine37.dll').is_file():dlib='ray_fine37.dll'
    if (ROOT/'tmp/ray_safe41.dll').is_file():dlib='ray_safe41.dll'
    if (ROOT/'tmp/ray_pair47.dll').is_file():dlib='ray_pair47.dll'
    dll=ctypes.CDLL(str(ROOT/'tmp'/os.environ.get('YMY_VIEW_DLL',dlib)))
    if hasattr(dll,'active'):
        assert a.flags.c_contiguous
        dll.active.restype=None
        dll.active(ctypes.c_void_p(a.ctypes.data),ctypes.c_uint64(a.size),ctypes.c_void_p(active.ctypes.data))
    else:
        for y in range(a.shape[1]):active[a[:,y,:]]=True
    # The native tracer treats state zero as empty. These two vanilla air variants
    # mark deliberate excavations and remain present in both exported volumes.
    for tag in ('cave_air','void_air'):
        airid=sid(tag)
        if active[airid]:
            if not a.flags.writeable:a=a.copy()
            a[a==airid]=AIR
            active[airid]=False
    pal,boxes=geometry(np.flatnonzero(active))
    offset=np.array([x0,LOW,z0])
    camera=np.array([*(eye-offset),*(target-offset),ortho,fov,*sun,fog,night],'d')
    plaques=Path(folder)/'plaques.json'
    signs=json.loads(plaques.read_text('utf8'))if plaques.exists()else []
    chosen=[(x-x0,y-LOW,z-z0,txt)for x,y,z,txt in signs if x0<=x<x1 and z0<=z<z1]
    pos=np.array([p[:3]for p in chosen],'i4')
    plate=np.array([inscription(tuple(p[3]))for p in chosen],'u1')
    out=np.empty((h,w,3),'u1')
    ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
    args=(ptr(a),a.shape[2],a.shape[1],a.shape[0],x0,z0,ptr(pal),N,ptr(boxes),len(boxes),ptr(camera),ptr(out),w,h,ss,threads,ptr(pos),ptr(plate),len(pos))
    if hasattr(dll,'drawInscribed') or hasattr(dll,'drawMap'):
        name=Path(folder).parent.name
        p=ROOT/'tmp'/('map'+name.removeprefix('stage'))/'wall.npy'
        have=(x0<=1266<x1 and z0<=2428 and z1>2411 and name.startswith('stage') and p.is_file() and os.environ.get('YMY_ENTITIES','1')!='0')
        picture=np.load(p,allow_pickle=False) if have else None
        if have:assert picture.shape==(768,2304,3) and picture.dtype==np.uint8 and picture.flags.c_contiguous
        call=(*args,ptr(picture) if have else ctypes.c_void_p(),LOW)
        if hasattr(dll,'drawInscribed'):
            from pathlib import Path as ShelfPath
            root=ShelfPath(os.environ.get('YMY_TABLETS',str(Path(folder).parent/'tablets')))
            mounts=[]
            ink=None
            if (root/'tablets.json').exists() and os.environ.get('YMY_ENTITIES','1')!='0':
                scheme,ink=mounted_centres(root)
                sides={'north':(0,-1,2),'south':(0,1,3),'east':(1,0,5),'west':(-1,0,4)}
                for row in scheme['tablets']+scheme.get('panels',[]):
                    x,y,z=row['p'];v=y-LOW
                    if x<x0-4 or z<z0-4 or x>x1+3 or z>z1+3:continue
                    if x0<=x<x1 and z0<=z<z1:
                        old=a[z-z0,v,x-x0]
                        if old==row['sid']:a[z-z0,v,x-x0]=AIR
                        elif old!=AIR:raise ValueError((row['text'],x,y,z,NAME[old]))
                    dx,dz,side=sides[row['side']]
                    for j in range(row['tiles']):
                        k=j-row['tiles']//2
                        u,wz=x+k*dz-dx-x0,z-k*dx-dz-z0
                        if 0<=u<x1-x0 and 0<=wz<z1-z0:
                            assert NAME[a[wz,v,u]]==row['base'] if row['base'] else NAME[a[wz,v,u]]in {'smooth_sandstone','calcite','black_concrete','gray_terracotta'}
                            mounts.append((u,v,wz,side,row['first']+j-scheme['first']))
                if maze and 485>=z0 and 485<z1:
                    tail=len(ink)
                    ink=flower_tiles(root)
                    for j in range(15):
                        u=3498+j%5-x0;v=72-j//5-LOW
                        if 0<=u<x1-x0:
                            assert NAME[a[485-z0,v,u]] in ('smooth_quartz','cut_sandstone','chiseled_quartz_block','chiseled_sandstone')
                            mounts.append((u,v,485-z0,3,tail+j))
            if mounts:
                assert ink is not None and ink.flags.c_contiguous and ink.dtype==np.uint8
                assert all(0<=i[4]<len(ink)for i in mounts)
            records=np.array(mounts,'i4')
            if hasattr(dll,'details'):
                from displaymesh import details
                items=details(name,x0,z0,x1,z1,LOW,ROOT)if os.environ.get('YMY_ENTITIES','1')!='0'else None
                if items is not None and items.shape[0]:
                    if Path(folder).name=='grid'and (root/'iron.json').is_file()and x0<3591 and z0<652 and x1>3588 and z1>645:
                        if not a.flags.writeable:raise ValueError('local grid expected')
                        for z in [645,651]:
                            if z0<=z<z1:
                                a[z-z0,69-LOW:77-LOW,max(0,3588-x0):min(x1,3591)-x0]=AIR
                        for z in [646,650]:
                            if x0<=3588<x1 and z0<=z<z1:a[z-z0,72-LOW,3588-x0]=AIR
                    dll.details.restype=None
                    dll.details(ptr(items),len(items))
            dll.drawInscribed.restype=None
            dll.drawInscribed(*call,ptr(records),ptr(ink)if ink is not None else ctypes.c_void_p(),len(mounts))
        else:
            dll.drawMap.restype=None
            dll.drawMap(*call)
    else:
        dll.draw.restype=None
        dll.draw(*args)
    img=Image.fromarray(out)
    dest=Path(dest);dest.parent.mkdir(exist_ok=True,parents=True)
    img.save(dest,quality=91 if dest.suffix.lower()=='.webp' else 96,subsampling=0)
SHOTS={
 '大宫门':((1228,105,2806),(1296,75,2649),dict(fov=53)),
 '正大光明':((1341,99,2510),(1296,79,2424),dict(fov=57)),
 '正大光明正视':((1296,75,2495),(1296,78,2425),dict(fov=69)),
 '御座':((1296,74,2439),(1296,74,2418),dict(fov=84)),
 '暮色御座':((1296,74,2439),(1296,74,2418),dict(fov=84,night=.75)),
 '宫门题额':((1296.5,75.5,2677),(1296.5,76,2663),dict(fov=50,radius=155)),
 '宫前华灯':((1314,80,2710),(1296.5,75,2660),dict(fov=64,night=.85)),
 '福海三岛':((2488,194,1590),(2700,76,1287),dict(fov=44,radius=740)),
 '方壶胜境':((3105,135,805),(3172,78,553),dict(fov=58)),
 '万方安和':((716,160,1697),(782,72,1576),dict(fov=61)),
 '九洲清晏':((1150,206,2342),(1310,77,2106),dict(fov=76)),
 '海岳开襟':((3660,120,1438),(3736,84,1243),dict(fov=48)),
 '谐奇趣':((3583,119,870),(3499,78,713),dict(fov=57)),
 '海晏堂':((3793,98,583),(3930,82,647),dict(fov=56)),
 '远瀛观':((4154,107,692),(4204,81,557),dict(fov=56)),
 '万花阵':((3549,242,516),(3500,71,420),dict(fov=72)),
 '绮春园':((3978,158,3516),(3844,78,3225),dict(fov=61)),
 '正觉寺':((3182,164,3507),(3320,75,3246),dict(fov=55))
}
if __name__=='__main__':
    names=sys.argv[1:] or list(SHOTS)
    scale=int(os.environ.get('SCALE','1200'))
    quality=int(os.environ.get('QUALITY','1'))
    for name in names:
        st=time.perf_counter()
        eye,target,kwargs=SHOTS[name]
        render(Path(os.environ.get('VIEW_DIR','tmp/views'))/(name+'.jpg'),eye,target,w=scale,h=round(scale*.625),ss=quality,**kwargs)
        print(name,round(time.perf_counter()-st,2),flush=True)
