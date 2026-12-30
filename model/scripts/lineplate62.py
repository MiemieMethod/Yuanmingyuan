"""直接从成品 Anvil 复读栅格取俯视图，按一格一像素保留岸、墙及桥孔。"""
import math,os,json,sys,hashlib,csv,zlib,base64
from pathlib import Path
from collections import Counter
from functools import lru_cache
import cv2 as cv
import numpy as np
from PIL import Image
import compose as c,walkroute as w
from blockstates import NAME,PROP,sid
cv.setNumThreads(3)
root=c.ROOT;tmp=root/'tmp';a=w.AUDIT;sub=a/'前湖石岸与长春园环路'
assert root==w.ROOT and a==tmp/'audit72'
read=lambda path:json.loads(path.read_bytes())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
def write(path,d):
    c.check();path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),'utf8')
old=tmp/'audit71'/'步行网络'/'存档复读'
cur=a/'步行网络'/'存档复读'
links=read(sub/'两版水位校验.json')
def checkSRC(grid):
    rep=read(grid.parent/'Java复读.json')
    assert rep['zip']==links['archives'][int(grid==cur)] and rep['different']==0 and rep['layers']==[48,191]
    for t in rep['rows']:
        c.check()
        assert sha(grid/f"{t['x']}-{t['z']}.deflate")==t['sha']
    return rep
h,wid=4096,5632
names=['园垣与岸线','覆水与明渠']
def tint(n):
    if n in ('water','bubble_column'):return 1
    if n in ('air','cave_air','void_air','grass','tall_grass','fern','large_fern','lilac','lily_pad','short_grass','seagrass','tall_seagrass','torch','rose_bush','peony','allium','pink_tulip','vine','sunflower','bamboo','sweet_berry_bush','snow','red_tulip','dandelion','poppy','lantern','soul_lantern','oxeye_daisy','dead_bush','azalea','flowering_azalea','azure_bluet','sugar_cane','cornflower','light','barrier') or n.endswith(('_leaves','_torch','_carpet','_sign','_banner','_sapling','_candle','_flower','_button','_tulip')):return 0
    if n in ('grass_block','moss_block','podzol','farmland','mud','rooted_dirt'):return 2
    if n in ('sand','dirt','clay','dirt_path','packed_mud','mud_bricks','coarse_dirt','brown_concrete_powder','gravel','mud_brick_slab'):return 3
    if n in ('stone','tuff','cobblestone','diorite','andesite','granite','mossy_cobblestone'):return 4
    if n.endswith(('_log','_wood')):return 5
    if 'quartz' in n or 'sandstone' in n or 'snow' in n:return 6
    if n.startswith(('red_','orange','yellow','brown_','brick','mangrove','acacia')):return 7
    if n.startswith(('deepslate','polished_deepslate','dark_prismarine','prismarine','blackstone','polished_blackstone','gray_')):return 8
    if n.endswith(('_planks','_stairs','_slab','_door','_trapdoor','_fence','_gate','_wall')):return 9
    if n.startswith(('white_','polished_','stone_brick','smooth_stone')):return 10
    if 'concrete' in n or 'terracotta' in n:return 11
    return 12
swatch=['#efe9d9','#659eaa','#bfcd9f','#d8be8e','#b1ae93','#927c59','#f5dfb1','#ae513e','#364949','#bd9c77','#dad4c1','#984932','#777c73']
def draw():
    rep=checkSRC(cur)
    import nbtlib as nbt,zipfile,gzip,io
    java=root/'output/第六十二轮前湖石岸与长春园环路/圆明三园·Java 1.20.1.zip'
    with java.open('rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==rep['zip']
    with zipfile.ZipFile(java)as pak:
        dat=pak.read("Yuanmingyuan_1860_v62/level.dat")
    config=nbt.File.parse(io.BytesIO(gzip.decompress(dat)))['Data']['WorldGenSettings']['dimensions']['minecraft:overworld']['generator']
    assert str(config['type'])=='minecraft:flat'
    plains=[(str(q['block']).removeprefix('minecraft:'),int(q['height']))for q in config['settings']['layers']]
    assert plains==[('bedrock',1),('stone',124),('dirt',2),('grass_block',1)]
    flat=np.zeros(144,dtype='<u2')
    layers=[sid(k)for k,v in plains for j in range(v)]
    flat[:16]=layers[48+64:];skip=0
    hues=np.array([list(bytes.fromhex(x[1:]))for x in swatch],dtype=np.uint8)
    lut=np.array([tint(q)for q in NAME],dtype='u1')
    kinds=np.zeros((h,wid),'u1');top=kinds.copy();marsh=kinds.copy()
    yy,xx=np.ogrid[:64,:512]
    for rz in range(h//512):
        for rx in range(wid//512):
            c.check()
            b=c.load_region(rx,rz,cur)
            for z in range(0,512,64):
                p=b[z:z+64,62-c.LOW:]
                k=lut[p]
                iy=k.shape[1]-1-np.argmax(k[:,::-1]>0,axis=1)
                area=np.s_[rz*512+z:rz*512+z+64,rx*512:(rx+1)*512]
                kinds[area]=k[yy,iy,xx]
                top[area]=iy+62
                marsh[area]=(k[:,3:7]==1).sum(axis=1)
            # 未预生成的区块由存档超平坦层生成。与签字总装逐格互校后，才在底图补画。
            absent=~b.any(axis=1)
            if absent.any():
                m=absent.reshape(32,16,32,16).sum(axis=(1,3))
                assert not np.any((m>0)&(m!=256))
                signed=c.load_region(rx,rz,root/'tmp/stage72/lettergrid')
                for zz,xx0 in np.argwhere(m>0):
                    assert np.all(signed[zz*16:zz*16+16,:,xx0*16:xx0*16+16]==flat[None,:,None]),(rx,rz,zz,xx0)
                skip+=int(absent.sum())//256
                win=np.s_[rz*512:rz*512+512,rx*512:rx*512+512]
                kinds[win][absent]=2;top[win][absent]=63
                del signed
            del b
        print('scan',rz,flush=True)
    # 衬底为块名归类，明暗来自相邻高度。仅在水图透画下层水道，不逐格推断流向。
    assert skip==rep['missing']==2491,skip
    top[kinds==0]=68
    c.check()
    palette=hues[kinds]
    for z in range(0,h,256):
        sl=slice(max(z-3,0),min(z+259,h));part=slice(z,z+256)
        H=top[sl,:].astype(np.float32)
        j=z-max(z-3,0)
        m=cv.GaussianBlur(H,(5,5),1.03)
        light=cv.Sobel(m,cv.CV_32F,1,0,scale=.08)+cv.Sobel(m,cv.CV_32F,0,1,scale=.11)
        mult=np.clip(1+np.clip(H-m,-2,2)*.064+light*.21-.009*np.maximum(H-69,0),.66,1.17)[j:j+256]
        mult[(kinds[part]==0)|(kinds[part]==1)]=1
        palette[part]=np.clip(palette[part]*mult[...,None],0,255).astype('u1')
    def emit(im,n):
        path=sub/(names[n]+'.webp');b=Image.fromarray(im);c.check()
        b.save(path,'WEBP',lossless=True,method=3)
        with Image.open(path)as pic:assert pic.size==(wid,h) and np.array_equal(np.asarray(pic),im)
        return dict(file=path.name,size=path.stat().st_size,sha=sha(path))
    files=[emit(palette,0)]
    for z in range(0,h,192):
        part=np.s_[z:z+192,:]
        source=palette[part].astype('f')
        muted=source*.49+np.array([249,246,226],dtype='f')*.51
        muted[marsh[part]>0]=[72,147,162]
        muted[(marsh[part]>0)&(kinds[part]!=1)]=[22,87,106]
        muted[(kinds[part]==1)&(marsh[part]==0)]=[188,204,187]
        palette[part]=muted.clip(0,255).astype('u1')
    files.append(emit(palette,1))
    d=dict(stamp=rep['zip'],flat=skip,config=plains,size=[wid,h],maps=files,wet=int(np.sum(marsh>0)),shade=int(np.sum((marsh>0)&(kinds!=1))))
    write(sub/'岸线图层.json',d);print('PASS stripMaps',d)
if __name__=='__main__':draw()
